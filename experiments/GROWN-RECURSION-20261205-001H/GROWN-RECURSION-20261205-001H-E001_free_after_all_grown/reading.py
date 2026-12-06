"""Chronological signed reuse of the sealed four-grown reading at birth 64."""

from collections import Counter, defaultdict
from contextlib import ExitStack
from copy import deepcopy
from fractions import Fraction
from functools import cache
from hashlib import sha256
from importlib import import_module
from itertools import combinations
import json
from pathlib import Path
from subprocess import check_output
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
D = "GROWN-RECURSION-20261205-001D"
D_FAMILY = f"{D}-E001_shortest"
D_SEAL = "9dcec69ca7c06da7056d8542fc7c4105355b9df0"
D_OUTPUT = Path("artifacts", D, D_FAMILY, "six")
START = 64
CAP = 47
SLOT = 1
W = (45, 47, 44, 46)
WORDS = ("0100", "1011")
LOCAL = {"omit_51": "omit_64", "fresh_true": "fresh_true_64", "fresh_null": "fresh_null_64"}
ROUTES = {"omit_64": "W", "omit_second": "T", "omit_mark": "S", "bare_K": "R", "omit_D": "Q", "omit_J": "Q"}
NEUTRAL = {"fresh_null_64": "omit_64", "fresh_null_second": "omit_second", "fresh_null_mark": "omit_mark", "fresh_null": "bare_K"}
MOVES = {"omit_64": 47, "omit_second": 46, "omit_mark": 45, "bare_K": 44}
SIGNED_KEYS = ("aligned_sign", "all_siblings", *(name + "_only_aligned" for name in ROUTES),
               *(name + "_fixed_mate" for name in MOVES))


def sealed(revision, relative):
    blob = check_output(["git", "show", f"{revision}:{relative.as_posix()}"], cwd=ROOT)
    return blob, {"commit": revision, "path": relative.as_posix(), "sha256": sha256(blob).hexdigest()}


@cache
def inherited():
    folder = ROOT / "experiments" / D / D_FAMILY
    for name in ("third.py", "six.py", "prefixes.py", "job.py"):
        local = folder / name
        if local.read_bytes() != sealed(D_SEAL, local.relative_to(ROOT))[0]:
            raise ValueError(f"Earlier implementation differs from the source seal: {local}")
    sys.path.insert(0, str(folder))
    try:
        modules = tuple(import_module(name) for name in ("six", "prefixes", "third"))
        for module in modules:
            if Path(module.__file__).parent != folder:
                raise ValueError(f"Wrong predecessor module: {module.__file__}")
        return modules
    finally:
        sys.path.pop(0)


six, prefix, third = inherited()
read, sat, engine, require = third.read, third.sat, third.engine, third.require
PAID = (*third.SEVENTEEN, *LOCAL.values())


def _configuration(result):
    require(tuple(result["axes"]) == W and tuple(result["words"]) == WORDS and result["holder"] == W[SLOT],
            "The inherited four-grown mark differs from the registered reading")
    old = result["configuration"]
    alignment = {w: {"W": w, **old["alignment"][result["signed"][w]["source_sign"]]} for w in WORDS}
    require(alignment[WORDS[0]] == {"W": "0100", "T": "0000", "S": "0001", "R": "1001", "Q": "1001"}
            and all(sat.flip(v) == alignment[WORDS[1]][k] for k, v in alignment[WORDS[0]].items()),
            "The two signed lines differ from the original receipt")
    return {**old, "W": W, "W_words": WORDS, "slot": SLOT, "alignment": alignment}


@cache
def _origin():
    stop_raw, stop_ref = sealed(D_SEAL, D_OUTPUT / "stop.json")
    stop = json.loads(stop_raw)
    mark = stop["full_witness"]
    require(stop["new_draws"] == stop["observed_marks_from_census"] == 0 and mark["root_rank"] == 109
            and mark["fresh_intro_rank"] == 16 and mark["mark"]["observed_draw"] is False,
            "The supplied source must be the first sealed six-birth witness")
    journal, journal_ref = sealed(D_SEAL, D_OUTPUT / mark["journal"])
    record = json.loads(journal.splitlines()[mark["fresh_intro_rank"] - 1])
    root = prefix.Prefix.source_58()
    parent, past = six.licensed_root(root, six.paths()[1][mark["root_rank"] - 1])
    offers = (record["introduction"]["offer"], record["witness"]["closing_offer"])
    for offer in offers:
        law = tuple(offer["knot"])
        observed = parent.observe(offer["birth"], law, parent.stage + (law,), offer=offer)
    require(six.normalize(observed) == mark["mark"] and all(arm.first_failure is None for arm in parent.arms.values()),
            "The sealed source or its seventeen histories changed")
    result = next(row for row in parent.losses if row["primary"])
    config = _configuration(result)
    base, stage = root.source["base"], parent.stage
    events = root.events + past + offers
    births = stage[len(base):]
    require(len(base) == 34 and len(births) == len(events) == parent.age == START
            and all(third.supplied(event) for event in events[58:]) and all(third.receiving._observed(event) for event in events[:58]),
            "Do not represent the six supplied writes as sampled offers")
    source = {**third.receiving.first._fixed_origin()["configuration"], "birth": START, "R": W, "R_words": WORDS,
              "N": births[-1], "N_payer": tuple(observed["payer"]), "N_third": offers[-1]["third"]}
    prep = third.transfer.prepare_local(base, births, source, offers[-1])
    require(prep["passes"] and prep["selection"]["anchors"] == (0, 10) and prep["selection"]["private_names"] == (48, 49),
            "The newest matched controls differ from the frozen calibration")
    cuts = {**parent.cuts, "omit_64": (len(stage) - 1,), "fresh_true_64": (), "fresh_null_64": (len(stage) - 1,)}
    layouts = ({name: arm.export() for name, arm in parent.arms.items()}
               | {LOCAL[name]: layout for name, layout in prep["layouts"].items()})
    require(set(cuts) == set(layouts) == set(PAID) and len(layouts) == 20, "Expected twenty separately named histories")
    return {"stage": stage, "base": base, "births": births, "events": events, "configuration": config, "cuts": cuts,
            "layouts": layouts, "source_preparation": prep, "mark": observed, "root_rank": mark["root_rank"],
            "fresh_payer_rank": mark["fresh_intro_rank"], "references": (stop_ref, journal_ref),
            "stage_sha256": read.stamp(stage)}


def fixed():
    """Open only the sealed start. This function does not instantiate a proposal RNG."""
    return Reader(deepcopy(_origin()))


def target(holder):
    return W[:SLOT] + (holder,) + W[SLOT + 1:]


def aligned(axes, word):
    return third.aligned({"slot": SLOT, "T": W, "T_words": WORDS}, axes, word)


def literal_routes(stage, cuts):
    return {role: engine.source.paired.erased(stage, cuts[role]) for role in ROUTES}


def retained_pins(sign):
    return sat.pins(W[:SLOT] + W[SLOT + 1:], sign[:SLOT] + sign[SLOT + 1:])


def source_status(stage, cuts, config):
    """Older cuts fix only their ancestral word and the three retained grown values."""
    output = {}
    with ExitStack() as stack:
        for role, roster in literal_routes(stage, cuts).items():
            board = sat.solver(stack, roster)
            mark = ROUTES[role]
            output[role] = {}
            for sign in WORDS:
                word = config["alignment"][sign][mark]
                pins = retained_pins(sign) + sat.pins(config[mark], word)
                state = sat.model(board) if board.solve(assumptions=pins) else None
                output[role][sign] = {"source_axes": config[mark], "expected_source_word": word,
                                      "live": state is not None, "witness": None if state is None else hex(state)}
    return output


def paid_lift(arm, value):
    fitted = arm.lift(value)
    require(third.transfer.deep.law_holds(fitted, arm.stage), "A literal state did not lift into its chronological paid role")
    return hex(fitted)


def newest_mates(origins, before, after, axes, word, sign):
    """On the same originals, reverse both h and outside 47 after closure."""
    if sign is None:
        return {"post_dual_reversal_count": 0, "pre_same_h_count": 0, "rows": {}}
    pin_47 = read.literals((47,), sat.flip(sign[SLOT]))
    opposite_h = third.census.moved(axes, word, axes[SLOT])
    post_pins = read.literals(axes, opposite_h) + pin_47
    pre_pins = read.literals(axes, word) + pin_47
    rows, post_count, pre_count = {}, 0, 0
    for original, restored in sorted(origins.items()):
        require(read.bits(restored, W) == sign, "The newest mate must start from an aligned return")
        fixed = third.receiving.previous.pinned_original(original)
        post = after.read_units(fixed + post_pins)
        pre = before.read_units(fixed + pre_pins)
        post_count += post is not None
        pre_count += pre is not None
        rows[hex(original)] = {"restored": hex(restored), "post_both_reversed": None if post is None else hex(post),
                               "pre_same_h_reversed_47": None if pre is None else hex(pre)}
    return {"post_dual_reversal_count": post_count, "pre_same_h_count": pre_count, "rows": rows}


def aligned_models(stage, width, axes, word, source_axes, source_word):
    assignments = dict(zip(axes, word, strict=True))
    for name, char in zip(source_axes, source_word, strict=True):
        if assignments.setdefault(name, char) != char:
            return {}
    return engine.original_models(stage, tuple(assignments), "".join(assignments.values()), width)


def read_loss(before, after, raw, axes, words, config):
    """Test both complete-original cohorts, all six literal routes and four fixed mates."""
    n = engine.source.width(after)
    signed = {}
    with ExitStack() as stack:
        earlier = read.Projection(stack, before, (1 << n) - 1)
        intact = read.Projection(stack, after, (1 << n) - 1)
        for word in words:
            sign = aligned(axes, word)
            siblings = third.all_grown.siblings(before, intact, axes, word, SLOT, n)
            gates = {"aligned_sign": sign is not None, "all_siblings": siblings["all_survive"]}
            states, restorations = {}, {}
            for role, mark in ROUTES.items():
                antecedent = config["alignment"][sign][mark] if sign is not None else None
                states[role], restorations[role] = third.signed_return(raw[role], n, axes, word, antecedent, config[mark])
                gates[role + "_only_aligned"] = restorations[role]["only_aligned"]
                if antecedent is not None and role in MOVES and restorations[role]["bypass"] is not None:
                    states[role] = aligned_models(raw[role], n, axes, word, config[mark], antecedent)
                if antecedent is None:
                    states[role] = {}
            mates = {role: third.fixed_mates(states[role], intact, axes, word, moving, SLOT)
                     for role, moving in MOVES.items() if role != "omit_64"}
            for role, detail in mates.items():
                gates[role + "_fixed_mate"] = detail["counts"].get("same_h_reversal", 0) > 0
            mates["omit_64"] = newest_mates(states["omit_64"], earlier, intact, axes, word, sign)
            gates["omit_64_fixed_mate"] = mates["omit_64"]["post_dual_reversal_count"] > 0
            gates["omit_64_prewrite_same_h"] = mates["omit_64"]["pre_same_h_count"] > 0
            signed[word] = {"source_sign": sign, "gates": gates, "intact_siblings": siblings,
                            "restorations": restorations, "fixed_mates": mates}
    gates = {k: all(signed[w]["gates"][k] for w in words) for k in (*SIGNED_KEYS, "omit_64_prewrite_same_h")}
    primary = all(gates[k] for k in SIGNED_KEYS if k != "bare_K_fixed_mate")
    return {"axes": axes, "holder": axes[SLOT], "slot": SLOT, "words": words, "gates": gates,
            "signed": signed, "raw_primary": primary, "raw_strongest": primary and gates["bare_K_fixed_mate"]}


def birth_projection(stage, cuts, arms, loss):
    """The exact real projection plus literal, translated witnesses imply equal signed tables."""
    output = {}
    for name, arm in arms.items():
        if arm.first_failure is not None:
            output[name] = {"reached": False, "first_failure": arm.first_failure}
            continue
        raw = engine.source.paired.erased(stage, cuts[name])
        proof = third.transfer.layout_proof(arm, stage, raw)
        route = NEUTRAL.get(name, name)
        lifts = {}
        if route in ROUTES:
            for word, signed in loss["signed"].items():
                row = signed["restorations"][route]
                lifts[word] = {u: paid_lift(arm, int(model["state"], 16)) for u, model in row["originals"].items()}
        output[name] = {"reached": True, "full_projection": proof, "restoring_paid_models": lifts}
    return output


def panel_order(row):
    return row["holder"], row["slot"], tuple(row["axes"]), tuple(sorted(row.get("words", row.get("lost"))))


def spelling(row):
    return tuple(row["knot"]), tuple(row["payer"]), row["third"]


def structural(stage, born, raw, config, held, failures):
    """A closing NAE knot must contain h and two names fixed to h in the lost word."""
    options = defaultdict(set)
    if not born:
        return options
    n = engine.source.width(stage)
    with ExitStack() as stack:
        intact = sat.solver(stack, stage)
        branches = {role: sat.solver(stack, laws) for role, laws in raw.items()}
        twin = sat.twin(stack, raw["omit_64"], stage, n)
        for h in sorted(born):
            axes = target(h)
            if sat.whole_mask(intact, axes) != read.FULL:
                failures["restricted_before"] += 1
                continue
            sign = WORDS[0]
            expected = config["alignment"][sign]
            for val in "01":
                word = sat.at(sign, SLOT, val)
                pins = sat.pins(axes, word)
                if any(not solver.solve(assumptions=pins + sat.pins(config[ROUTES[role]], expected[ROUTES[role]]))
                       for role, solver in branches.items()):
                    failures["missing_aligned_source_before"] += 1
                    continue
                other = sat.pins(axes, third.census.moved(axes, word, h), n) + (sat.lit(47, sat.flip(sign[SLOT]), n),)
                if not twin.solve(assumptions=pins + sat.pins(W, sign) + other):
                    failures["missing_newest_same_original_mate_before"] += 1
                    continue
                forced = sat.forced_names(intact, axes, word, SLOT, n)
                require(forced == sat.forced_names(intact, axes, sat.flip(word), SLOT, n), "Complementary prerequisites disagree")
                if len(forced) < 2:
                    failures["fewer_than_two_forced_partners"] += 1
                for pair in combinations(forced, 2):
                    law = tuple(sorted((*pair, h)))
                    require(law not in stage, "An allowed word cannot violate a written law")
                    if any(payer in held for payer in combinations(law, 2)):
                        options[law].add((h, word))
                    else:
                        failures["no_held_payer"] += 1
    return options


def _loss_strength(row):
    return sum(row["gates"][k] for k in SIGNED_KEYS if k != "bare_K_fixed_mate")


class Reader:
    """Keep literal cuts and exact paid histories on an unchanged physical stream."""

    def __init__(self, origin):
        self.origin = origin
        self.stage, self.age = origin["stage"], START
        self.settings, self.cuts = origin["configuration"], origin["cuts"]
        self.arms = engine._arms(origin["layouts"])
        self.book = engine.source.old_gates.GateBook()
        self.born, self.prefixes, self.steps, self.losses = {}, [], [], []
        self.decision, self.first_irrevocable = None, None
        self.source = source_status(self.stage, self.cuts, self.settings)
        require(all(row["live"] for signs in self.source.values() for row in signs.values()), "A required source sign is absent at enrollment")
        self.initial = {}
        for role, arm in self.arms.items():
            gate = self.book.check(arm.stage)
            require(gate["passes"], "A sealed source comparison did not pass the whole-stage gate")
            raw = engine.source.paired.erased(self.stage, self.cuts[role])
            self.initial[role] = {"gate": gate, "projection": third.transfer.layout_proof(arm, self.stage, raw)}
        self._menu = None

    def fresh_payers(self):
        """Static fork check. No word or real write is added."""
        held = set(prefix.pair_indices(self.stage))
        physical = held - prefix.closed_pairs(self.stage).keys()
        common = physical.copy()
        for arm in self.arms.values():
            existing, blocked = prefix.pair_indices(arm.stage), prefix.closed_pairs(arm.stage)
            common = {p for p in common if arm.names(p) in existing and arm.names(p) not in blocked}
        return {"held": len(held), "physical": len(physical), "common": tuple(sorted(common))}

    def menu(self):
        """Every qualified old-name spelling before the next raw offer, including zero."""
        require(self.decision is None and self.age < START + CAP, "The menu is closed at a terminal history")
        if self._menu is None:
            self._menu = self._build_menu()
        return self._menu

    def _build_menu(self):
        stage, config = self.stage, self.settings
        held = set(prefix.pair_indices(stage))
        n = engine.source.width(stage)
        raw = literal_routes(stage, self.cuts)
        counts, options = Counter(), Counter()
        candidates = structural(stage, self.born, raw, config, held, counts)
        qualified, raw_payments, nearest = [], [], None
        for law, panels in sorted(candidates.items()):
            candidate = stage + (law,)
            cuts = {name: roster + (law,) for name, roster in raw.items()}
            hits = []
            with ExitStack() as stack:
                board = sat.solver(stack, candidate)
                for h, word in sorted(panels):
                    axes, words = target(h), tuple(sorted((word, sat.flip(word))))
                    mask = read.FULL ^ (1 << int(words[0], 2)) ^ (1 << int(words[1], 2))
                    if sat.whole_mask(board, axes) != mask:
                        counts["not_exact_target_loss"] += 1
                        continue
                    canonical = third.transfer.score.native.verified(tuple(read.listed(mask)), SLOT)
                    require(canonical["is_knot"], "The exact complementary loss failed K1–K3")
                    row = read_loss(stage, candidate, cuts, axes, words, config)
                    row.update(knot=law, holder_birth=self.born[h], canonical=canonical)
                    options.update(exact_panels=1, raw_primary=row["raw_primary"], raw_strongest=row["raw_strongest"])
                    counts.update(key for key in SIGNED_KEYS if not row["gates"][key])
                    if row["raw_primary"]:
                        hits.append(row)
                    elif nearest is None or _loss_strength(row) > _loss_strength(nearest):
                        nearest = row
            if not hits:
                continue
            sat.verify_maps(stage, self.cuts, self.arms, n)
            for evidence in third.census.pay(law, held, self.arms, PAID, PAID, self.book):
                same_paid = evidence.pop("all_seventeen")
                del evidence["governing_thirteen"]
                spell = {"knot": law, **evidence, "all_twenty": same_paid, "panels": hits}
                (qualified if same_paid else raw_payments).append(spell)
        qualified.sort(key=spelling)
        exact_mass = Fraction(9 * len(qualified), 10 * len(held) * n)
        require(len({spelling(row) for row in qualified}) == len(qualified), "The menu duplicated a raw spelling")
        return {"before_birth": self.age + 1, "pre_stage_sha256": read.stamp(stage), "width": n, "held_pairs": len(held),
                "eligible_holders": sorted(self.born), "structural_candidate_knots": len(candidates),
                "signed_counts": dict(options), "rejections": dict(counts), "nearest_signed_miss": nearest,
                "qualified": qualified, "raw_signed_but_unpaid": raw_payments, "exact_raw_mass": prefix.ratio(exact_mass)}

    def observe(self, birth, knot, full_stage_after, *, offer):
        require(self.decision is None and birth == self.age + 1 and self._menu is not None,
                "Every accepted birth must follow its own exact pre-offer menu")
        require(third.receiving._observed(offer), "A supplied choice cannot count as an actual H offer")
        before, law, after = self.stage, tuple(knot), read.laws_of(full_stage_after)
        payer = engine.source.validate_accepted(before, law, after, offer, birth)
        old_n, n = engine.source.width(before), engine.source.width(after)
        require(n in (old_n, old_n + 1), "A fresh name was skipped")
        if n != old_n:
            self.born[old_n] = birth
        paid = engine.Reader._pay(self, birth, law, payer)
        require(paid["physical"]["passes"] and paid["physical"]["gate"]["ordered_stage_sha256"] == offer["stage_sha256"],
                "The actual accepted write did not reproduce its whole-stage check")
        sat.verify_maps(after, self.cuts, {role: arm for role, arm in self.arms.items() if paid[role]["passes"]}, n)
        self.steps.append({"birth": birth, "knot": law, "payer": payer, "arms": paid})
        all_paid = all(row["passes"] for row in paid.values())
        physical_key = (law, payer, offer["third"])
        expected = next((row for row in self._menu["qualified"] if spelling(row) == physical_key), None)
        self.stage, self.age, self._menu = after, birth, None
        holders = sorted(h for h in law if h in self.born and self.born[h] < birth)
        reports, winners = self._actual_panels(birth, law, payer, before, after, holders, all_paid)
        current = source_status(after, self.cuts, self.settings)
        signed_stops = [{"role": role, "sign": sign, **row} for role, signs in current.items()
                        for sign, row in signs.items() if not row["live"]]
        require(not signed_stops or all(self.source[row["role"]][row["sign"]]["live"] for row in signed_stops),
                "The reader advanced after a necessary signed route had closed")
        self.source = current
        self.prefixes.append({"birth": birth, "knot": law, "payer": payer, "eligible_holders": holders,
                              "all_twenty": all_paid, "panels": reports, "source_status": current})
        require(bool(expected) == bool(winners), "The compiled pre-offer menu disagrees with the actual read")
        if expected:
            best = min(winners, key=panel_order)
            require(panel_order(best) == panel_order(min(expected["panels"], key=panel_order)), "The two readers chose different lexical winners")
            self.decision = {**{key: best[key] for key in (*third.receiving.MARK_FIELDS, "strongest")},
                             "status": "primary", "raw_draw": offer["raw_draw"], "observed_draw": True}
        if signed_stops or not all_paid:
            self.first_irrevocable = {"birth": birth, "knot": law, "payer": payer, "raw_draw": offer["raw_draw"],
                                      "stage_sha256": read.stamp(after), "unavailable_source_signs": signed_stops,
                                      "paid_failures": {name: detail for name, detail in paid.items() if not detail["passes"]}}
            require(self.decision is None, "A primary and an irreversible failed predicate cannot occur together")
            self.decision = {"status": "irreversible", **self.first_irrevocable}
        return self.decision

    def _actual_panels(self, birth, law, payer, before, after, holders, all_paid):
        reports, winners = [], []
        if not holders:
            return reports, winners
        raw = literal_routes(after, self.cuts)
        with ExitStack() as stack:
            pre, post = sat.solver(stack, before), sat.solver(stack, after)
            for h in holders:
                axes = target(h)
                left, right = sat.whole_mask(pre, axes), sat.whole_mask(post, axes)
                lost = tuple(read.listed(left & ~right))
                exact = left == read.FULL and right.bit_count() == 14
                reports.append({"holder": h, "holder_birth": self.born[h], "slot": SLOT, "axes": axes,
                                "before_mask": left, "after_mask": right, "lost": lost, "exact_16_to_14": exact})
                if exact:
                    canonical = third.transfer.score.native.verified(tuple(read.listed(right)), SLOT)
                    require(canonical["is_knot"] and sat.flip(lost[0]) == lost[1], "An actual exact loss failed K1–K3")
                for word in lost:
                    mate = sat.flip(word)
                    if word >= mate:
                        continue
                    require(mate in lost, "Only one complementary word was lost")
                    row = read_loss(before, after, raw, axes, (word, mate), self.settings)
                    row.update(birth=birth, knot=law, payer=payer, holder_birth=self.born[h], exact_16_to_14=exact,
                               canonical=canonical if exact else None, all_twenty=all_paid,
                               primary=all_paid and exact and row["raw_primary"], strongest=all_paid and exact and row["raw_strongest"])
                    row["paid_projections"] = birth_projection(after, self.cuts, self.arms, row)
                    self.losses.append(row)
                    if row["primary"]:
                        winners.append(row)
        return reports, winners

    def receipts(self):
        nearest = max(self.losses, key=lambda row: (row["exact_16_to_14"], _loss_strength(row), row["all_twenty"], -row["birth"], -row["holder"]),
                      default=None)
        return {"start": START, "end": self.age, "decision": self.decision, "first_irrevocable": self.first_irrevocable,
                "configuration": self.settings, "primary_paid_roles": PAID, "initial_paid": self.initial,
                "initial_paid_stage_sha256": {name: detail["gate"]["ordered_stage_sha256"] for name, detail in self.initial.items()},
                "retained_steps": self.steps, "prefixes": self.prefixes, "losses": self.losses, "nearest_actual_loss": nearest,
                "fork_stage_sha256": self.origin["stage_sha256"], "whole_stage_certificates": self.book.proofs}
