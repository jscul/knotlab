"""Literal replay using certified factors of the projected missing relation.

A factor stores the complement of its missing-word predicate. For a payment
inside one factor, conjoin its complement with the new primitive allowed
predicate and existentially abstract the two paid names. All other missing
factors remain as they were. Indeed, wherever an outside missing factor is
false, the old global allowed predicate holds for all choices of the paid
names, and every assignment to the new six admits a primitive completion.

State only proposes an order and factor scopes. Verify each proposed split by
conjoining the existential projections of the missing relation and testing
equality of reduced diagrams. Check payments and query readings on the
literal predicates, including checking one flip in each factor across splits.
"""

import argparse
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter
from types import SimpleNamespace

from small_literal import HERE, singleton_scenarios
from replay_literal import LiteralDiagram, SEED, State, fresh, guide_order, missing_word
from replay_literal import truth_table_validation


@dataclass
class Factor:
    positions: dict
    diagram: LiteralDiagram
    allowed: int
    steps: int = 0

    def has_flips(self, names):
        hits = tuple(self.positions[name] for name in names)
        word = missing_word(self.diagram, self.allowed, hits)
        if word is None:
            return False
        mask = sum(1 << (position - 1) for position in hits)
        assert not self.diagram.allows(self.allowed, word)
        assert not self.diagram.allows(self.allowed, word ^ mask)
        return True


def factor_after_payment(old, pair, issued, proposed):
    diagram = old.diagram
    rank = dict(old.positions)
    first_unused = max(rank.values()) + 1
    rank.update(zip(issued, range(first_unused, first_unused + 6), strict=True))
    primitive = diagram.primitive(tuple(rank[name] for name in pair + issued))
    paid = {rank.pop(name) for name in pair}
    allowed = diagram.exists(diagram.and_(old.allowed, primitive), paid)
    diagram.conjunctions.clear()
    assert allowed not in (0, 1)
    peak = len(diagram.nodes)
    if len(proposed) == 1:
        part, = proposed
        assert rank.keys() == part.names
        if old.steps == 5:
            new_rank = {name: pos for pos, name in enumerate(
                guide_order(SimpleNamespace(parts=(part,))), 1)}
            diagram, allowed = diagram.reorder(allowed, {rank[name]: new_rank[name] for name in rank})
            return [Factor(new_rank, diagram, allowed)], peak
        return [Factor(rank, diagram, allowed, old.steps + 1)], peak

    live_positions = set(rank.values())
    scopes = [{rank[name] for name in part.names} for part in proposed]
    assert set.union(*scopes) == live_positions
    assert sum(map(len, scopes)) == len(live_positions)
    missing = diagram.negate(allowed)
    projected = [diagram.exists(missing, live_positions - scope) for scope in scopes]
    recovered = 1
    for factor in projected:
        assert factor not in (0, 1)
        recovered = diagram.and_(recovered, factor)
    assert recovered == missing
    peak = max(peak, len(diagram.nodes))

    factors = []
    for part, factor in zip(proposed, projected, strict=True):
        new_rank = {name: pos for pos, name in enumerate(
            guide_order(SimpleNamespace(parts=(part,))), 1)}
        new, root = diagram.reorder(diagram.negate(factor), {rank[name]: new_rank[name] for name in part.names})
        factors.append(Factor(new_rank, new, root))
    return factors, peak


def readings(owners, queries, when):
    out = []
    for expected in queries:
        x, y = pair = expected["pair"]
        present = x in owners and y in owners
        if not present:
            meet = False
        elif owners[x] is owners[y]:
            meet = owners[x].has_flips(pair)
        else:
            meet = owners[x].has_flips((x,)) and owners[y].has_flips((y,))
        assert present == expected[f"{when}_present"] and meet == expected[f"{when}_meets"], (when, expected)
        out.append({"pair": pair, "present": present, "meets": meet})
    return out


def replay_factored(event, omitted, queries, prefix, *, snapshots=None):
    started = perf_counter()
    before = after = None
    start = 1
    certified_splits = paid = peak = 0
    if omitted and snapshots is not None:
        start = min(omitted)
        saved_guide, saved_owners, certified_splits, paid, peak = snapshots[start]
        guide = saved_guide.copy()
        owners = saved_owners.copy()
    else:
        guide = State.seed()
        diagram = LiteralDiagram()
        initial = Factor({name: name for name in SEED}, diagram, diagram.primitive(SEED))
        owners = dict.fromkeys(SEED, initial)
    for birth, pair in enumerate(event["ordered_pairs"][start - 1:prefix], start):
        if not omitted and snapshots is not None and birth in snapshots:
            snapshots[birth] = (guide.copy(), owners.copy(), certified_splits, paid, peak)
        if birth == event["birth"]:
            before = readings(owners, queries, "before")
        if birth in omitted:
            continue
        x, y = pair
        assert x in owners and y in owners and owners[x] is owners[y], (birth, pair)
        old = owners[x]
        assert old.diagram.meet(old.allowed, tuple(old.positions[name] for name in pair)), (birth, pair)
        emitted = fresh(birth)
        move = guide.step(x, y, emitted)
        factors, stage_peak = factor_after_payment(old, tuple(pair), emitted, move.parts)
        certified_splits += len(factors) > 1
        paid += 1
        peak = max(peak, stage_peak)
        del owners[x], owners[y]
        for factor in factors:
            owners.update(dict.fromkeys(factor.positions, factor))
        if birth % 100 == 0:
            print("checked", birth, "peak nodes", peak, "seconds", round(perf_counter() - started, 2), flush=True)
    if before is not None:
        after = readings(owners, queries, "after")
    return {"omitted": omitted, "checked_payments": paid, "certified_splits": certified_splits,
            "before": before, "after": after, "peak_nodes_single_touched_diagram": peak,
            "reused_prefix_births": start - 1, "seconds": perf_counter() - started}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--event", nargs=2, type=int, action="append", metavar=("SEED", "BIRTH"), required=True)
    parser.add_argument("--prefix", type=int)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    sys.setrecursionlimit(25000)
    raw = (HERE / "small_results.json").read_bytes()
    events = {(row["seed"], row["birth"]): row for row in json.loads(raw)["events"]}
    output = []
    started = perf_counter()
    for key in args.event:
        event = events[tuple(key)]
        rows = []
        scenarios = singleton_scenarios(event)
        snapshots = {row["omitted"][0]: None for row in scenarios if row["omitted"]}
        for scenario in scenarios:
            print(key, "omitted", scenario["omitted"], flush=True)
            result = replay_factored(event, scenario["omitted"], scenario["queries"], args.prefix,
                                     snapshots=snapshots)
            print(result, flush=True)
            rows.append(result)
            if args.prefix is not None:
                break
        output.append({"seed": event["seed"], "birth": event["birth"], "replays": rows})
    with args.output.open("x") as stream:
        json.dump({"tapes_sha256": sha256(raw).hexdigest(), "prefix": args.prefix,
                   "events": output, "truth_table_validation": truth_table_validation(),
                   "elapsed_seconds": perf_counter() - started,
                   "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss}, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
