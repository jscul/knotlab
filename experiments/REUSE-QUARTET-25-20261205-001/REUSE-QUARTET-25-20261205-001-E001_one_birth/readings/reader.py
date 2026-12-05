"""Exact independent birth-25 readings of a newly formed four-name knot."""
from collections import Counter
from contextlib import ExitStack
from functools import cache
from hashlib import sha256
import importlib.util
from itertools import combinations, product
import json
import os
from pathlib import Path
import subprocess
import sys

from pysat.solvers import Cadical195, Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUTPUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / HERE.name
OLDER = "UNPINNED-PAID-24-20261205-001"
PRIOR_PATH = ROOT / "experiments" / OLDER / f"{OLDER}-E001_quartet" / "compare.py"
spec = importlib.util.spec_from_file_location("reuse25_archived_material", PRIOR_PATH)
PRIOR = importlib.util.module_from_spec(spec)
spec.loader.exec_module(PRIOR)

Q = PRIOR.ORDER
SHARED = PRIOR.SHARED
OLD_MISSING = ("0001", "1110")
HOLDERS = (27, 29, 30)
WIDTH = 31
REAL = tuple(range(WIDTH))
WORDS = tuple("".join(values) for values in product("01", repeat=4))
TRIPLES = tuple("".join(values) for values in product("01", repeat=3))
FULL = (1 << len(WORDS)) - 1
FLIP = str.maketrans("01", "10")
LOWER = 13
UPPER = 24
USE = 25
CUTS = ("birth24", "lower13")
AXES = tuple(
    (holder, slot, (*Q[:slot], holder, *Q[slot + 1:]))
    for holder in HOLDERS for slot in range(len(Q))
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def compact(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode()


def digest(data):
    return sha256(compact(data)).hexdigest()


def store(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = compact(value) + b"\n"
    if path.is_file():
        require(path.read_bytes() == data, f"Existing artifact differs at {path}")
    else:
        with path.open("xb") as out:
            out.write(data)
    return {"path": str(path.relative_to(ROOT)), "sha256": sha256(data).hexdigest()}


def clauses(laws, rename=None):
    if rename is None:
        rename = {name: name for name in REAL}
    for law in laws:
        row = [rename[name] + 1 for name in law]
        yield row
        yield [-literal for literal in row]


def exclude(axes, word):
    return [-literal for literal in PRIOR.indicators(axes, word)]


REIMPOSE = tuple(exclude(Q, word) for word in OLD_MISSING)


def state(solver):
    model = solver.get_model()
    present = {abs(lit) for lit in model}
    require(set(range(1, WIDTH + 1)) <= present, "A raw state must assign all 31 old names")
    return sum(1 << (lit - 1) for lit in model if 0 < lit <= WIDTH)


def laws_masks(laws):
    return tuple(sum(1 << name for name in law) for law in laws)


def checked(value, masks):
    return all((value & mask) not in (0, mask) for mask in masks)


def projection(solver, axes, masks):
    result = {}
    for word in WORDS:
        if solver.solve(assumptions=PRIOR.indicators(axes, word)):
            value = state(solver)
            require(PRIOR.bits(value, axes) == word and checked(value, masks), "Invalid full projected state")
            result[word] = value
    require(sorted(k.translate(FLIP) for k in result) == list(result), "Four-name projection lost complementation")
    return result


def occupancy_mask(table):
    return sum(1 << int(word, 2) for word in table)


def row_checks(allowed):
    missing_by_axis = []
    for slot in range(4):
        rest = {word[:slot] + word[slot + 1:] for word in allowed}
        missing_by_axis.append([word for word in TRIPLES if word not in rest])
    return {
        "K1": len(allowed) < len(WORDS), "K2": all(not row for row in missing_by_axis), "K3": bool(allowed),
        "forgotten_axis_missing_words": missing_by_axis,
    }


@cache
def canonical(after, slot):
    roles = tuple(f"v{i}" for i in range(4))
    cnf = "; ".join(
        " ".join(name if bit == "0" else "-" + name for name, bit in zip(roles, word, strict=True))
        for word in WORDS if word not in after
    )
    report = subprocess.run(
        [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf, "--loops",
         *(v for i, v in enumerate(roles) if i != slot), "--contact", roles[slot], "--erasure", "forgetting", "--json"],
        cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "tools")}, text=True, capture_output=True, check=True,
    )
    certificate = json.loads(report.stdout)
    result_order = certificate["variables"]
    canonical_words = tuple(sorted(
        "".join(word[result_order.index(name)] for name in roles) for word in certificate["allowed"]
    ))
    require(certificate["is_knot"] and canonical_words == after, "The canonical checker disagrees on the post-use reading")
    return {"cnf": cnf, "role_order": roles, "allowed_in_role_order": after, "report": certificate}


@cache
def fixed_material():
    reference, _, stages = PRIOR.material()
    stage = tuple(stages["after_24"]["actual"])
    before = tuple(stages["before_24"]["actual"])
    base, births = stage[:32], stage[32:]
    require(len(births) == UPPER and births[-1] == PRIOR.WINNER and births[-2] == PRIOR.OLD
            and before == stage[:-1] and base[LOWER] == (3, 14, 22)
            and base + births[:21] == reference and set().union(*stage) == set(REAL), "Wrong archived birth-24 prefix")
    cuts = {"birth24": stage[:-1], "lower13": base[:LOWER] + base[LOWER+1:] + births}
    require(cuts["lower13"] == tuple(stages["after_24"]["omit_lower"]), "Wrong raw lower-only omission")
    return base, births, reference, stage, cuts


class Reader:
    """Immutable archived baseline and a fresh exact SAT query for each legal arm."""

    def __init__(self):
        self.base, self.births, self.reference, self.stage, self.cuts = fixed_material()
        self.held = {pair for law in self.stage for pair in combinations(law, 2)}
        self.pre = {}
        self.reference_states = {}
        with Cadical195(bootstrap_with=clauses(self.stage)) as solver:
            masks = laws_masks(self.stage)
            require(list(projection(solver, Q, masks)) == [word for word in WORDS if word not in OLD_MISSING],
                    "The archived old quartet is different")
            for _, _, axes in AXES:
                self.pre[axes] = projection(solver, axes, masks)
        for cut_stage in self.cuts.values():
            with Cadical195(bootstrap_with=clauses(cut_stage)) as solver:
                require(len(projection(solver, Q, laws_masks(cut_stage))) == len(WORDS),
                        "An archived omission did not restore both old Q words")
        with Cadical195(bootstrap_with=clauses(self.reference)) as solver:
            for bits in product("01", repeat=len(SHARED)):
                word = "".join(bits)
                require(solver.solve(assumptions=PRIOR.indicators(SHARED, word)),
                        "The separate reference deleted an observed shared word")
                model = state(solver)
                require(checked(model, laws_masks(self.reference)) and PRIOR.bits(model, SHARED) == word,
                        "Invalid intact reference state")
                self.reference_states[word] = model

    def baseline(self):
        return {
            "sealed_parent_sha256": digest(self.stage), "old_quartet": Q, "old_excluded": OLD_MISSING,
            "readings": [
                {"holder": h, "replaced_slot": slot, "axes": axes, "before_words": list(self.pre[axes]),
                 "before_mask": occupancy_mask(self.pre[axes]), "before_free": len(self.pre[axes]) == len(WORDS)}
                for h, slot, axes in AXES
            ],
        }

    def witness(self, value, axes):
        if value is None:
            return None
        joined = PRIOR.bits(value, SHARED)
        return {"actual_state_hex": hex(value), "reference_state_hex": hex(self.reference_states[joined]),
                "reference_shared_word": joined, "reading_word": PRIOR.bits(value, axes),
                "old_quartet_word": PRIOR.bits(value, Q)}

    def candidate_offer(self, nominee, gate):
        require(gate.get("passes") is True, "Only a gate-legal nominee can be read")
        law = tuple(nominee["knot"])
        rank = nominee["rank"]
        require(type(rank) is int and rank > 0 and len(law) == len(set(law)) == 3
                and law == tuple(sorted(law)) and set(law) <= set(REAL) and law not in self.stage,
                "Invalid paying old-name offer")
        if "knot" in gate:
            require(tuple(gate["knot"]) == law, "The supplied gate is for another possible birth")
        if "base_sha256" in gate:
            require(gate["base_sha256"] == digest(self.stage), "The supplied gate has another parent roster")
        aliases = sorted(nominee["aliases"], key=lambda item: tuple(item["held_pair"]))
        actual = [pair for pair in combinations(law, 2) if pair in self.held]
        require(actual and [tuple(item["held_pair"]) for item in aliases] == actual,
                "Offer aliases do not reproduce every already held pair")
        for item in aliases:
            require(tuple(sorted((*item["held_pair"], item["third"]))) == law, "A paying alias has the wrong third")
        offer = {"birth": USE, "knot": law, "held_pair": aliases[0]["held_pair"], "third": aliases[0]["third"],
                 "verdict": "accepted", "proposal_kind": "enumerated_gate_legal", "nominee_rank": rank}
        return law, offer, aliases

    def cut_solvers(self, stack, law):
        contexts = {}
        for omitted, cut in self.cuts.items():
            roster = cut + (law,)
            formula = list(clauses(roster))
            contexts[omitted] = {
                "roster": roster, "masks": laws_masks(roster),
                "removed": self.births[UPPER - 1] if omitted == "birth24" else self.base[LOWER],
                "raw": stack.enter_context(Cadical195(bootstrap_with=formula)),
                "reimposed": stack.enter_context(Cadical195(bootstrap_with=formula + list(REIMPOSE))),
            }
        return contexts

    def read_cut(self, ctx, axes, word):
        fixed = PRIOR.indicators(axes, word)
        removed_mask, = laws_masks((ctx["removed"],))
        checks = {}

        def select(solver, assumptions):
            if not solver.solve(assumptions=assumptions):
                return None
            raw = state(solver)
            require(checked(raw, ctx["masks"]) and not checked(raw, (removed_mask,))
                    and PRIOR.bits(raw, axes) == word, "Restored choice does not obey exactly its cut roster")
            return self.witness(raw, axes)

        checks["restored"] = select(ctx["raw"], fixed)
        checks["bypass"] = select(ctx["reimposed"], fixed)
        if checks["bypass"] is not None:
            require(checks["bypass"]["old_quartet_word"] not in OLD_MISSING, "Reimposition still allowed a forbidden quartet")
        compatible = [original for original in OLD_MISSING if all(
            word[axes.index(name)] == original[Q.index(name)] for name in Q if name in axes
        )]
        require(len(compatible) <= 1, "A fixed new word did not select a unique possible old forbidden word")
        through = None
        if compatible:
            through = select(ctx["raw"], [*fixed, *PRIOR.indicators(Q, compatible[0])])
            require(through is None or through["old_quartet_word"] == compatible[0], "Wrong old-quartet restoration")
        checks["via_old_quartet"] = through
        checks["restores"] = checks["restored"] is not None
        checks["old_quartet_restores"] = through is not None
        checks["still_possible_when_old_quartet_reimposed"] = checks["bypass"] is not None
        require(checks["restores"] == (checks["old_quartet_restores"] or checks["still_possible_when_old_quartet_reimposed"]),
                "The old quartet and bypass do not exhaust the reconstructed cut")
        return {"reading_word": word, "compatible_old_forbidden_words": compatible, **checks}

    def loss(self, axes, slot, post, law, contexts, representative):
        lost = (representative, representative.translate(FLIP))
        intact_siblings, before_witnesses = [], []
        for b, word in enumerate(lost):
            before = self.pre[axes][word]
            require(not checked(before, laws_masks((law,))), "The lost pre-use witness satisfies the later offer")
            before_witnesses.append({"bin_index": b, **self.witness(before, axes)})
            new_bit = word[slot].translate(FLIP)
            sibling = word[:slot] + new_bit + word[slot + 1:]
            require(sibling in post, "A proper new quartet lost both values at the holder's coordinate")
            witnessed = self.witness(post[sibling], axes)
            require(witnessed["old_quartet_word"] not in OLD_MISSING,
                    "The intact sibling violates the previously formed quartet")
            intact_siblings.append({"bin_index": b, **witnessed})
        cuts = {omitted: [self.read_cut(context, axes, word) for word in lost] for omitted, context in contexts.items()}
        for endpoints in cuts.values():
            for key in ("restores", "old_quartet_restores", "still_possible_when_old_quartet_reimposed"):
                require(endpoints[0][key] == endpoints[1][key], "Complementary lost words have asymmetric cut statuses")
        restoring = sum(rows[0]["restores"] for rows in cuts.values())
        old_joint = sum(rows[0]["old_quartet_restores"] for rows in cuts.values())
        exclusive = sum(
            rows[0]["old_quartet_restores"] and not rows[0]["still_possible_when_old_quartet_reimposed"]
            for rows in cuts.values()
        )
        if exclusive == 2:
            outcome = "strict_both_cut_release"
        elif restoring == 2:
            outcome = "both_cut_release_with_bypass"
        elif restoring:
            outcome = "one_cut_release"
        else:
            outcome = "no_cut_release"
        return {
            "lost_by_bin": lost, "cuts": cuts, "outcome": outcome, "restoring_cuts": restoring,
            "old_quartet_restoring_cuts": old_joint, "old_quartet_only_cuts": exclusive,
            "before_witnesses": before_witnesses, "intact_siblings": intact_siblings,
        }

    def check_strict(self, cut_contexts, law, candidate):
        axes = candidate["axes"]
        ref_map = {v: v if v in SHARED else WIDTH + v for v in REAL}
        ref_clauses = list(clauses(self.reference, ref_map))
        require(set(ref_map.values()) & set(REAL) == set(SHARED), "Reference shares a private identity")
        stage = self.stage + (law,)
        with Minisat22(bootstrap_with=[*clauses(stage), *ref_clauses]) as cross:
            for sibling, missing in zip(candidate["intact_siblings"], candidate["lost_by_bin"], strict=True):
                require(not cross.solve(assumptions=PRIOR.indicators(axes, missing)), "Strict word is allowed in the intact history")
                require(cross.solve(assumptions=self.fixed_actual_reference(sibling, ref_map)), "Intact sibling does not replay")
        issued = []
        for omitted, rows in candidate["cuts"].items():
            ctx = cut_contexts[omitted]
            formula = list(clauses(ctx["roster"])) + ref_clauses
            with Minisat22(bootstrap_with=formula) as cross:
                for b, row in enumerate(rows):
                    witness = row["via_old_quartet"]
                    fixed = self.fixed_actual_reference(witness, ref_map)
                    require(cross.solve(assumptions=fixed), "Complete actual and independent reference do not replay")
                    issued.append({"omitted": omitted, "bin_index": b, "omitted_knot": ctx["removed"], **witness})
                for forbidden in REIMPOSE:
                    cross.add_clause(forbidden)
                for row in rows:
                    require(not cross.solve(assumptions=PRIOR.indicators(axes, row["reading_word"])),
                            "A new restoration survived reimposition on the independent backend")
        return issued

    @staticmethod
    def fixed_actual_reference(witness, ref_map):
        raw, ref = int(witness["actual_state_hex"], 16), int(witness["reference_state_hex"], 16)
        return [
            *PRIOR.indicators(REAL, PRIOR.bits(raw, REAL)),
            *PRIOR.indicators(tuple(ref_map.values()), PRIOR.bits(ref, REAL)),
        ]

    def score_arm(self, nominee, gate):
        """Read a legal nominee alone, without touching or scoring any other arm."""
        law, offer, aliases = self.candidate_offer(nominee, gate)
        roster = self.stage + (law,)
        cert = gate.get("certificate", {})
        if "stage_sha256" in cert:
            require(cert["stage_sha256"] == digest(roster), "The supplied gate certificate describes another stage")
        counts = Counter()
        panels, positives, nearest = [], [], {}
        with ExitStack() as stack:
            after = stack.enter_context(Cadical195(bootstrap_with=clauses(roster)))
            masks = laws_masks(roster)
            contexts = None
            for holder, slot, axes in AXES:
                pre = self.pre[axes]
                post = projection(after, axes, masks)
                require(set(post) <= set(pre), "A later law added a possible quartet word")
                assessment = row_checks(post)
                before_free = occupancy_mask(pre) == FULL
                panel = {
                    "holder": holder, "replaced_name": Q[slot], "replaced_slot": slot, "axes": axes,
                    "retained_axes": (*Q[:slot], *Q[slot + 1:]), "before_free": before_free,
                    "before_words": list(pre), "after_words": list(post), "before_mask": occupancy_mask(pre),
                    "after_mask": occupancy_mask(post), "checks": assessment,
                    "newly_missing_words": [word for word in pre if word not in post], "losses": [],
                }
                counts["readings"] += 1
                counts["before_free"] += int(before_free)
                panels.append(panel)
                if not before_free:
                    classification = "before_not_free"
                elif not assessment["K1"]:
                    classification = "still_free"
                elif not all(assessment[key] for key in ("K1", "K2", "K3")):
                    classification = "proper_projections_constrained"
                else:
                    classification = "new_knot"
                panel["classification"] = classification
                counts[classification] += 1
                if classification != "new_knot":
                    key = -sum(map(len, assessment["forgotten_axis_missing_words"]))
                    remember(nearest, classification, panel, (key,))
                    continue

                canonical_report = canonical(tuple(post), slot)
                panel["canonical"] = canonical_report
                if contexts is None:
                    contexts = self.cut_solvers(stack, law)
                for word in panel["newly_missing_words"]:
                    if word >= word.translate(FLIP):
                        continue
                    loss = self.loss(axes, slot, post, law, contexts, word)
                    panel["losses"].append(loss)
                    counts["complementary_word_losses"] += 1
                    outcome = loss["outcome"]
                    counts[outcome] += 1
                    grade = (loss["old_quartet_only_cuts"], loss["old_quartet_restoring_cuts"], loss["restoring_cuts"])
                    relevant = {key: panel[key] for key in (
                        "holder", "replaced_name", "replaced_slot", "axes", "retained_axes", "before_words",
                        "after_words", "before_mask", "after_mask",
                    )}
                    remember(nearest, outcome, {**relevant, **loss}, grade)
                    if outcome != "strict_both_cut_release":
                        continue
                    candidate = {
                        **relevant, **loss, "canonical": canonical_report,
                        "knot_missing_words": list(panel["newly_missing_words"]), "arm_rank": nominee["rank"],
                        "base": self.base, "births": self.births + (law,), "use": USE, "knot": law,
                        "offer": offer, "payer_aliases": aliases, "later_offers": [offer],
                        "old_quartet": Q, "old_excluded": OLD_MISSING, "reference_shared": SHARED,
                        "reference_stage_sha256": digest(self.reference), "complete_stage_sha256": digest(roster),
                    }
                    candidate["actual_witnesses"] = self.check_strict(contexts, law, candidate)
                    require(len(candidate["actual_witnesses"]) == 4, "Missing a full restoration assignment")
                    positives.append(candidate)
        denominator_keys = (
            "readings", "before_free", "before_not_free", "still_free", "proper_projections_constrained",
            "new_knot", "complementary_word_losses", "no_cut_release", "one_cut_release",
            "both_cut_release_with_bypass", "strict_both_cut_release",
        )
        return {
            "arm_rank": nominee["rank"], "knot": law, "payer_aliases": aliases, "canonical_offer": offer,
            "counts": {key: counts[key] for key in denominator_keys}, "readings": panels, "candidates": positives,
            "nearest": {key: value for key, (_, value) in nearest.items()},
            "stage_sha256": digest(roster), "parent_stage_sha256": digest(self.stage),
        }


def remember(nearest, reason, sample, score):
    previous = nearest.get(reason)
    if previous is None or score > previous[0]:
        nearest[reason] = score, sample
