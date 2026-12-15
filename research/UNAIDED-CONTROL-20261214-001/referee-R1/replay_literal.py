"""Read the recorded events from literal eight-name predicates."""

import argparse
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
SOURCE = RESEARCH / "THREE-INPUTS-20261214-001" / "referee-R1" / "literal_three.py"
ORDER_SOURCE = RESEARCH / "KEPT-CHANGES-20261214-001" / "referee-R1" / "law.py"
sys.path[:0] = [str(SOURCE.parent), str(ORDER_SOURCE.parent)]
from law import State
from literal_three import Diagram, SEED, physical_clauses, truth_table_validation


SHARED_OMISSION = {("first", 60, 273): 269, ("pairs", 54, 119): 101}
PHYSICAL_CONFLICT_BUDGET = 10_000


class LiteralDiagram(Diagram):
    def exists(self, root, names):
        """Existentially forget names using a memoized disjunction."""
        largest = max(names)

        @cache
        def disjoin(left, right):
            if left > right:
                left, right = right, left
            if right == 1 or left == 1:
                return 1
            if left == 0 or left == right:
                return right
            a, b = self.nodes[left], self.nodes[right]
            name = min(a[0], b[0])
            lo_a, hi_a = self.branches(a, name, left)
            lo_b, hi_b = self.branches(b, name, right)
            return self.node(name, disjoin(lo_a, lo_b), disjoin(hi_a, hi_b))

        @cache
        def visit(node):
            if node <= 1 or self.nodes[node][0] > largest:
                return node
            name, low, high = self.nodes[node]
            low, high = visit(low), visit(high)
            return disjoin(low, high) if name in names else self.node(name, low, high)

        result = visit(root)
        disjoin.cache_clear()
        visit.cache_clear()
        return result

    def compact(self, root):
        """Keep precisely the nodes reachable from the current predicate."""
        new = LiteralDiagram()

        @cache
        def copy(node):
            if node <= 1:
                return node
            name, low, high = self.nodes[node]
            return new.node(name, copy(low), copy(high))

        root = copy(root)
        copy.cache_clear()
        return new, root

    def reorder(self, root, mapped):
        """Rebuild the same Boolean function under a different variable order."""
        new = LiteralDiagram()

        @cache
        def guard_on(guard, low, high):
            if low == high:
                return low
            low_top = new.nodes[low][0] if low > 1 else sys.maxsize
            high_top = new.nodes[high][0] if high > 1 else sys.maxsize
            name = min(guard, low_top, high_top)
            if name == guard:
                return new.node(guard, low, high)
            low_lo, low_hi = new.nodes[low][1:] if low_top == name else (low, low)
            high_lo, high_hi = new.nodes[high][1:] if high_top == name else (high, high)
            return new.node(name, guard_on(guard, low_lo, high_lo), guard_on(guard, low_hi, high_hi))

        @cache
        def transfer(node):
            if node <= 1:
                return node
            name, low, high = self.nodes[node]
            return guard_on(mapped[name], transfer(low), transfer(high))

        new_root = transfer(root)
        transfer.cache_clear()
        guard_on.cache_clear()
        return new.compact(new_root)


def fresh(birth):
    start = 9 + 6 * (birth - 1)
    return tuple(range(start, start + 6))


def guide_order(guide):
    """Use the predecessor's decomposition exclusively as an ordering hint."""
    for part in sorted(guide.parts, key=len):
        network = part._network
        tables = network.tables
        center = max(tables, key=lambda holder: len(tables[holder].links))

        def descend(holder, parent):
            table = tables[holder]
            yield from sorted(table.names)
            for link in sorted(table.links):
                x, y = network.links[link]
                child = y if x == holder else x
                if child != parent:
                    yield from descend(child, holder)

        yield from descend(center, None)


def instances(event):
    wanted = {}
    by_loss = {}
    for item in event["keepers"]:
        if item["keeper"]:
            by_loss.setdefault(tuple(item["loss"]), []).append(item)
    for loss, rows in by_loss.items():
        if len(rows) < 2:
            continue
        wanted.setdefault((), []).append((loss, rows[0]["full"]))
        for row in rows:
            wanted.setdefault(tuple(row["omitted_births"]), []).append((loss, row["withheld"]))
    return wanted


def common_removal(event, scenarios, root_birth):
    removed = []
    missing = set()
    for birth, (x, y) in enumerate(event["ordered_pairs"], 1):
        if birth == root_birth or x in missing or y in missing:
            removed.append(birth)
            missing.update(fresh(birth))
    assert event["birth"] not in removed and tuple(removed) not in scenarios
    covered = [(pair, flags) for omitted, cases in scenarios.items() if set(removed) <= set(omitted)
               for pair, flags in cases]
    loss_pairs = {pair for pair, _ in scenarios[()]}
    assert all(sum(pair == tested for tested, _ in covered) >= 2 for pair in loss_pairs)
    expected = {"before_present": True, "after_present": True,
                "before_meets": True, "after_meets": True}
    return tuple(removed), [(pair, expected) for pair in sorted(loss_pairs)]


def missing_word(diagram, root, pair):
    """An assignment that falsifies the allowed relation before and after the two flips."""
    nodes = diagram.nodes
    failures = set()

    def find(left, right):
        if left == 1 or right == 1:
            return None
        if left == right == 0:
            return 0
        if (left, right) in failures:
            return None
        left_name = nodes[left][0] if left else sys.maxsize
        right_name = nodes[right][0] if right else sys.maxsize
        name = min(left_name, right_name)
        left_low, left_high = nodes[left][1:] if left_name == name else (left, left)
        right_low, right_high = nodes[right][1:] if right_name == name else (right, right)
        if name in pair:
            right_low, right_high = right_high, right_low
        word = find(left_low, right_low)
        if word is not None:
            return word
        word = find(left_high, right_high)
        if word is not None:
            return word | (1 << (name - 1))
        failures.add((left, right))
        return None

    return find(root, root)


def readings(diagram, root, cases, live, physical, stage, rank):
    out = []
    for pair, expected in cases:
        present = set(pair) <= live
        assert present == expected[f"{stage}_present"], (pair, expected)
        ranked_pair = tuple(rank[n] for n in pair) if present else ()
        word = missing_word(diagram, root, ranked_pair) if present else None
        assert (word is not None) == expected[f"{stage}_meets"], (pair, expected)
        if present:
            assert diagram.meet(root, ranked_pair) == (word is not None), pair
        physical_mask = None
        physical_checks = []
        if word is not None:
            flip = sum(1 << (n - 1) for n in ranked_pair)
            physical_mask = sum(1 << (name - 1) for name in live if word & (1 << (rank[name] - 1)))
            for missing in (word, word ^ flip):
                assert not diagram.allows(root, missing), (pair, missing)
                assumptions = [name if missing & (1 << (rank[name] - 1)) else -name for name in sorted(live)]
                physical.conf_budget(PHYSICAL_CONFLICT_BUDGET)
                decision = physical.solve_limited(assumptions=assumptions)
                assert decision is not True, (pair, missing)
                physical_checks.append("budget exhausted" if decision is None else "unsatisfiable")
        out.append({"pair": pair, "present": present, "meets": word is not None,
                    "missing_word_mask": hex(physical_mask) if physical_mask is not None else None,
                    "physical_cnf_witness_checks": physical_checks})
    return out


def replay(event, omit, cases, limit, order):
    started = perf_counter()
    target = event["birth"]
    capacity = 9 + 6 * target
    rank = {n: n for n in range(1, capacity)}
    guide = State.seed() if order == "guided" else None
    diagram = LiteralDiagram()
    root = diagram.primitive(tuple(rank[n] for n in SEED))
    live = set(SEED)
    checked = 0
    before = after = None
    compactions = 0
    reorderings = 0
    peak_nodes = 0
    next_compact = 200_000
    with Solver(name="g4", bootstrap_with=list(physical_clauses(SEED))) as physical:
        for birth, pair in enumerate(event["ordered_pairs"][:limit], 1):
            if birth == target:
                before = readings(diagram, root, cases, live, physical, "before", rank)
            if birth in omit:
                continue
            ranked_pair = tuple(rank[n] for n in pair)
            assert set(pair) <= live and diagram.meet(root, ranked_pair), (birth, pair)
            issued = fresh(birth)
            knot = tuple(pair) + issued
            primitive = diagram.primitive(tuple(rank[n] for n in knot))
            root = diagram.exists(diagram.and_(root, primitive), set(ranked_pair))
            assert root not in (0, 1)
            diagram.conjunctions.clear()
            peak_nodes = max(peak_nodes, len(diagram.nodes))
            physical.append_formula(list(physical_clauses(knot)))
            live.difference_update(pair)
            live.update(issued)
            checked += 1
            if guide is not None:
                guide.step(*pair, issued)
            if guide is not None and checked % 8 == 0:
                names = list(guide_order(guide))
                assert set(names) == live and len(names) == len(live)
                names.extend(range(issued[-1] + 1, capacity))
                new_rank = {name: pos for pos, name in enumerate(names, 1)}
                diagram, root = diagram.reorder(root, {rank[n]: new_rank[n] for n in live})
                rank = new_rank
                reorderings += 1
                next_compact = 200_000 + 2 * len(diagram.nodes)
            elif len(diagram.nodes) > next_compact:
                diagram, root = diagram.compact(root)
                next_compact = 200_000 + 2 * len(diagram.nodes)
                compactions += 1
            if birth % 10 == 0:
                print(birth, len(diagram.nodes), round(perf_counter() - started, 2), "seconds", flush=True)
        if before is not None:
            after = readings(diagram, root, cases, live, physical, "after", rank)
    return {"omitted_births": omit, "births_checked": checked, "before": before, "after": after,
            "diagram_nodes": len(diagram.nodes), "peak_diagram_nodes_before_compaction": peak_nodes,
            "compactions": compactions, "reorderings": reorderings, "seconds": perf_counter() - started}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=int, choices=range(1, 5))
    parser.add_argument("--limit", type=int)
    parser.add_argument("--order", choices=("birth", "guided"), default="guided")
    parser.add_argument("--tapes", type=Path, default=HERE / "replay_tapes.json")
    parser.add_argument("--common-removal", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    sys.setrecursionlimit(5000)
    data = args.tapes.read_bytes()
    events = []
    for index, event in enumerate(json.loads(data)["events"], 1):
        if args.case and index != args.case:
            continue
        metadata = {key: event[key] for key in ("draw", "seed", "birth")}
        rows = []
        scenarios = instances(event)
        key = event["draw"], event["seed"], event["birth"]
        common_root = SHARED_OMISSION.get(key) if args.common_removal else None
        if common_root is not None:
            omitted, cases = common_removal(event, scenarios, common_root)
            scenarios[omitted] = cases
        for omitted, cases in scenarios.items():
            print(metadata, "omits", len(omitted), "births", flush=True)
            row = replay(event, omitted, cases, args.limit, args.order)
            rows.append(row)
            print(json.dumps(row, separators=(",", ":")), flush=True)
        events.append({**metadata, "common_removal_root": common_root, "replays": rows})
    if args.output:
        with args.output.open("x") as output:
            json.dump({"events": events, "pilot_limit": args.limit, "variable_order": args.order,
                       "truth_table_validation": truth_table_validation(),
                       "tapes_file": args.tapes.name, "tapes_sha256": sha256(data).hexdigest(),
                       "physical_cnf_conflict_budget_per_witness_word": PHYSICAL_CONFLICT_BUDGET,
                       "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss},
                      output, indent=2)
            output.write("\n")


if __name__ == "__main__":
    main()
