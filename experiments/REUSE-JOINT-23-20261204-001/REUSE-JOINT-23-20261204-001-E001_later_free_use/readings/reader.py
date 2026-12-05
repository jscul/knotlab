"""Read a new determination downstream of the saved signed joint reading."""
from collections import Counter
from hashlib import sha256
import importlib.util
from itertools import combinations, product
import json
from pathlib import Path

from pysat.solvers import Cadical195, Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUTPUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / HERE.name
OLDER = "REPEAT-FREE-USE-20261204-001"
OLDER_FAMILY = ROOT / "artifacts" / OLDER / f"{OLDER}-E001_independent_history"
CANDIDATE_SHA = "f64ce5cf9f797b5dd715574153d6311f015de08d00aa58a26061879f948b42f6"
REFERENCE_BIRTH = 21
SOURCE_BIRTH = 23
OLD_HOLDER = 30
OLD_PAIR = (5, 24)
LOWER_KNOT = (3, 14, 22)
PIN_NAMES = (3, 6, 22)
PIN_WORDS = ("010", "101")
SIGNS = (1, 0)
CUTS = ("birth23", "lower13")
MAX_BIRTH = 623
BITS = {n: tuple(product((0, 1), repeat=n)) for n in (1, 2)}
WORDS = {n: tuple("".join(map(str, values)) for values in BITS[n]) for n in BITS}


def prior_module(name, ticket, family, relative):
    path = ROOT / "experiments" / ticket / f"{ticket}-E001_{family}" / relative
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SAT = prior_module("joint23_sat", "LOWER-AND-REPEAT-20261204-001", "two_tests", "replication/prospective.py")
TABLE = prior_module(
    "joint23_tables", "USE-CONDITIONAL-30-20261204-001", "birth_348", "reading/tuple_projector.py"
)
N = SAT.N_ORIGINAL
GUARDS = (N + MAX_BIRTH + 1, N + MAX_BIRTH + 2)
FLIP = str.maketrans("01", "10")
law_digest = TABLE.law_digest


def require(condition, message):
    if not condition:
        raise ValueError(message)


def store(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()
    if path.is_file():
        require(path.read_bytes() == data, f"Previous artifact differs: {path}")
    else:
        with path.open("xb") as handle:
            handle.write(data)
    return {"path": str(path.relative_to(ROOT)), "sha256": sha256(data).hexdigest()}


def literals(names, values):
    return [SAT.literal(name, int(bit)) for name, bit in zip(names, values, strict=True)]


FIXED = tuple(literals(PIN_NAMES, word) for word in PIN_WORDS)


def old_joint_clause(sign):
    return literals(OLD_PAIR, (1 - sign, 1 - sign))


def projection(solver, fixed, axes):
    return [
        word for word in WORDS[len(axes)]
        if solver.solve(assumptions=[*fixed, *literals(axes, word)])
    ]


def open_marginals(words, arity):
    return all({word[i] for word in words} == {"0", "1"} for i in range(arity))


def alternate(words):
    return sorted(word.translate(FLIP) for word in words)


def source_fixture():
    path = OLDER_FAMILY / "readings" / "candidates" / f"{CANDIDATE_SHA}.json"
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == CANDIDATE_SHA, "Saved source candidate digest differs")
    fixture = json.loads(raw)
    require(fixture["source_birth"] == REFERENCE_BIRTH and fixture["use"] == SOURCE_BIRTH
            and tuple(fixture["support"]) == PIN_NAMES and tuple(fixture["ports"]) == OLD_PAIR
            and tuple(fixture["licensed_signs"]) == SIGNS and fixture["holder"] == OLD_HOLDER
            and tuple(fixture["sponsor_pair"]) == OLD_PAIR
            and fixture["qualifying_raw_cut_indices"] == [13], "Saved source and signed reading differ")
    return fixture


class Reader:
    """Observe one accepted prefix synchronously using only its earlier accepted laws.

    observe() calls on_positive(record) in tier and row order. A truthy result
    stops at that event and is exposed as stop_result. Zero and partial outcomes
    stay in rows; prefixes contains exact denominators and joint reachability.
    """

    def __init__(self, base, births):
        fixture = source_fixture()
        self.base, base_width = TABLE.roster(base)
        self.births = list(map(TABLE.knot, births))
        require(base_width == N and self.base == tuple(map(tuple, fixture["base"]))
                and tuple(self.births) == tuple(map(tuple, fixture["births"])), "Reader requires the sealed prefix-23 history")
        require(self.births[-1] == (*OLD_PAIR, OLD_HOLDER) and self.base[13] == LOWER_KNOT,
                "The two frozen single omissions are not uniquely identified")
        full, self.width = TABLE.roster(self.base + tuple(self.births))
        self.lower_index = self.base.index(LOWER_KNOT)
        self.reference = self.base + tuple(self.births[:REFERENCE_BIRTH])
        self.reference_width = max(map(max, self.reference)) + 1
        self.reference_states = [None, None]
        for witness in fixture["actual_witnesses"]:
            require(witness["deleted_start_indices"] == [self.lower_index], "Unexpected old reference witness")
            self.reference_states[witness["bin_index"]] = witness["reference_state_hex"]
        self.before = Cadical195(bootstrap_with=SAT.clauses(full))
        self.after = Cadical195(bootstrap_with=SAT.clauses(full))
        self.cut = {
            omitted: Cadical195(bootstrap_with=[
                *SAT.clauses(self.cut_stage(omitted)),
                *([guard, *old_joint_clause(sign)] for guard, sign in zip(GUARDS, SIGNS, strict=True)),
            ])
            for omitted in CUTS
        }
        self.held = {pair for knot in full for pair in combinations(knot, 2)}
        self.laws = set(full)
        self.origin = {name: 0 for name in range(N)}
        for age, knot in enumerate(self.births, 1):
            for name in knot:
                self.origin.setdefault(name, age)
        self.later_offers = []
        self.prefixes, self.rows = [], []
        self.counts = Counter()
        self.first_old_joint_obstruction = None
        self.nearest = {}
        self.stop_result = None
        self.validate_source()

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        for solver in (self.before, self.after, *self.cut.values()):
            solver.delete()

    def cut_stage(self, omitted):
        if omitted == "birth23":
            return self.base + tuple(self.births[:SOURCE_BIRTH - 1] + self.births[SOURCE_BIRTH:])
        require(omitted == "lower13", "Unexpected omission")
        return self.base[:self.lower_index] + self.base[self.lower_index + 1:] + tuple(self.births)

    def validate_source(self):
        for index, sign in enumerate(SIGNS):
            state = int(self.reference_states[index], 16)
            require(state < 1 << self.reference_width and TABLE.word_at(state, PIN_NAMES) == PIN_WORDS[index]
                    and state >> OLD_HOLDER & 1 == sign and all(SAT.allows(state, knot) for knot in self.reference),
                    "Invalid intact earlier reference state")
            intact = projection(self.after, FIXED[index], OLD_PAIR)
            require(intact == [word for word in WORDS[2] if word != str(sign) * 2], "Old joint restriction differs")
            for solver in self.cut.values():
                require(projection(solver, FIXED[index], OLD_PAIR) == list(WORDS[2]), "An original cut does not reopen the old pair")
            require(projection(self.cut["birth23"], FIXED[index], (OLD_HOLDER,)) == [str(sign)],
                    "The earlier physical holder no longer matches the intact reference")

    def endpoint_reachability(self, age):
        live, joint = [], {}
        for fixed, sign in zip(FIXED, SIGNS, strict=True):
            live.append(self.after.solve(assumptions=fixed))
            require(not self.after.solve(assumptions=[*fixed, *literals(OLD_PAIR, (sign, sign))]),
                    "An intact continuation reopened the old pair")
        require(live[0] == live[1], "Intact bin feasibility does not complement")
        for omitted, solver in self.cut.items():
            seen = [
                solver.solve(assumptions=[*fixed, *literals(OLD_PAIR, (sign, sign))])
                for fixed, sign in zip(FIXED, SIGNS, strict=True)
            ]
            require(seen[0] == seen[1], "Cut bin reachability does not complement")
            joint[omitted] = seen
        if self.first_old_joint_obstruction is None and any(not all(signs) for signs in joint.values()):
            self.first_old_joint_obstruction = {"birth": age, "intact_bins_live": live, "old_pair_reachable": joint}
        return live, joint

    def axes(self, knot, old_width):
        holders = tuple(name for name in range(N, old_width) if name != OLD_HOLDER)
        target_names = set(holders)
        incident = tuple(name for name in knot if name < old_width)
        binary = [
            (holder, partner)
            for holder in holders
            for partner in (range(old_width) if holder in incident else incident)
            if partner != holder and (partner not in target_names or holder < partner)
        ]
        binary_total = len(holders) * (old_width - len(holders)) + len(holders) * (len(holders) - 1) // 2
        return holders, binary, binary_total

    def store_state(self, solver, laws, bin_index, axes, word, width=None):
        width = self.width if width is None else width
        state = SAT.packed(solver, width)
        require(TABLE.word_at(state, PIN_NAMES) == PIN_WORDS[bin_index]
                and TABLE.word_at(state, axes) == word and all(SAT.allows(state, law) for law in laws),
                "Complete state does not realize its claimed reading")
        return state

    def baseline_states(self, row, axes):
        """Keep an intact witness for each pre-use and post-use word."""
        full = self.base + tuple(self.births)
        before, after = [], []
        for bin_index, fixed in enumerate(FIXED):
            before.append({})
            after.append({})
            for field, solver, laws, got in (
                ("before", self.before, full[:-1], before), ("after", self.after, full, after),
            ):
                for word in row[field][bin_index]:
                    require(solver.solve(assumptions=[*fixed, *literals(axes, word)]),
                            "A baseline word lost its witness")
                    state = self.store_state(solver, laws, bin_index, axes, word)
                    if field == "before" and word == row["lost_by_bin"][bin_index]:
                        require(not SAT.allows(state, full[-1]), "A pre-use loss witness satisfies the later law")
                    got[-1][word] = hex(state)
        return {"before": before, "after": after}

    def test_cuts(self, row, axes):
        """Ask the two singleton formulas and reimpose only the original joint restriction."""
        cuts, witnesses = {}, []
        for omitted, solver in self.cut.items():
            laws = self.cut_stage(omitted)
            reads = []
            for b, (fixed, sign, word) in enumerate(zip(FIXED, SIGNS, row["lost_by_bin"], strict=True)):
                assumptions = [*fixed, *literals(axes, word)]
                allowed = solver.solve(assumptions=assumptions)
                physical = None
                if allowed:
                    physical = self.store_state(solver, laws, b, axes, word)
                    removed = self.births[SOURCE_BIRTH - 1] if omitted == "birth23" else LOWER_KNOT
                    require(not SAT.allows(physical, removed), "A restored state satisfies the omitted law")
                alternative = solver.solve(assumptions=[*assumptions, -GUARDS[b]]) if allowed else False
                alt_state = None
                if alternative:
                    alt_state = self.store_state(solver, laws, b, axes, word)
                    require(TABLE.word_at(alt_state, OLD_PAIR) != str(sign) * 2, "Reimposition kept the forbidden old word")
                old_joint_state = None
                if physical is not None:
                    physical_joint = TABLE.word_at(physical, OLD_PAIR)
                    if physical_joint == str(sign) * 2:
                        old_joint_state = physical
                    elif solver.solve(assumptions=[*assumptions, *literals(OLD_PAIR, (sign, sign))]):
                        old_joint_state = self.store_state(solver, laws, b, axes, word)
                    if old_joint_state is not None:
                        expected = sign if omitted == "birth23" else 1 - sign
                        require(old_joint_state >> OLD_HOLDER & 1 == expected, "Old physical holder has the wrong sign")
                    require(alternative or old_joint_state is not None, "A restoration lacks an allowed old-pair sector")
                    witnesses.append({
                        "omitted": omitted, "bin_index": b, "actual_state_hex": hex(physical),
                        "reference_state_hex": self.reference_states[b], "old_joint_word": physical_joint,
                        "old_holder_value": physical >> OLD_HOLDER & 1, "projected_word": word,
                        "omitted_knot": removed,
                    })
                reads.append({
                    "restores": allowed, "still_possible_when_old_joint_reimposed": alternative if allowed else None,
                    "old_joint_restores": old_joint_state is not None,
                    "restored_state_hex": hex(physical) if physical is not None else None,
                    "old_joint_state_hex": hex(old_joint_state) if old_joint_state is not None else None,
                    "alternative_state_hex": hex(alt_state) if alt_state is not None else None,
                    "reference_state_hex": self.reference_states[b] if allowed else None,
                })
            keys = ("restores", "old_joint_restores", "still_possible_when_old_joint_reimposed")
            require(all(reads[0][key] == reads[1][key] for key in keys), "Complementary cut answers differ")
            cuts[omitted] = reads
        return cuts, witnesses

    def positive_record(self, row, axes, witnesses):
        """Rebuild the exact tables with a second backend and a literal intact reference."""
        reference_names = tuple(
            name + 1 if name in PIN_NAMES else self.width + name + 1
            for name in range(self.reference_width)
        )
        actual_names = tuple(range(1, self.width + 1))
        separate_reference = list(TABLE.clauses(self.reference, reference_names))
        full = self.base + tuple(self.births)
        for phase, stage in (("before", full[:-1]), ("after", full)):
            with Minisat22(bootstrap_with=[*SAT.clauses(stage), *separate_reference]) as checker:
                require([projection(checker, fixed, axes) for fixed in FIXED] == row[phase],
                        "Independent baseline projection disagrees")
        cut_tables = {}
        for omitted in CUTS:
            formula = [*TABLE.clauses(self.cut_stage(omitted), actual_names), *separate_reference]
            with Minisat22(bootstrap_with=formula) as checker:
                cut_tables[omitted] = [projection(checker, fixed, axes) for fixed in FIXED]
                require(cut_tables[omitted] == [projection(self.cut[omitted], fixed, axes) for fixed in FIXED],
                        "Independent omitted projection disagrees")
            for witness in witnesses:
                if witness["omitted"] != omitted:
                    continue
                b = witness["bin_index"]
                state = int(witness["actual_state_hex"], 16)
                reference = int(witness["reference_state_hex"], 16)
                assumptions = [*FIXED[b], *literals(axes, row["lost_by_bin"][b])]
                all_values = [
                    *literals(range(self.width), ((state >> name) & 1 for name in range(self.width))),
                    *(lit if reference >> name & 1 else -lit for name, lit in enumerate(reference_names)),
                ]
                with Minisat22(bootstrap_with=formula) as checker:
                    require(checker.solve(assumptions=[*assumptions, *all_values]),
                            "Independent solver cannot reproduce a complete restored state")
                    checker.add_clause(old_joint_clause(SIGNS[b]))
                    require(not checker.solve(assumptions=assumptions),
                            "Independent solver found a restoration outside the old forbidden word")
        return {
            **row, "base": self.base, "births": list(self.births), "pre_use": row["use"] - 1,
            "source_birth": SOURCE_BIRTH, "reference_birth": REFERENCE_BIRTH, "old_holder": OLD_HOLDER,
            "old_pair": OLD_PAIR, "support": PIN_NAMES, "pin_words": PIN_WORDS, "licensed_signs": SIGNS,
            "lower_start_index": self.lower_index, "lower_knot": LOWER_KNOT,
            "source_candidate_sha256": CANDIDATE_SHA,
            "later_offers": list(self.later_offers), "actual_witnesses": witnesses,
            "baseline_states": self.baseline_states(row, axes), "cut_signed_words": cut_tables,
            "stage_sha256": law_digest(full), "reference_stage_sha256": law_digest(self.reference),
        }

    def changes(self, axes):
        """Compute both signed tables for an actually lost old-name choice."""
        after = projection(self.after, FIXED[0], axes)
        arity = len(axes)
        if arity == 1 and len(after) != 1:
            return None
        if arity == 2 and (len(after) not in (2, 3) or not open_marginals(after, arity)):
            return None
        before = projection(self.before, FIXED[0], axes)
        if before == after or not open_marginals(before, arity):
            return None
        require(set(after) < set(before), "An intact birth manufactured an old-name choice")
        before_other = projection(self.before, FIXED[1], axes)
        after_other = projection(self.after, FIXED[1], axes)
        require(before_other == alternate(before) and after_other == alternate(after), "Intact opposite-bin tables disagree")
        return [before, before_other], [after, after_other]

    def remember(self, row):
        restored = sum(reads[0]["restores"] for reads in row["cuts"].values())
        causal = sum(reads[0]["restores"] and not reads[0]["still_possible_when_old_joint_reimposed"]
                     for reads in row["cuts"].values())
        if causal == 2:
            outcome = "strict_two_cut_release"
        elif restored == 2:
            outcome = "two_cut_release_outside_old_joint"
        elif restored == 1:
            outcome = "one_cut_release"
        else:
            outcome = "no_cut_release"
        row["outcome"] = outcome
        row["restoring_cuts"] = restored
        row["old_joint_only_cuts"] = causal
        self.counts[f"{row['tier']}_{outcome}"] += 1
        nearest = self.nearest.get(outcome)
        if nearest is None or causal > nearest["old_joint_only_cuts"]:
            self.nearest[outcome] = row
        return outcome

    def examine(self, age, knot, offer, axes, on_positive, phase_counts, hits):
        tier = "unary" if len(axes) == 1 else "binary"
        phase_counts[f"{tier}_axes_examined"] += 1
        change = self.changes(axes)
        if change is None:
            return False
        before, after = change
        phase_counts[f"{tier}_axes_with_loss"] += 1
        for word in sorted(set(before[0]) - set(after[0])):
            target, *other = axes
            partner = other[0] if other else None
            row = {
                "use": age, "knot": knot, "use_offer": offer, "tier": tier, "target": target,
                "target_birth": self.origin[target], "target_incident": target in knot, "partner": partner,
                "partner_birth": self.origin[partner] if partner is not None else None,
                "partner_origin": ("original" if partner < N else "grown") if partner is not None else None,
                "partner_incident": partner in knot if partner is not None else None,
                "before": before, "after": after, "lost_by_bin": [word, word.translate(FLIP)],
            }
            phase_counts[f"{tier}_signed_losses"] += 1
            row["cuts"], witnesses = self.test_cuts(row, axes)
            outcome = self.remember(row)
            phase_counts[outcome] += 1
            self.rows.append(row)
            if outcome != "strict_two_cut_release":
                continue
            require(len(witnesses) == 4, "Missing an actual restoration assignment")
            record = self.positive_record(row, axes, witnesses)
            record["raw_positive_rank"] = self.counts["strict_two_cut_release"] + phase_counts["strict_two_cut_release"]
            hits.append(record)
            self.stop_result = on_positive(record) if on_positive else None
            if self.stop_result:
                return True
        return False

    def observe(self, knot, offer=None, *, on_positive=None):
        require(not self.stop_result and len(self.births) < MAX_BIRTH, "Reader has already stopped")
        knot = TABLE.knot(knot)
        age = len(self.births) + 1
        old_width = self.width
        all_old = max(knot) < old_width
        require(knot not in self.laws and max(knot) <= old_width
                and any(pair in self.held for pair in combinations(knot, 2)), "Invalid accepted law")
        if offer is not None:
            pair = tuple(offer["held_pair"])
            require(offer["birth"] == age and tuple(offer["knot"]) == knot and pair in self.held
                    and tuple(sorted((*pair, offer["third"]))) == knot and offer["verdict"] == "accepted",
                    "Offer does not pay for its accepted law")
        self.later_offers.append(offer)
        self.births.append(knot)
        self.laws.add(knot)
        self.held.update(combinations(knot, 2))
        if not all_old:
            self.origin[old_width] = age
            self.width += 1
        for solver in (self.after, *self.cut.values()):
            for clause in SAT.clauses((knot,)):
                solver.add_clause(clause)
        live, joint = self.endpoint_reachability(age)
        holders, pairs, all_binary = self.axes(knot, old_width)
        phase_counts = Counter({
            "unary_axes_available": len(holders), "binary_incident_axes_available": len(pairs),
            "binary_nonincident_axes_out_of_scope": all_binary - len(pairs),
        })
        hits = []
        if not all_old:
            screen = "fresh_name_preserves_projections_on_old_names"
        elif not all(live):
            screen = "intact_bins_empty"
        else:
            screen = "all_old_read"
            unary = ((holder,) for holder in holders)
            for axes in (*unary, *pairs):
                if self.examine(age, knot, offer, axes, on_positive, phase_counts, hits):
                    screen = "matched_stop"
                    break
        self.counts.update(phase_counts)
        self.prefixes.append({
            "birth": age, "knot": knot, "offer": offer, "old_width": old_width, "screen": screen,
            "intact_bins_live": live, "old_pair_reachable_by_cut": joint, "counts": dict(phase_counts),
        })
        for clause in SAT.clauses((knot,)):
            self.before.add_clause(clause)
        return hits

    def summary(self):
        denominator_keys = (
            "unary_axes_available", "binary_incident_axes_available", "binary_nonincident_axes_out_of_scope",
            "unary_axes_examined", "binary_axes_examined", "unary_axes_with_loss", "binary_axes_with_loss",
            "unary_signed_losses", "binary_signed_losses", "no_cut_release", "one_cut_release",
            "two_cut_release_outside_old_joint", "strict_two_cut_release",
        )
        return {
            "source_birth": SOURCE_BIRTH, "births_read": len(self.prefixes), "terminal_birth": len(self.births),
            "source_candidate_sha256": CANDIDATE_SHA,
            "phase_counts": {key: self.counts[key] for key in sorted(set(denominator_keys) | self.counts.keys())},
            "prefix_screens": dict(Counter(row["screen"] for row in self.prefixes)),
            "first_old_joint_obstruction": self.first_old_joint_obstruction,
            "nearest": self.nearest, "stop_result": self.stop_result if self.stop_result else None,
            "stage_sha256": law_digest(self.base + tuple(self.births)),
        }
