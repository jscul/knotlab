"""Reconstruct weighted root-family sample masses from immutable raw ledgers."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
import gzip
from hashlib import sha256
from itertools import combinations
import json
from math import expm1, lcm, log, sqrt
from pathlib import Path
from random import Random
from statistics import NormalDist, covariance, stdev
from subprocess import check_output
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCOPE = "WEIGHTED-PASSING-20261205-001A"
ARTIFACT = f"artifacts/{SCOPE}/{SCOPE}-E001_sampling"
IMPLEMENTATION = f"experiments/{SCOPE}/{SCOPE}-E001_sampling"
SEED_FILE = f"research/{SCOPE}/seeds.json"
DESIGN_PATHS = {f"research/{SCOPE}/preregistration.md", SEED_FILE, f"{IMPLEMENTATION}/contract.json"}
CODE_PATHS = {f"{IMPLEMENTATION}/{part}.py" for part in ("runner", "sampler", "smc", "stages", "second", "novelty")}
PHASES = ("initial", "higher", "use", "passing")
BIAS = ("defensive", "stratified")
F = Fraction
ONE, ZERO = F(1), F()
ORIGINALS = 27
MARK_WINDOW = dict(zip(PHASES, (64, 64, 47, 47), strict=True))
REPORTED_GRADES = {
    "distinct_relation": "verified_new",
    "binding_independently_grown_parts": "verified_new",
    "reexpression": "verified_repetition",
    "unclassified": "unresolved",
}


def require(test, message):
    if not test:
        raise ValueError(message)


def packed(value):
    return json.dumps(value, separators=(",", ":")).encode()


def digest(value):
    return sha256(packed(value)).hexdigest()


def archive(revision, path):
    raw = check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    ref = {"path": path, "sha256": sha256(raw).hexdigest()}
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw), ref


@lru_cache(maxsize=30)
def registered_hash(revision, path):
    return sha256(check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)).hexdigest()


@lru_cache(maxsize=12)
def full_sha(revision):
    return check_output(["git", "rev-parse", revision], cwd=ROOT).decode().strip()


def verify_registrations(assignment, design, code):
    for group, expected, paths in (("design", design, DESIGN_PATHS), ("code", code, CODE_PATHS)):
        binding = assignment[group]
        require(len(binding) == len(paths) and {x["path"] for x in binding} == paths,
                f"The family registration omits part of its frozen {group}")
        if expected is not None:
            require({full_sha(x["seal"]) for x in binding} == {expected}, f"One family changed its registered {group} seal")
        for reference in binding:
            require(registered_hash(reference["seal"], reference["path"]) == reference["sha256"],
                    f"An independently hashed family {group} input differs from its release")


@lru_cache(maxsize=8)
def excluded_pilots(seal):
    pilots = []
    seeds = set()
    for arm in BIAS:
        path = f"{ARTIFACT}/pilot/families/{arm}/root-0.json.gz"
        row, ref = archive(seal, path)
        require(row["bias"] == arm and row["registration"]["kind"] == "timing_only_outcomes_excluded_from_inference",
                "An excluded pilot was registered to the primary population")
        pilots.append({"bias": arm, **ref})
        values = set(row["assignment"]["lower_seeds"]) | {row["assignment"]["upper_seed"]}
        require(len(values) == 9 and seeds.isdisjoint(values), "The two excluded pilot assignments share a raw RNG label")
        seeds.update(values)
    return pilots, seeds


def rng_for(seed, *route):
    prefix = b"weighted-passing-particles-v1\x00"
    return Random(int.from_bytes(sha256(prefix + packed([seed, *route])).digest(), "big"))


def fraction(value):
    require(len(value) == 2 and all(type(v) is int for v in value) and value[1] > 0, f"Invalid exact weight {value}")
    return F(*value)


def ratio(value):
    return [value.numerator, value.denominator]


@dataclass(frozen=True)
class RawStage:
    laws: tuple
    width: int
    payers: tuple

    def check(self, pair, third):
        require(pair in self.payers and type(third) is int and 0 <= third <= self.width, "Unsupported native raw spelling")

    def p(self, spelling):
        pair, third = spelling
        self.check(pair, third)
        return F(1, 10 * len(self.payers)) if third == self.width else F(9, 10 * self.width * len(self.payers))

    def baseline(self, rng):
        pair = self.payers[rng.randrange(len(self.payers))]
        third = rng.randrange(self.width) if rng.randrange(10) <= 8 else self.width
        return pair, third

    @lru_cache(maxsize=256)
    def structural_initial(self):
        return tuple((pair, t) for pair in self.payers for t in range(self.width)
                     if t not in pair and max(*pair, t) >= ORIGINALS and tuple(sorted((*pair, t))) not in self.laws)

    def conditioned(self, rng, members, inside):
        choices = sorted(members) if inside else [(pair, t) for pair in self.payers for t in range(self.width + 1)
                                                  if (pair, t) not in members]
        slots = [self.width if t == self.width else 9 for _, t in choices]
        return exact_index(rng, choices, slots)


def exact_index(rng, items, units):
    mark = rng.randrange(sum(units))
    for item, size in zip(items, units, strict=True):
        if mark < size:
            return item
        mark -= size
    raise ValueError("Categorical selection fell outside support")


@lru_cache(maxsize=256)
def stage_of(laws):
    views = {v for law in laws for v in law}
    require(views == set(range(len(views))) and len(laws) == len(set(laws))
            and all(len(law) == 3 and tuple(sorted(set(law))) == law for law in laws),
            "A native stage has missing names, repeated laws, or malformed input")
    return RawStage(laws, len(views), tuple(sorted({p for law in laws for p in combinations(law, 2)})))


@dataclass
class Guide:
    mass: F
    count: int
    spellings: frozenset | None
    description: str


@dataclass
class Strand:
    laws: tuple
    birth: int
    raw: int
    mass: F
    phase: str
    start_birth: int
    start_raw: int
    rng: Random
    last: dict | None = None
    guide: Guide | None = None
    guided: bool = False
    split_class: bool | None = None
    terminal: bool = False
    markers: tuple = ()
    payers: tuple = ()
    start_width: int = ORIGINALS
    probes: int = 0
    accepted_history: tuple = ()
    raw_history: tuple = ()


def spelling(row):
    if isinstance(row, dict):
        return tuple(row.get("payer", row.get("held_pair"))), row["third"]
    pair, third = row
    return tuple(pair), third


def lower_selection(row):
    lower, scheduled = row["lower"], row["assignment"]["lower_seeds"]
    attempts = lower["attempts"]
    require([x["record"]["seed"] for x in attempts] == scheduled[:len(attempts)]
            and 0 < len(attempts) <= len(scheduled) == 8 and lower["fixed_historical_exclusions"] == 235,
            "The recorded lower offers differ from the independent eight-attempt schedule")
    valid = [a["qualified"] and a.get("fixed_historical_comparison", {}).get("inequivalent", False) for a in attempts]
    if lower["status"] == "enrolled":
        require(not any(valid[:-1]) and valid[-1] and lower["selected_seed"] == attempts[-1]["record"]["seed"]
                and row["real_start"] == attempts[-1]["record"]["thinned list"],
                "A selected lower roster skipped an eligible attempt or used a different thinned list")
    else:
        require(lower["status"] == "exhausted" and len(attempts) == len(scheduled) and not any(valid),
                "A lower-only family broke its eight-attempt exhaustion rule")


def first_panel(row, strand, path, family_seed, plan):
    stage = stage_of(strand.laws)
    pool = stage.structural_initial()
    nominated = [spelling(item) for item in row["nominees"]]
    require(row["birth"] == strand.birth and row["next_raw"] == strand.raw + 1 and row["structurally_possible_spellings"] == len(pool)
            and fraction(row["structural_mass"]) == sum(map(stage.p, pool), ZERO),
            "Initial nomination pool or exact native mass changed")
    if plan is not None:
        require(len(nominated) == min(plan["initial_panel_size"], len(pool))
                and (strand.birth - strand.start_birth) % plan["initial_stride"] == 0, "Initial panel size or stable-prefix stride differs")
    label = int.from_bytes(sha256(b"weighted-passing-particles-v1\x00" + packed(
        [family_seed, path, "initial-panel", strand.birth])).digest(), "big")
    require(label == row["independent_panel_seed"] and nominated == sorted(Random(label).sample(pool, len(nominated))),
            "Initial guide identities do not replay from the independent pre-draw panel seed")
    for item, key in zip(row["nominees"], nominated, strict=True):
        require(item["knot"] == list(sorted((*key[0], key[1]))) and fraction(item["native_mass"]) == stage.p(key),
                "The first-M guide charged a different spelling")
    selected = frozenset(spelling(x) for x in row["verified_qualified"])
    require(selected == {key for item, key in zip(row["nominees"], nominated, strict=True) if item["actual_qualifier"]}
            and len(selected) == len(row["verified_qualified"]), "First-M guide contains an untested or duplicated payer spelling")
    mass = sum(map(stage.p, selected), ZERO)
    require(mass == fraction(row["guide_mass"]), "First-M exact guide mass differs")
    return Guide(mass, len(selected), selected, "verified_initial_panel_subset")


def later_menu(row, strand):
    stage = stage_of(strand.laws)
    count, mass = row["qualified"], fraction(row["guide_mass"])
    require(row["birth"] == strand.birth and row["next_raw"] == strand.raw + 1
            and bool(count) == bool(mass) and row["stage_sha256"] in (None, digest(strand.laws)), "Later guide belongs to another raw/accepted prefix")
    listed = row.get("qualified_spellings_in_raw_order", row.get("spellings", row.get("qualified_spellings_exact")))
    members = None if count and listed is None else frozenset(map(spelling, listed or ()))
    if "qualified_spellings_in_raw_order" in row:
        require((row["held_pair_count"], row["present_names"]) == (len(stage.payers), stage.width)
                and fraction(row["native_single_old_spelling_mass"]) == F(9, 10 * len(stage.payers) * stage.width)
                and fraction(row["native_single_fresh_spelling_mass"]) == F(1, 10 * len(stage.payers))
                and list(map(spelling, listed)) == sorted(members), "Raw spellings use a different stable support or order")
        for item in listed:
            k = spelling(item)
            require(item["knot"] == list(sorted((*k[0], k[1]))) and fraction(item["baseline_mass"]) == stage.p(k),
                    "One later guide spelling uses another knot or native price")
    if members is not None:
        require(len(members) == count and sum(map(stage.p, members), ZERO) == mass, "Later guide identities disagree with its exact native mass")
        for pair, third in members:
            require(third < stage.width and third not in pair and tuple(sorted((*pair, third))) not in stage.laws,
                    "A later guide lists a repeat or a projected-state-preserving fresh knot")
    else:
        require(count * F(9, 10 * stage.width * len(stage.payers)) == mass, "Later existing-third guide price disagrees with its cardinality")
    return Guide(mass, count, members, "qualified_menu")


def raw_offer(strand, row, phase_count, mode):
    stage = stage_of(strand.laws)
    raw = row["raw"]
    number, next_birth, pair, third, law, status, reason = raw
    pair, law = tuple(pair), tuple(law)
    key = pair, third
    p = stage.p(key)
    expected_law = tuple(sorted((*pair, third)))
    require(number == strand.raw + 1 and next_birth == strand.birth + 1 and law == expected_law,
            "Native raw count, next accepted count, payer or actual knot differs")
    require(status in ("accepted", "rejected", "repeat") and (status == "repeat") == (third in pair or law in stage.laws),
            "A syntactic repeat cannot move the accepted clock")
    require(fraction(row["prior_mass"]) == strand.mass, "Credited raw ancestry uses a different incoming mass")
    proposal = row["proposal"]
    k = proposal["kernel"]
    require(p == fraction(proposal["baseline_mass"]), "Native spelling price differs")
    if k == "baseline":
        require(strand.split_class is None and stage.baseline(strand.rng) == key, "Baseline RNG does not reproduce the actual proposed spelling")
        require(strand.guide is None or not strand.guide.mass or strand.guided, "A first nonempty guide was silently bypassed")
        q, multiplier = p, ONE
        if not strand.guided:
            require(fraction(proposal["stratum_mass"]) == 0 and proposal["stratum_spellings"] == 0,
                    "An unguided baseline consumed a positive guide")
        phase_count["raw_rng_verified"] += 1
    else:
        guide = strand.guide
        require(guide is not None and 0 < guide.mass <= 1 and fraction(proposal["stratum_mass"]) == guide.mass
                and proposal["stratum_spellings"] == guide.count, "Biased offer was not on the registered first available guide")
        inside = proposal["inside_stratum"]
        require(type(inside) is bool and (guide.spellings is None or inside == (key in guide.spellings)),
                "Observed spelling membership disagrees with the pre-draw guide")
        if k == "boosted_once":
            require(mode == "defensive" and not strand.guided and strand.split_class is None, "Defensive one-shot guide repeated")
            guide_branch = strand.rng.randrange(2) == 0
            require(proposal["guide_component_chosen"] == guide_branch and (not guide_branch or inside),
                    "Defensive component draw differs")
            q = p * (F(1, 2) + (1 / (2 * guide.mass) if inside else ZERO))
            multiplier = p / q
            if guide_branch and guide.spellings is None:
                strand.rng.randrange(9 * guide.count)
                phase_count["guided_choice_identity_unavailable"] += 1
            else:
                actual = stage.conditioned(strand.rng, guide.spellings, True) if guide_branch else stage.baseline(strand.rng)
                require(actual == key, "Defensive actual spelling RNG differs")
                phase_count["raw_rng_verified"] += 1
            phase_count["guided_outside_draws"] += not inside
            phase_count["guides"] += 1
        else:
            require(k == "stratified_once" and mode == "stratified" and strand.guided
                    and strand.split_class is inside, "Stratified conditional choice lacks its declared split ancestry")
            class_mass = guide.mass if inside else 1 - guide.mass
            require(class_mass > 0, "A stratified class was drawn with no baseline support")
            q, multiplier = p / class_mass, ONE
            if guide.spellings is None:
                units = int(class_mass * 10 * stage.width * len(stage.payers))
                strand.rng.randrange(units)
                phase_count["guided_choice_identity_unavailable"] += 1
            else:
                require(stage.conditioned(strand.rng, guide.spellings, inside) == key, "Stratified conditional spelling RNG differs")
                phase_count["raw_rng_verified"] += 1
            phase_count["guided_outside_draws"] += not inside
            strand.split_class = None
        strand.guided = True
        phase_count["missing_later_guide_identities"] += guide.spellings is None
    require(q == fraction(proposal["proposal_mass"]) and multiplier == fraction(row["multiplier"])
            and strand.mass * multiplier == fraction(row["mass"]),
            "Exact chosen-offer P/Q or stratum path mass disagrees")
    strand.mass *= multiplier
    strand.raw += 1
    strand.last = row
    strand.raw_history += (raw,)
    event = row["accepted_event"]
    phase_count.update(raw_offers=1)
    phase_count[status] += 1
    if status != "accepted":
        require(event is None and (reason is None) == (status == "repeat"), "A refusal or repeat wrote an accepted event")
        return None
    donors = [i for i, law_ in enumerate(stage.laws) if set(pair) < set(law_)]
    after = stage.laws + (law,)
    require(event["raw_draw"] == number and event["birth"] == next_birth and event["held_pair"] == list(pair)
            and event["third"] == third and event["knot"] == list(law) and event["verdict"] == status
            and event["gate_reason"] == reason and event["payer_roster_indices"] == donors and donors
            and event["stage_sha256"] == digest(after), "A native accepted event has wrong payer evidence or prefix hash")
    strand.laws, strand.birth, strand.guide = after, next_birth, None
    strand.payers += (pair,)
    strand.accepted_history += (event,)
    return law, law[-1] == stage.width, reason


def stratify(row, current, all_strands, population, seed, stats):
    path = row["path"]
    guide = current.guide
    require(guide is not None and guide.mass > 0 and not current.guided and not current.terminal
            and row["birth"] == current.birth and row["raw_before"] == current.raw
            and fraction(row["mass"]) == current.mass and fraction(row["stratum_mass"]) == guide.mass,
            "A split changed its predecessor, phase, clock or exact guide mass")
    children = []
    for inside, share in ((True, guide.mass), (False, 1 - guide.mass)):
        if share:
            child = f"{path}/split{current.raw + 1}{'in' if inside else 'out'}"
            require(child not in all_strands, "A split reuses a live path")
            all_strands[child] = Strand(current.laws, current.birth, current.raw, current.mass * share, current.phase,
                                        current.start_birth, current.start_raw, rng_for(seed, child, "native"),
                                        guide=guide, guided=True, split_class=inside, markers=current.markers, payers=current.payers,
                                        start_width=current.start_width, probes=current.probes,
                                        accepted_history=current.accepted_history, raw_history=current.raw_history)
            population.add(child)
            children.append({"path": child, "fraction": ratio(share)})
    require(children == row["children"] and sum((all_strands[c["path"]].mass for c in children), ZERO) == current.mass,
            "A stratified split dropped its complement or changed its real starting mass")
    current.terminal = True
    stats["guides"] += 1


def offspring(row, closed, strands, seed, phase, next_phase, starts, number=None):
    ready = [(path, s) for path, s, _, mark_ready in closed if mark_ready]
    weights = [s.mass for _, s in ready]
    total = sum(weights, ZERO)
    children = row["children"]
    require(ready and fraction(row["ready_mass"]) == total and row["ready_count"] == len(ready)
            and row["parent_masses"] == [{"path": path, "mass": ratio(s.mass)} for path, s in ready]
            and children and (number is None or len(children) == number), "Resampling used a nonready hit or changed the family mass")
    common_scale = lcm(*(v.denominator for v in weights))
    slots = [int(v * common_scale) for v in weights]
    rng = rng_for(seed, phase, "resampling")
    equal_weight = total / len(children)
    for ordinal, child in enumerate(children):
        parent_path, parent = exact_index(rng, ready, slots)
        name = f"{parent_path}/{phase}-clone-{ordinal}"
        require(child == {"child": name, "parent": parent_path, "mass": ratio(equal_weight),
                          "parent_selection_probability": ratio(parent.mass / total)} and name not in strands,
                "Clone chose another weighted parent or mispriced its carried mass")
        strands[name] = Strand(parent.laws, parent.birth, parent.raw, equal_weight, next_phase, parent.birth, parent.raw,
                               rng_for(seed, name, "native"), markers=parent.markers, payers=parent.payers,
                               start_width=stage_of(parent.laws).width,
                               accepted_history=parent.accepted_history, raw_history=parent.raw_history)
        starts[next_phase].add(name)
    require(sum((strands[c["child"]].mass for c in children), ZERO) == total, "Cloning changed the sum of eligible arriving weights")


def summarize_root(row, plan=None, *, check=None):
    mode, seed, family = row["bias"], row["family_seed"], row["family"]
    require(mode in BIAS, "Unregistered proposal arm")
    lower_selection(row)
    limits = MARK_WINDOW if plan is None else {p: values[0] for p, values in plan["limits"].items()}
    raw_caps = {p: 512 for p in PHASES} if plan is None else {p: values[1] for p, values in plan["limits"].items()}
    counts, reasons, markers = ({p: Counter() for p in PHASES} for _ in range(3))
    observations = {p: [] for p in PHASES}
    created_paths, phase_starts = ({p: set() for p in PHASES} for _ in range(2))
    strands = {}
    base = tuple(map(tuple, row["real_start"] or ()))
    if base:
        require(stage_of(base).width == ORIGINALS, "Original starting labels changed")
        strands["root"] = Strand(base, 0, 0, ONE, "initial", 0, 0, rng_for(seed, "root", "native"))
        created_paths["initial"].add("root")
        phase_starts["initial"].add("root")
    else:
        require(not row["ledger"] and row["lower"]["status"] == "exhausted", "Lower-exhausted family opened an upper path")
        for counter in reasons.values():
            counter["lower_exhausted"] = 1
    leaves = []
    resampled = set()
    phase_seen = 0
    for entry in row["ledger"]:
        kind = entry["kind"]
        phase = entry["after_phase"] if kind == "resample" else entry["phase"]
        phase_index = PHASES.index(phase)
        require(phase_index >= phase_seen, "Family ledger changes a passed phase")
        phase_seen = phase_index
        if kind == "resample":
            require(phase not in resampled and phase_index < 3, "A phase was resampled twice or cloned after final success")
            require(all(strands[p].terminal for p in created_paths[phase]), "A phase cloned before accounting all of its first-hit strands")
            resampled.add(phase)
            after = PHASES[phase_index + 1]
            count = None if plan is None else plan["populations"][phase_index + 1]
            offspring(entry, observations[phase], strands, seed, phase, after, phase_starts, count)
            created_paths[after].update(phase_starts[after])
            continue
        path = entry["path"]
        s = strands[path]
        require(s.phase == phase and not s.terminal, "An event advanced a closed branch or the wrong scientific phase")
        require(kind == "first_hit" or s.last is None or not s.last["proposal"].get("inside_stratum"),
                "An inside-guide draw did not trigger its verified first hit")
        counter = counts[phase]
        if kind == "initial_probe_panel":
            require(phase == "initial" and s.guide is None and not s.guided, "A first-M panel was reopened at the same stable prefix")
            s.guide = first_panel(entry, s, path, seed, None if plan is None else plan["guidance"])
            s.probes += 1
            counter.update(initial_probe_sites=1, initial_nominees=len(entry["nominees"]))
        elif kind == "prospective_menu_readout":
            require(phase != "initial" and s.guide is None and not s.guided, "A later guide was reopened at the same stable prefix")
            s.guide = later_menu(entry, s)
            if stage_of(s.laws).width > s.start_width or s.guide.mass:
                s.probes += 1
            counter["later_measured_menus"] += 1
        elif kind == "guidance_budget_exhausted":
            require(not s.guided and (s.guide is None or not s.guide.mass) and s.birth == entry["birth"]
                    and s.raw == entry["raw_before"] and s.probes == entry["probes"],
                    "A guidance budget dropped a positive guide or changed its exact survey or raw clock")
            if plan is not None:
                limit = plan["guidance"]["initial_max_panels" if phase == "initial" else "later_max_menu_sites"]
                require(s.probes == limit, "Guidance budget was exhausted at a different number of charged prefixes")
            s.guided = True
            counter["guidance_budgets_exhausted"] += 1
        elif kind == "stratify":
            require(mode == "stratified", "A defensive family opened two conditional children")
            stratify(entry, s, strands, created_paths[phase], seed, counter)
        elif kind == "raw":
            require(s.birth - s.start_birth < limits[phase] and s.raw - s.start_raw < raw_caps[phase],
                    "A raw offer falls beyond the registered accepted or raw phase clock")
            if not s.guided:
                if phase != "initial":
                    require(s.guide is not None, "An unguided later raw attempt lacks a pre-draw menu")
                elif plan is not None and s.guide is None and (s.birth - s.start_birth) % plan["guidance"]["initial_stride"] == 0:
                    require(not stage_of(s.laws).structural_initial(), "A structurally eligible initial guide prefix was skipped")
            before = s.laws
            accepted = raw_offer(s, entry, counter, mode)
            if check is not None:
                check.raw(before, s, entry, accepted)
        elif kind == "first_hit":
            require(s.last and s.last["accepted_event"] and entry["mark"]["birth"] == s.birth
                    and entry["raw_clock"] == s.raw and fraction(entry["mass"]) == s.mass
                    and entry["ready_for_next"] == (entry["terminal_reason"] is None), "A first hit lacks the just-accepted law, mass or readiness")
            s.terminal = True
            s.markers += (entry["mark"],)
            certificate = entry.get("certificate")
            if plan is not None or certificate is not None:
                require(certificate is not None and packed(certificate["base"]) == packed(base)
                        and packed(certificate["events"]) == packed(s.accepted_history)
                        and packed([m["decision"] for m in certificate["marks"]]) == packed(s.markers)
                        and tuple(m["phase"] for m in certificate["marks"]) == PHASES[:len(s.markers)],
                        "A milestone certificate changes the actual per-lineage accepted path or its predecessor marks")
                if phase in ("use", "passing"):
                    require(packed(certificate["raw"]) == packed(s.raw_history)
                            and certificate["raw_draws"] == s.raw and packed(certificate["stage"]) == packed(s.laws),
                            "A U/U2 certificate lost an ordinary refusal, repeat, or inherited real prefix")
            if s.last["proposal"].get("inside_stratum") is False:
                counter["complement_hit_at_guided_raw"] += 1
            if check is not None:
                check.mark(base, s, entry)
            observations[phase].append((path, s, entry, entry["ready_for_next"]))
            counter["first_hits"] += 1
            if phase_index >= 2:
                grade = entry["novelty"]
                label = REPORTED_GRADES[grade["status"]]
                markers[phase][label] += s.mass
            leaves.append(("first_hit", path, s))
        elif kind == "stop":
            require(fraction(entry["mass"]) == s.mass and entry["birth"] == s.birth and entry["raw_clock"] == s.raw,
                    "A terminal loss uses another weight or clock")
            reason = entry["reason"]
            if reason.endswith("_raw_cap"):
                require(s.raw - s.start_raw == raw_caps[phase], "A raw ceiling was reported before its final native offer")
            if reason.endswith("_accepted_cap") or reason == f"{phase}_cap":
                require(s.birth - s.start_birth == limits[phase], "An accepted ceiling was reported before its final write")
            s.terminal = True
            reasons[phase][reason] += 1
            leaves.append((reason, path, s))
        else:
            raise ValueError(f"Unknown weighted ledger event {kind}")
    require(all(s.terminal for s in strands.values()), "A sampled weighted strand has no recorded terminal or split")
    output = {"family": family, "bias": mode, "lower": row["lower"]["status"], "real_start_sha256": digest(base),
              "lower_selected_seed": row["lower"].get("selected_seed"), "lower_attempts": len(row["lower"]["attempts"]),
              "first_hits_available_for_grading": [], "phases": {}}
    for index, phase in enumerate(PHASES):
        obs = observations[phase]
        hit = sum((s.mass for _, s, _, _ in obs), ZERO)
        ready = sum((s.mass for _, s, _, viable in obs if viable), ZERO)
        bound = 2 ** (index + 1) if mode == "defensive" else 1
        settled = sum((s.mass for kind, _, s in leaves if kind != "first_hit" and s.phase == phase), ZERO)
        printed = row["phases"][phase]
        count = counts[phase]
        require(hit == fraction(printed["first_hit_mass"]) and ready == fraction(printed["ready_next_mass"])
                and 0 <= ready <= hit <= bound and printed["starts"] == len(phase_starts[phase])
                and dict(reasons[phase]) == printed["terminals"], "Phase report differs from independently credited strands")
        if index < 3:
            require((phase in resampled) == bool(ready), "The next milestone phase lacks exactly the viable-hit population")
        common_fields = {"accepted_births": "accepted", "refused_offers": "rejected", "repeats": "repeat", "first_hits": "first_hits",
                         "raw_offers": "raw_offers", "guides": "guides", "initial_probe_sites": "initial_probe_sites",
                         "initial_nominees": "initial_nominees", "later_measured_menus": "later_measured_menus",
                         "guidance_budgets_exhausted": "guidance_budgets_exhausted"}
        for label, raw_label in common_fields.items():
            if label in printed:
                require(printed[label] == count[raw_label], f"Producer phase counter disagrees for {phase}/{label}")
        if index >= 2:
            require(sum(markers[phase].values(), ZERO) == hit, "Novelty mass lost or double-counted a successful occurrence")
            for path, strand, event, _ in obs:
                physical = [{"birth": w["birth"], "knot": w["knot"], "payer": w["held_pair"], "third": w["third"]}
                            for w in strand.accepted_history]
                output["first_hits_available_for_grading"].append({
                    "phase": phase, "path": path, "birth": strand.birth, "mass": ratio(strand.mass),
                    "stage_sha256": digest(strand.laws),
                    "event_sha256": digest(event), "raw_history_sha256": digest(strand.raw_history),
                    "accepted_history_sha256": digest(strand.accepted_history), "physical_prefix_sha256": digest((base, physical))})
        cap_mass = {}
        for kind, _, s in leaves:
            if s.phase == phase and kind != "first_hit":
                cap_mass[kind] = cap_mass.get(kind, ZERO) + s.mass
        serialized_stops = {k: ratio(v) for k, v in sorted(cap_mass.items())}
        if "terminal_mass_by_reason" in printed:
            require(serialized_stops == printed["terminal_mass_by_reason"], "A terminal reason uses the wrong accumulated weighted mass")
        output["phases"][phase] = {"hit_mass": ratio(hit), "ready_mass": ratio(ready), "no_hit_terminal_mass": ratio(settled),
                                   "analytic_bound": bound, "starts": len(phase_starts[phase]), "counts": dict(count),
                                   "stop_reasons": dict(reasons[phase]), "no_hit_masses": serialized_stops,
                                   "novelty_masses": {k: ratio(v) for k, v in markers[phase].items()}}
    if check is not None:
        check.complete(base, leaves)
    return output


def metrics(values, bound, alpha):
    n = len(values)
    mean = sum(values, ZERO) / n
    positives = sum(v > 0 for v in values)
    radius = bound * sqrt(log(2 / alpha) / (2 * n))
    positive_weights = sum((x * x for x in values), ZERO)
    se = stdev(map(float, values)) / sqrt(n) if n > 1 else None
    z = NormalDist().inv_cdf(1 - alpha / 2)
    nominal = [min(1.0, max(0.0, float(mean) + sign * z * se)) for sign in (-1, 1)] if se is not None and positives else None
    return {"n": n, "nonzero": positives, "mean": ratio(mean), "mean_decimal": float(mean),
            "se": se, "nominal_normal_interval": nominal,
            "mass_effective_families": float(sum(values) ** 2 / positive_weights) if positive_weights else 0.0,
            "interval": [min(1, max(0, float(mean) - radius)), min(1, float(mean) + radius)],
            "zero_one_sided_upper": min(1, -bound * expm1(log(alpha) / n)) if not positives else None, "bound": bound}


def interval(result):
    return [result["interval"][0], min(result["interval"][1], result["zero_one_sided_upper"])
            if result["zero_one_sided_upper"] is not None else result["interval"][1]]


def total_assessment(records, *, alpha=0.05):
    arms = {arm: sorted((r for r in records if r["bias"] == arm), key=lambda r: r["family"]) for arm in BIAS}
    out = {"pointwise_alpha": alpha, "registered_stage_comparison_count": 8, "joint_alpha": alpha, "bonferroni_number": 20, "arms": {}}
    # Per arm, four level masses and two triples (new, repetition, new+unresolved).
    # The signed phase and novelty reports share the same simultaneous envelope.
    # Each reported simultaneous metric can intersect two distinct confidence
    # procedures. Budget each procedure separately before doing so.
    shared_alpha = alpha / (2 * out["bonferroni_number"])
    for arm, families in arms.items():
        if not families:
            continue
        require(len({row["family"] for row in families}) == len(families), "An independent root family is counted more than once")
        tab = out["arms"][arm] = {}
        out.setdefault("lower_dispositions", {})[arm] = dict(Counter(f["lower"] for f in families))
        for phase in PHASES:
            rows = [fam["phases"][phase] for fam in families]
            levels = [fraction(row["hit_mass"]) for row in rows]
            bound = rows[0]["analytic_bound"]
            per = metrics(levels, bound, alpha)
            joint = metrics(levels, bound, shared_alpha)
            original = metrics(levels, bound, alpha / out["registered_stage_comparison_count"])
            tab[phase] = {"pointwise": per, "simultaneous_interval": interval(joint),
                          "registered_simultaneous_stage_interval": original["interval"],
                          "registered_simultaneous_all_zero_upper": original["zero_one_sided_upper"]}
            work = Counter()
            stopped = Counter()
            for row in rows:
                work.update(row["counts"])
                stopped.update({reason: fraction(mass) for reason, mass in row["no_hit_masses"].items()})
            tab[phase]["work"] = dict(work)
            tab[phase]["mean_no_hit_mass_by_reason"] = {reason: ratio(value / len(rows)) for reason, value in sorted(stopped.items())}
            tab[phase]["mean_hit_mass_not_ready"] = ratio(sum(
                (fraction(row["hit_mass"]) - fraction(row["ready_mass"]) for row in rows), ZERO) / len(rows))
            if phase in ("use", "passing"):
                subsets = [row["novelty_masses"] for row in rows]
                new = [fraction(x.get("verified_new", (0, 1))) for x in subsets]
                repeat = [fraction(x.get("verified_repetition", (0, 1))) for x in subsets]
                upper = [p - r for p, r in zip(levels, repeat, strict=True)]
                narrow = metrics(new, bound, shared_alpha)
                old = metrics(repeat, bound, shared_alpha)
                wide = metrics(upper, bound, shared_alpha)
                denom = sum(levels, ZERO)
                lo_denom, hi_denom = interval(joint)
                lo_new, _ = interval(narrow)
                _, hi_possible = interval(wide)
                tab[phase]["novelty"] = {"new": narrow, "repeat": old, "unresolved_mean": ratio(sum((u - a for u, a in zip(upper, new, strict=True)), ZERO) / len(rows)),
                                         "possible_new": wide, "point_identification": [ratio(sum(new, ZERO) / denom), ratio(sum(upper, ZERO) / denom)] if denom else None,
                                         "simultaneous_conditional_interval": [lo_new / hi_denom, min(1, hi_possible / lo_denom)] if lo_denom else None}
        tab["adjacent_levels"] = {}
        for before, after in zip(PHASES[:-1], PHASES[1:], strict=True):
            rows = [tuple(fraction(f["phases"][p]["hit_mass"]) for p in (before, after)) for f in families]
            first, second = tab[before], tab[after]
            p1, p2 = (fraction(item["pointwise"]["mean"]) for item in (first, second))
            q = p2 / p1 if p1 else None
            lo1, hi1 = first["simultaneous_interval"]
            lo2, hi2 = second["simultaneous_interval"]
            variance_covariance = covariance(*zip(*rows, strict=True)) if len(rows) > 1 else None
            se_delta = stdev(float(hi - q * lo) for lo, hi in rows) / (sqrt(len(rows)) * float(p1)) if q is not None and len(rows) > 1 else None
            tab["adjacent_levels"][f"{after}_given_{before}"] = {"ratio_of_means": ratio(q) if q is not None else None,
                                                                  "within_family_covariance": variance_covariance,
                                                                  "covariance_adjusted_nominal_se": se_delta,
                                                                  "simultaneous_interval": [lo2 / hi1, min(1, hi2 / lo1)] if lo1 else None}
    if all(arms.values()):
        left, right = (out["arms"][arm] for arm in BIAS)
        paired = all(len(arms[arm]) == len(arms[BIAS[0]]) for arm in BIAS) and all(
            a["family"] == b["family"] and a["real_start_sha256"] == b["real_start_sha256"]
            and a.get("lower_seeds") == b.get("lower_seeds") for a, b in zip(*arms.values(), strict=True))
        out["contrast"] = {"paired_by_matching_exact_lower_assignment": paired, "defensive_minus_stratified": {}}
        for phase in PHASES:
            pA, pB = (fraction(tab[phase]["pointwise"]["mean"]) for tab in (left, right))
            loA, hiA = left[phase]["simultaneous_interval"]
            loB, hiB = right[phase]["simultaneous_interval"]
            paired_se = None
            if paired and len(arms[BIAS[0]]) > 1:
                diffs = [float(fraction(a["phases"][phase]["hit_mass"]) - fraction(b["phases"][phase]["hit_mass"]))
                         for a, b in zip(*arms.values(), strict=True)]
                paired_se = stdev(diffs) / sqrt(len(diffs))
            se_a, se_b = (tab[phase]["pointwise"]["se"] for tab in (left, right))
            se = paired_se if paired else sqrt(se_a**2 + se_b**2) if se_a is not None and se_b is not None else None
            distance = float(pA - pB)
            margin = NormalDist().inv_cdf(1 - alpha / 2) * se if se is not None else None
            nominal_diff = [distance - margin, distance + margin] if margin is not None and (pA or pB) else None
            marginal = [tab[phase]["pointwise"]["nominal_normal_interval"]
                        or [0, tab[phase]["pointwise"]["zero_one_sided_upper"]]
                        for tab in (left, right)]
            overlap = None if any(None in bar for bar in marginal) else max(w[0] for w in marginal) <= min(w[1] for w in marginal)
            excludes_zero = nominal_diff is not None and not nominal_diff[0] <= 0 <= nominal_diff[1]
            out["contrast"]["defensive_minus_stratified"][phase] = {"difference": ratio(pA - pB), "paired_se": paired_se,
                                                                  "root_family_difference_se": se,
                                                                  "nominal_95_percent_difference_interval": nominal_diff,
                                                                  "marginal_interval_overlap_under_registered_rule": overlap,
                                                                  "marginal_intervals_used": marginal,
                                                                  "difference_interval_excludes_zero": excludes_zero,
                                                                  "withhold_combined_conclusion": excludes_zero or overlap is False,
                                                                  "simultaneous_interval": [max(-1, loA - hiB), min(1, hiA - loB)]}
    return out


def check_schedule(plan):
    rows = []
    namespace = plan["seed_derivation"]["namespace"]
    for arm in BIAS:
        for i, family in enumerate(plan["arms"][arm]):
            def label(kind, slot):
                hashed = sha256(packed([namespace, arm, i, kind, slot])).digest()
                return int.from_bytes(hashed[:8], "big") >> 4
            require(family["family"] == i and family["lower_seeds"] == [label("lower", j) for j in range(8)]
                    and family["upper_seed"] == label("upper", 0), "The frozen family seeds differ from independent label derivation")
            rows.extend([*family["lower_seeds"], family["upper_seed"]])
    require(len(rows) == len(set(rows)) and plan["populations"][0] == 1, "Frozen original family labels repeat")
    return set(rows)


def compare_issued(summary, cohorts, refs):
    require(tuple(summary["event_order"]) == PHASES and summary["first_hit_tie_broken_route"],
            "The issued comparison estimated a different event or tie policy")
    printed_files = {((fam["bias"], fam["family"])): fam["sha256"] for fam in summary["families"]}
    require(printed_files == refs, "The complete summary attaches a different set of family receipt bytes")
    mappings = {"n_independent_root_families": "n", "nonzero_families": "nonzero",
                "mean": "mean", "mean_decimal": "mean_decimal", "root_family_se": "se",
                "mass_effective_family_count": "mass_effective_families", "bounded_interval": "interval",
                "one_sided_all_zero_upper": "zero_one_sided_upper", "analytic_family_bound": "bound"}
    for arm in BIAS:
        report = summary["arms"][arm]
        for cohort in ("per_lower_enrollment_attempt", "conditional_on_lower_enrollment"):
            match = cohorts[cohort]["arms"].get(arm)
            claimed = report[cohort]
            require((match is None) == (claimed is None), "The reported lower-enrollment conditioning differs")
            if match is None:
                continue
            for phase in PHASES:
                old, own = claimed[phase], match[phase]["pointwise"]
                for k, l in mappings.items():
                    values = zip(old[k], own[l], strict=True) if isinstance(old[k], list) else [(old[k], own[l])]
                    require(all(abs(a - b) <= 1e-12 if isinstance(a, float) else a == b for a, b in values),
                            f"Producer/root-family interval or estimate differs at {arm}/{cohort}/{phase}/{k}")
        ours = cohorts["per_lower_enrollment_attempt"]["arms"][arm]
        require(report["assigned"] == ours["initial"]["pointwise"]["n"]
                and report["enrolled"] == cohorts["conditional_on_lower_enrollment"]["arms"].get(arm, {}).get("initial", {}).get("pointwise", {}).get("n", 0),
                "Producer reports a different lower-enrollment denominator")
        for phase, row in ours.items():
            if phase not in PHASES:
                continue
            public = report["native_work"][phase]
            for official, counter in (("accepted_births", "accepted"), ("raw_offers", "raw_offers"), ("first_hits", "first_hits")):
                require(public[official] == row["work"].get(counter, 0), "Summary has a different native-work denominator")
            require(public["mean_mass_stopping_by_reason_per_attempt"] == row["mean_no_hit_mass_by_reason"],
                    "Aggregate stopped mass differs from independently summed family accounting")
            if phase in ("use", "passing"):
                nm = row["novelty"]
                require(report["online_novelty_provisional"][phase] == {"verified_new": nm["new"]["mean"],
                        "verified_repetition": nm["repeat"]["mean"], "unclassified": nm["unresolved_mean"]},
                        "Aggregate novelty mass disagrees with disjoint weighted hit categories")


def incorporate_stage_checks(audit, imported, reference):
    """Carry earlier exact checks forward only on the same immutable family bytes."""
    for prior in imported:
        require(prior["file"] == reference, "An earlier scientific audit belongs to different released family bytes")
        result = prior["scientific_stage_checks"]
        require(result is not None, "An earlier receipt carries no independent scientific check")
        if result["all_accepted_prefixes_follow_from_endpoint_gates_and_old_equal_evidence"]:
            audit["all_accepted_prefixes_follow_from_endpoint_gates_and_old_equal_evidence"] = True
            for key in ("full_endpoint_gate_count", "refusal_checks", "native_counts"):
                audit[key] = result[key]
        current = {(m["phase"], m["path"], m["stage_sha256"]): m for m in audit["signed_marks"]}
        for m in result["signed_marks"]:
            matched = current[m["phase"], m["path"], m["stage_sha256"]]
            require(all(json.dumps(m[k], sort_keys=True) == json.dumps(matched[k], sort_keys=True)
                        for k in ("axes", "excluded", "paid_knot", "literal_signed_cuts")),
                    "An earlier matched signed reading differs on its immutable stage")
            if m.get("reader_replay"):
                matched["reader_replay"] = m["reader_replay"]
        for r in result["earlier_selection_replays"]:
            if r not in audit["earlier_selection_replays"]:
                audit["earlier_selection_replays"].append(r)
    return audit


def reconcile_summary(revision, folder, prior, output):
    previous, target = (HERE / p for p in (prior, output))
    require(previous.resolve().parent == HERE and target.resolve().parent == HERE and previous != target,
            "Summary reconciliation needs a separate owned receipt")
    raw = previous.read_bytes()
    checked = json.loads(gzip.decompress(raw) if previous.suffix == ".gz" else raw)
    require(not checked["partial_release_not_the_full_inferential_cohort"] and not checked["timing_only_not_inference"],
            "A primary summary cannot be compared against a partial or timing-only population")
    check_output(["git", "merge-base", "--is-ancestor", checked["release"], revision], cwd=ROOT)
    summary, source = archive(revision, f"{folder}/summary.json")
    refs = {(f["bias"], f["family"]): f["file"]["sha256"] for f in checked["family_receipts"]}
    compare_issued(summary, checked["assessment"], refs)
    receipt = {"raw_release": checked["release"], "summary_release": full_sha(revision), "checked_roots": len(refs),
               "independent_replay": {"path": prior, "sha256": sha256(raw).hexdigest()}, "summary": source,
               "all_point_estimates_family_intervals_native_counts_and_online_grades_match": True}
    target.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps(receipt, indent=2))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("revision")
    parser.add_argument("--folder", default=ARTIFACT)
    parser.add_argument("--write", default="ledger_replay.json")
    parser.add_argument("--design")
    parser.add_argument("--code")
    parser.add_argument("--partial", action="store_true")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--family-limit-per-arm", type=int)
    parser.add_argument("--only-family", action="append", help="Limit a released diagnostic to selected ARM:INDEX roots")
    parser.add_argument("--timing-only", action="store_true")
    parser.add_argument("--science", action="store_true")
    parser.add_argument("--sample-full-families-per-arm", type=int, default=0)
    parser.add_argument("--sample-refusals-per-phase", type=int, default=1)
    parser.add_argument("--sample-source-readers-per-family", type=int, default=0)
    parser.add_argument("--sample-paid-positives-per-phase-per-arm", type=int, default=1)
    parser.add_argument("--stage-controls", action="append", default=[])
    parser.add_argument("--progress", action="store_true")
    parser.add_argument("--summary-only", help="Reconcile an issued summary against a full independent earlier replay")
    args = parser.parse_args()
    if args.summary_only:
        reconcile_summary(args.revision, args.folder, args.summary_only, args.write)
        return
    require(not args.live or args.partial and args.design, "Live use is only a diagnostic on a preregistered partial release")
    if args.live:
        paths = [p.relative_to(ROOT).as_posix() for p in (ROOT / args.folder / "families").glob("*/*.json.gz")]
    else:
        paths = check_output(["git", "ls-tree", "-r", "--name-only", args.revision, "--", args.folder], cwd=ROOT).decode().splitlines()
    files = [p for p in paths if p.startswith(f"{args.folder}/families/") and p.endswith(".json.gz")]
    if args.family_limit_per_arm is not None:
        files = [p for p in files if int(Path(p).stem.removesuffix(".json").split("-")[-1]) < args.family_limit_per_arm]
    files.sort(key=lambda p: (Path(p).parent.name, int(Path(p).stem.removesuffix(".json").split("-")[-1])))
    if args.only_family:
        requested = set(args.only_family)
        files = [p for p in files if f"{Path(p).parent.name}:{Path(p).stem.removesuffix('.json').split('-')[-1]}" in requested]
        require(args.partial and len(files) == len(requested), "Targeted scientific replay requires its exact released diagnostic roots")
    require(files, "The released commit has no recorded root family")
    plan = None
    design_seal = full_sha(args.design) if args.design else None
    code_seal = full_sha(args.code) if args.code else None
    if args.design:
        plan, _ = archive(design_seal, SEED_FILE)
        planned_seeds = check_schedule(plan)
        check_output(["git", "merge-base", "--is-ancestor", design_seal, args.revision], cwd=ROOT)
    if args.code:
        check_output(["git", "merge-base", "--is-ancestor", code_seal, args.revision], cwd=ROOT)
    pilots, pilot_seeds = excluded_pilots(code_seal) if code_seal and plan is not None else (None, set())
    if plan is not None:
        require(planned_seeds.isdisjoint(pilot_seeds), "Excluded timing seed labels overlap the registered probability roots")
    if args.science:
        from stage_checks import StageAudit
    require(not args.stage_controls or args.science, "Earlier scientific controls can only be incorporated in a new signed-mode audit")
    retained = {}
    inputs = []
    for file in args.stage_controls:
        source = (HERE / file).resolve()
        require(source.parent == HERE, "Earlier stage controls must be the owned independent receipts")
        raw = source.read_bytes()
        prior = json.loads(raw)
        inputs.append({"file": source.name, "sha256": sha256(raw).hexdigest()})
        for family in prior["family_receipts"]:
            retained.setdefault((family["bias"], family["family"]), []).append(family)
    family_receipts = []
    references = {}
    quota = {arm: {phase: args.sample_paid_positives_per_phase_per_arm for phase in ("use", "passing")} for arm in BIAS}
    for path in files:
        began = perf_counter()
        if args.live:
            blob = (ROOT / path).read_bytes()
            body = json.loads(gzip.decompress(blob))
            reference = {"path": path, "sha256": sha256(blob).hexdigest()}
        else:
            body, reference = archive(args.revision, path)
        assignment = body["assignment"]
        family, arm = body["family"], body["bias"]
        require(path == f"{args.folder}/families/{arm}/root-{family}.json.gz" and body["family_seed"] == assignment["upper_seed"],
                "A path ledger carries another registered root assignment")
        require(args.timing_only == (body["registration"].get("kind") == "timing_only_outcomes_excluded_from_inference"),
                "A timing-only family would enter the inferential cohort")
        if plan is not None:
            require(assignment == plan["arms"][arm][family], "A scored root changed its sealed lower or upper assignment")
            verify_registrations(body["registration"], design_seal, code_seal)
            if pilots is not None:
                require(body["registration"]["excluded_timing_pilots"] == pilots, "A scored root changes its excluded timing-pilot authority")
        references[arm, family] = reference["sha256"]
        audit = StageAudit(full_family=family < args.sample_full_families_per_arm,
                           refusal_sites=args.sample_refusals_per_phase, higher_sites=args.sample_source_readers_per_family,
                           paid_quota=quota[arm]) if args.science else None
        receipt = summarize_root(body, plan, check=audit)
        verified_stage = incorporate_stage_checks(audit.summary(), retained.get((arm, family), []), reference) if audit else None
        family_receipts.append(receipt | {"file": reference, "lower_seeds": assignment["lower_seeds"],
                                          "scientific_stage_checks": verified_stage})
        if args.progress:
            print(f"{arm}/{family} checked in {perf_counter() - began:.2f} s", file=sys.stderr, flush=True)
    if plan is not None and not args.partial:
        require(set(references) == {(arm, row["family"]) for arm in BIAS for row in plan["arms"][arm]},
                "Scored receipt is neither the complete frozen cohort nor an authorized partial run")
    eligible = [row for row in family_receipts if row["lower"] == "enrolled"]
    cohorts = {"per_lower_enrollment_attempt": total_assessment(family_receipts),
               "conditional_on_lower_enrollment": total_assessment(eligible)}
    summary_path = f"{args.folder}/summary.json"
    summary_ref = None
    if summary_path in paths:
        summary, summary_ref = archive(args.revision, summary_path)
        compare_issued(summary, cohorts, references)
    out = {"release": full_sha(args.revision), "design": design_seal, "implementation": code_seal,
           "timing_only_not_inference": args.timing_only,
           "partial_release_not_the_full_inferential_cohort": args.partial,
           "reused_earlier_stage_controls": inputs,
           "issued_summary_matched": summary_ref, "family_receipts": family_receipts, "assessment": cohorts}
    target = (HERE / args.write).resolve()
    require(target.parent == HERE, "Write only inside the independent audit directory")
    raw = (json.dumps(out, separators=(",", ":"), sort_keys=True) + "\n").encode() if target.suffix == ".gz" else (
        json.dumps(out, indent=2, sort_keys=True) + "\n").encode()
    target.write_bytes(gzip.compress(raw, mtime=0) if target.suffix == ".gz" else raw)
    print(json.dumps({"family_receipts": len(family_receipts), "receipt_sha256": sha256(target.read_bytes()).hexdigest(),
                      "issued_summary_matched": summary_ref,
                      "assessment": {arm: {phase: row[phase]["pointwise"] for phase in PHASES}
                                     for arm, row in cohorts["per_lower_enrollment_attempt"]["arms"].items()}},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
