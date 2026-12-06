"""Keep the exact recorded spellings in all earlier and local private controls."""

from dataclasses import dataclass, replace
from itertools import combinations
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/CHANGING-READINGS-20261206-001C/observed_replay"))
from physical import ORIGINALS, payers, relation, require, stage_write, ternary_gate


Q = (11, 21, 28, 30)
OLD_LOSS = ("0011", "1100")
OLDER_ANCHOR = (2, 9)
REAL_FRESH = 31


@dataclass(frozen=True)
class Write:
    pair: tuple
    third: int
    fresh: bool
    role: str

    @property
    def knot(self):
        return tuple(sorted((*self.pair, self.third)))


@dataclass(frozen=True)
class Arm:
    role: str
    stage: tuple
    real_stage: tuple
    mapped: tuple
    fixed_lifts: tuple
    receipts: tuple

    def axes(self, names):
        return tuple(self.mapped[n] for n in names)

    def real(self, write):
        # The historic public payer and third retain their identities after the
        # insertion of comparison names into an earlier position.
        return Write(tuple(sorted(self.axes(write.pair))), self.mapped[write.third], write.fresh, write.role)


def fold(stage, steps):
    paid = []
    for move in steps:
        names = {v for law in stage for v in law}
        available = move.third == max(names)+1 if move.fresh else move.third in names
        row = stage_write(stage, move.knot, move.pair, move.role) if available else {
            "passes": False, "at": move.role, "knot": move.knot, "payer": move.pair, "failure": "different_third_type"}
        row.update(third=move.third, fresh=move.fresh)
        paid.append(row)
        if not row["passes"]:
            return None, tuple(paid)
        stage += (move.knot,)
    return stage, tuple(paid)


def prefix(role, base, earlier, *, drop=None):
    origin_check = ternary_gate(base)
    require(origin_check["passes"], f"The archived starting control is illegal: {role}")
    steps = earlier if drop is None else earlier[:drop]
    stage, receipts = fold(base, steps)
    require(stage is not None, f"The archived chronological control no longer pays: {role}")
    return Arm(role, stage, stage, tuple(range(REAL_FRESH+1)), (), (origin_check, *receipts))


def prepared(role, prior, actual, *, pivot, through, neutral):
    a, b = OLDER_ANCHOR
    p, q = pivot, pivot+1
    mapping = tuple(n if n < pivot else n+2 for n in range(REAL_FRESH+1))
    physical = replace(prior, role=role, mapped=mapping)
    prepared_pair = (Write((a, b), p, True, "older_private_first"), Write((a, p), q, True, "older_private_second"))
    chosen = Write((p, q), physical.mapped[actual.third], False, "older_neutral") if neutral else physical.real(actual)
    tail = tuple(physical.real(move) for move in through)
    stage, receipts = fold(prior.stage, prepared_pair + (chosen,) + tail)
    require(stage is not None, f"The previously certified physical fork changed at {role}: {receipts[-1]}")
    real_stage = prior.real_stage + (() if neutral else (actual.knot,)) + tuple(move.knot for move in through)
    fixed_lifts = ((p, a, "opposite"), (q, physical.mapped[actual.third], "opposite"))
    arm = replace(physical, stage=stage, real_stage=real_stage, fixed_lifts=fixed_lifts, receipts=prior.receipts+receipts)
    require(tuple(relation(arm.stage, arm.axes(Q))) == tuple(relation(arm.real_stage, Q)), f"An older fork has the wrong real source table: {role}")
    return arm


def inherited(base, earlier, cuts):
    states = {"intact": base}
    states.update({f"lower_{i}": base[:i] + base[i+1:] for i in cuts})
    arms = [prefix("intact", base, earlier), prefix("source", base, earlier, drop=4)]
    arms.extend(prefix(role, start, earlier) for role, start in states.items() if role != "intact")
    for role, start in states.items():
        before = prefix(role, start, earlier, drop=4)
        for neutral in (False, True):
            label = f"source_{'fresh' if neutral else 'true'}_on_{role}"
            arms.append(prepared(label, before, earlier[-1], pivot=31, through=(), neutral=neutral))
    for i in cuts:
        lower_role = f"lower_{i}"
        start = prefix(lower_role, states[lower_role], (), drop=None)
        intended, = set(base[i]) - {11, 21}
        actual = Write((11, 21), intended, False, f"reinsert_{lower_role}")
        for neutral in (False, True):
            label = f"{lower_role}_{'fresh' if neutral else 'true'}"
            arms.append(prepared(label, start, actual, pivot=27, through=earlier, neutral=neutral))
    return tuple(arms)


def replay_pair(arms, intro, close):
    result = []
    for arm in arms:
        before, first = fold(arm.stage, (arm.real(intro),))
        terminal, following = fold(before, (arm.real(close),)) if before else (None, ())
        result.append({"arm": arm.role, "public_to_physical": arm.mapped, "earlier_controls_lift": arm.fixed_lifts,
                       "prior_payment": arm.receipts, "first": first, "following": following,
                       "passes": terminal is not None, "prep_stage": before, "end_stage": terminal,
                       "real_prep": arm.real_stage + (intro.knot,), "real_end": arm.real_stage + (intro.knot, close.knot)})
    return tuple(result)


def one_final(role, close, anchor, axes):
    stage = role["prep_stage"]
    moved = role["public_to_physical"]
    mapped_axes = tuple(moved[i] for i in axes)
    p = max(max(law) for law in stage) + 1
    q = p+1
    a, b = anchor
    current = Write(tuple(sorted(moved[i] for i in close.pair)), moved[close.third], False, "local_final_true")
    zero = Write((p, q), moved[close.third], False, "local_final_neutral")
    prep = (Write((a, b), p, True, "local_fresh_first"), Write((a, p), q, True, "local_fresh_second"))
    fork, prepared = fold(stage, prep)
    if fork is None:
        return {"arm": role["arm"], "passes": False, "steps": prepared}
    true, positive = fold(fork, (current,))
    null, neutral = fold(fork, (zero,))
    if true is None or null is None:
        return {"arm": role["arm"], "passes": False, "steps": prepared+positive+neutral}
    want_before, want_after = tuple(relation(role["real_prep"], axes)), tuple(relation(role["real_end"], axes))
    exact_before, exact_after = tuple(relation(null, mapped_axes)), tuple(relation(true, mapped_axes))
    require((want_before, want_after) == (exact_before, exact_after), "A local control changes the real projection")
    return {"arm": role["arm"], "passes": True, "steps": prepared+positive+neutral, "true_stage": true, "neutral_stage": null,
            "public_axes": mapped_axes, "public_before": exact_before, "public_after": exact_after,
            "all_public_projection_lift": ((p, a, "opposite"), (q, moved[close.third], "opposite"))}


def final_controls(roles, close, axes, forbidden):
    equality = set.intersection(*(set(payers(arm["prep_stage"])) for arm in roles))
    anchors = sorted(p for p in equality if set(p) <= ORIGINALS and set(p).isdisjoint(forbidden))
    failures, rolewise = [], {}
    for anchor in anchors:
        checked = [one_final(arm, close, anchor, axes) for arm in roles]
        if all(c["passes"] for c in checked):
            return {"passes": True, "first_common_anchor": anchor, "eligible_common_anchors": len(anchors),
                    "roles": checked, "preceding_trials": failures}
        for arm in checked:
            if arm["passes"]:
                rolewise.setdefault(arm["arm"], (anchor, arm))
        failures.append({"anchor": anchor, "refusals": [r for r in checked if not r["passes"]]})
    return {"passes": False, "eligible_common_anchors": len(anchors), "first_rolewise_matches": rolewise, "all_common_trials": failures}
