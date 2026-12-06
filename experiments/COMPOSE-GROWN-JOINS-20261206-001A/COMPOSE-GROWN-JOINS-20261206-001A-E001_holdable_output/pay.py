"""Chronological whole-stage payments and exact private projection lifts."""

from dataclasses import dataclass
from itertools import combinations
import sys

from population import ROOT, require


sys.path.insert(0, str(ROOT / "research/CHANGING-READINGS-20261206-001C/observed_replay"))
from physical import matched_close, payers, stage_write, ternary_gate


@dataclass(frozen=True)
class Move:
    payer: tuple
    third: int
    fresh: bool

    @property
    def knot(self):
        return tuple(sorted((*self.payer, self.third)))

    def map(self, mapping):
        return Move(tuple(sorted(mapping[v] for v in self.payer)), mapping[self.third], self.fresh)


def steps_for(u, h, v, j):
    return (Move(tuple(sorted((u, h))), 27, True), Move(tuple(sorted((v, j))), 28, True),
            Move((u, 27), 29, True), Move((27, 29), 28, False))


def replay(start, ordered):
    stage = start
    history = []
    initial = ternary_gate(stage)
    if not initial["passes"]:
        return None, {"passes": False, "initial": initial, "steps": history}
    for ordinal, move in enumerate(ordered, 1):
        names = {name for knot in stage for name in knot}
        same_type = move.third == max(names)+1 if move.fresh else move.third in names
        if same_type:
            result = stage_write(stage, move.knot, move.payer, ordinal)
        else:
            result = {"passes": False, "at": ordinal, "knot": move.knot, "payer": move.payer, "failure": "third_type"}
        result.update(third=move.third, fresh=move.fresh)
        history.append(result)
        if not result["passes"]:
            return None, {"passes": False, "initial": initial, "steps": history, "first_failure": result}
        stage += (move.knot,)
    return stage, {"passes": True, "initial": initial, "steps": history}


def isolated(base, moves):
    real_a = (moves[0], moves[2].map({v: 28 if v == 29 else v for v in range(30)}))
    real_b = (moves[1].map({v: 27 if v == 28 else v for v in range(30)}),)
    return {"A": replay(base, real_a)[1], "B": replay(base, real_b)[1],
            "compact_fresh_renaming": {"A": [[27, 27], [29, 28]], "B": [[28, 27]]}}


def lower_control(base, cut, anchor, ordered):
    """Reinsert the real lower knot on a held pair or replace it by its private twin."""
    origin = base[:cut] + base[cut+1:]
    eligible = sorted(p for p in combinations(base[cut], 2) if p in payers(origin))
    handoffs = []
    a, b = anchor
    first, second = Move((a, b), 27, True), Move((a, 27), 28, True)
    mapped = tuple(v if v < 27 else v+2 for v in range(30))
    real_tail = tuple(w.map(mapped) for w in ordered)
    for payer in eligible:
        third, = set(base[cut])-set(payer)
        true_stage, true = replay(origin, (first, second, Move(payer, third, False), *real_tail))
        fresh_stage, fresh = replay(origin, (first, second, Move((27, 28), third, False), *real_tail))
        if true_stage is not None and fresh_stage is not None:
            return {"passes": True, "lower_index": cut, "anchor": anchor, "lower_reinserted_on": payer, "lower_third": third,
                    "true": true, "fresh": fresh, "true_stage": true_stage, "fresh_stage": fresh_stage,
                    "real_to_physical": mapped, "all_real_projection_lift": ((27, a), (28, third)), "earlier_trials": handoffs}
        handoffs.append({"payer": payer, "third": third, "true": true, "fresh": fresh})
    return {"passes": False, "lower_index": cut, "anchor": anchor, "earlier_trials": handoffs}


def final_controls(base, cuts, states, axes, earlier_inputs, moves):
    """Use one common legal private pair on the same real close in all three rosters."""
    no_new_name = set(range(27))
    disjoint = set(axes) | set(earlier_inputs) | {v for i in cuts for v in base[i]}
    common = set.intersection(*(set(payers(s[:-1])) for s in states.values()))
    candidates = sorted(pair for pair in common if set(pair) <= no_new_name and not set(pair) & disjoint)
    close = moves[-1]
    event = {"held_pair": close.payer, "knot": close.knot, "third": close.third}
    failures = []
    for anchor in candidates:
        upper = {role: matched_close(stage[:-1], event, anchor, axes, 30) for role, stage in states.items()}
        if not all(pair["passes"] for pair in upper.values()):
            failures.append({"anchor": anchor, "failed_upper_roles": [role for role, fork in upper.items() if not fork["passes"]]})
            continue
        lower = tuple(lower_control(base, index, anchor, moves) for index in cuts)
        if all(fork["passes"] for fork in lower):
            return {"passes": True, "anchor": anchor, "upper": upper, "lower": lower, "earlier_failed_anchors": failures,
                    "eligible_anchors": len(candidates)}
        failures.append({"anchor": anchor, "failed_lower_roles": [l for l in lower if not l["passes"]]})
    return {"passes": False, "earlier_failed_anchors": failures, "eligible_anchors": len(candidates)}
