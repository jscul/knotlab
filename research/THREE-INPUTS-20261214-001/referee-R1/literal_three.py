"""Replay the saved tree tapes from the eight-name primitive.

The paid names are existentially abstracted in a Boolean decision diagram.
Each proposed payment is a SAT query for a missing word and its two-flip.
Every resulting witness is also checked against the original unprojected CNF.
"""

import argparse
from collections import Counter, deque
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Solver


STUDY = Path(__file__).resolve().parents[1]
EARLIER_REFEREE = STUDY.parent / "SELF-ORGANIZE-20261214-001" / "referee-R1"
SAVED_TREE_FILES = (
    "tree_law3_B_3.json",
    "tree_law3_B_4.json",
    "tree_law3_B_5.json",
    "tree_ref_B_3_4_5_6_7_8.json",
    "tree_ref_B_9_10_11_12.json",
    "tree_ref_C_3_4_5_6.json",
)
sys.path.insert(0, str(EARLIER_REFEREE))
from literal_histories import ALLOWED_WEIGHTS, Diagram, SEED, physical_closure


@dataclass(frozen=True)
class Birth:
    pair: tuple[int, int]
    fresh: tuple[int, ...]


@dataclass(frozen=True)
class Tape:
    prelude: list[Birth]
    contributions: list[tuple[int, ...]]
    inside: list[tuple[Birth, Birth]]
    common: list[Birth]
    probe: tuple[int, int]
    groups: dict[int, int]

    @property
    def baseline(self):
        yield from self.prelude
        for first, second in self.inside:
            yield first
            yield second
        yield from self.common


def tree_tape(k, *, seed_births=3, joined_pairs=None):
    groups = dict.fromkeys(SEED, 1)

    def issue(pair, group=None):
        start = len(groups) + 1
        fresh = tuple(range(start, start + 6))
        groups.update(dict.fromkeys(fresh, group if group is not None else start))
        return Birth(pair, fresh)

    prelude = [issue((name, name + 1)) for name in range(1, 2 * seed_births, 2)]
    queue = deque(birth.fresh for birth in prelude)
    while len(queue) < k:
        root = queue.popleft()
        for pair in (root[:2], root[2:4]):
            birth = issue(pair)
            prelude.append(birth)
            queue.append(birth.fresh)

    contributions = list(queue)
    inside = [(issue(root[:2], root[0]), issue(root[2:4], root[0])) for root in contributions]
    if joined_pairs is None:
        joined = contributions[1:] + contributions[:1]
        joined_pairs = [(root[4], partner[5]) for root, partner in zip(contributions, joined)]
    common = [issue(pair) for pair in joined_pairs]
    joins = [birth.fresh for birth in common]

    def narrow(root):
        first = issue(root[:2], root[0])
        second = issue(root[2:4], root[0])
        third = issue((root[4], first.fresh[0]), root[0])
        common.extend((first, second, third))
        return root[5], second.fresh[0]

    for root in joins[1:]:
        issue_last = narrow(root)
        common.append(issue(issue_last, root[0]))
    probe = narrow(joins[0])
    return Tape(prelude, contributions, inside, common, probe, groups)


def saved_tapes():
    records = {}
    sources = {}
    for filename in SAVED_TREE_FILES:
        path = STUDY / "results" / filename
        data = path.read_bytes()
        name, _, variant, *_ = path.stem.split("_")
        assert name == "tree" and variant in ("B", "C"), path
        sources[filename] = {"sha256": sha256(data).hexdigest(), "k": []}
        for row in json.loads(data):
            k = row["k"]
            tape = tree_tape(k)
            assert row["contrib_sixes"] == [root[0] for root in tape.contributions], path
            assert row["prelude"] == [list(birth.pair) for birth in tape.prelude], path
            assert row["tape"] == [list(birth.pair) for birth in tape.common], path
            assert row["probe"] == list(tape.probe), path
            records.setdefault((variant, k), []).append(row)
            sources[filename]["k"].append(k)
    return records, sources


def match_history(tape, saved, label):
    """Use the saved prelude and common tape, plus the specified physical births."""
    for birth, pair in zip(tape.prelude, saved["prelude"], strict=True):
        yield Birth(tuple(pair), birth.fresh), {}
    for (first, second), root, way in zip(tape.inside, tape.contributions, label, strict=True):
        yield first, {}
        if way == "A":
            yield second, {}
        else:
            v1, v2 = first.fresh[:2]
            u3, u4 = root[2:4]
            if way == "B":
                yield Birth((u3, v1), second.fresh), {u4: v1, v1: u4}
            else:
                assert way == "C"
                yield Birth((v1, v2), second.fresh), {u3: v1, v1: u3, u4: v2, v2: u4}
    for birth, pair in zip(tape.common, saved["tape"], strict=True):
        yield Birth(tuple(pair), birth.fresh), {}


PRIMITIVE_CLAUSES = tuple(
    tuple((index + 1) if not value else -(index + 1) for index, value in enumerate(word))
    for word in product((0, 1), repeat=8)
    if sum(word) not in ALLOWED_WEIGHTS
)


def physical_clauses(names):
    for clause in PRIMITIVE_CLAUSES:
        yield [names[literal - 1] if literal > 0 else -names[-literal - 1] for literal in clause]


def missing_pair(diagram, root, pair, capacity):
    """Return a witness for simultaneous falsity, or None if there is none."""
    truth = capacity + 1
    variables = {}
    clauses = [[truth]]

    def represent(node, flipped):
        if node <= 1:
            return truth if node else -truth
        key = (node, flipped)
        if key not in variables:
            guard, low, high = diagram.nodes[node]
            if flipped and guard in pair:
                guard = -guard
            low, high = represent(low, flipped), represent(high, flipped)
            output = truth + len(variables) + 1
            variables[key] = output
            clauses.extend(([-guard, -output, high], [-guard, output, -high],
                            [guard, -output, low], [guard, output, -low]))
        return variables[key]

    clauses.append([-represent(root, False)])
    clauses.append([-represent(root, True)])
    with Solver(name="g4", bootstrap_with=clauses) as solver:
        if not solver.solve():
            return None
        return {name for name in solver.get_model() if 0 < name <= capacity}


def witness(diagram, root, pair, live, rank, physical):
    rankings = tuple(map(rank.__getitem__, pair))
    values = missing_pair(diagram, root, rankings, len(rank))
    if values is None:
        assert not diagram.meet(root, rankings), pair
        return None
    ones = {name for name in live if rank[name] in values}
    for word in (ones, ones.symmetric_difference(pair)):
        assumptions = [name if name in word else -name for name in sorted(live)]
        assert not physical.solve(assumptions=assumptions), (pair, sorted(word))
    return sorted(ones)


def append_birth(diagram, root, birth, rank, physical):
    knot = birth.pair + birth.fresh
    paid = set(map(rank.__getitem__, birth.pair))
    joint = diagram.and_(root, diagram.primitive(tuple(map(rank.__getitem__, knot))))
    physical.append_formula(list(physical_clauses(knot)))
    return diagram.exists(joint, paid)


def truth_table_validation():
    names = tuple(range(1, 15))
    live = names[2:]
    born = (1, 2, *names[8:])
    primitive = Diagram()
    root = primitive.exists(primitive.and_(primitive.primitive(SEED), primitive.primitive(born)), {1, 2})
    seed_mask = (1 << len(SEED)) - 1
    born_mask = sum(1 << (name - 1) for name in born)
    allowed = {
        word & ~3 for word in range(1 << 14)
        if (word & seed_mask).bit_count() in ALLOWED_WEIGHTS
        and (word & born_mask).bit_count() in ALLOWED_WEIGHTS
    }
    missing = set(range(0, 1 << 14, 4)) - allowed
    assert allowed and missing
    pair_count = 0
    with Solver(name="g4", bootstrap_with=[*physical_clauses(SEED), *physical_clauses(born)]) as physical:
        for word in range(0, 1 << 14, 4):
            assumptions = [name if word & (1 << (name - 1)) else -name for name in live]
            assert physical.solve(assumptions=assumptions) == primitive.allows(root, word) == (word in allowed)
        for index, x in enumerate(live):
            for y in live[index + 1:]:
                flip = (1 << (x - 1)) | (1 << (y - 1))
                expected = any(word ^ flip in missing for word in missing)
                assert (witness(primitive, root, (x, y), live, dict(zip(names, names)), physical) is not None) == expected
                pair_count += 1
    return {"physical_assignments": 1 << 14, "unpaid_words": 1 << len(live),
            "missing_words": len(missing), "pairs": pair_count}


@dataclass(frozen=True)
class ClosureInput:
    live: set[int]
    rows: list[tuple]


def closures(tape, live, rows, swaps):
    history = ClosureInput(live, rows)
    return [sorted(swaps.get(name, name) for name in physical_closure(history, root)) for root in tape.contributions]


def replay(tape, saved, label, reference_rosters, reference_closures, counts, interleave=False):
    group_order = {group: group for group in tape.groups.values()}
    if interleave:
        for contribution, join in zip(tape.contributions, tape.common):
            group_order[join.fresh[0]] = contribution[0] + 1
    ordered = sorted(tape.groups, key=lambda name: (group_order[tape.groups[name]], name))
    rank = {name: index for index, name in enumerate(ordered, 1)}
    diagram = Diagram()
    root = diagram.primitive(tuple(map(rank.__getitem__, SEED)))
    live = set(SEED)
    swaps = {}
    rows = []
    probe_prefixes = []
    first_common = len(tape.prelude) + 2 * len(tape.contributions)
    probe = tuple(saved["probe"])
    with Solver(name="g4", bootstrap_with=list(physical_clauses(SEED))) as physical:
        for index, (birth, new_swaps) in enumerate(match_history(tape, saved, label)):
            assert len(set(birth.pair)) == 2 and set(birth.pair) <= live, (label, index, birth)
            if index >= first_common:
                assert all(swaps.get(name, name) == name for name in birth.pair), (label, index, birth)
                assert all(swaps.get(name, name) == name for name in probe), (label, index, probe)
            test_value = witness(diagram, root, birth.pair, live, rank, physical)
            assert test_value is not None, (label, index, birth)
            if index < len(tape.prelude):
                counts["prelude_birth_queries"] += 1
            elif index < first_common:
                counts["inside_birth_queries"] += 1
            else:
                counts["common_birth_queries"] += 1

            root = append_birth(diagram, root, birth, rank, physical)
            assert root != 1, (label, index, birth)
            live.difference_update(birth.pair)
            live.update(birth.fresh)
            rows.append((birth.pair, birth.fresh))
            assert swaps.keys().isdisjoint(new_swaps), (label, index)
            assert all(new_swaps.get(value) == name and tape.groups[name] == tape.groups[value]
                       for name, value in new_swaps.items()), (label, index)
            swaps.update(new_swaps)
            matched = {swaps.get(name, name) for name in live}
            if index == len(reference_rosters):
                reference_rosters.append(matched)
            assert matched == reference_rosters[index], (label, index)
            counts["matched_prefix_rosters"] += 1
            if index == first_common - 1:
                own_closures = closures(tape, live, rows, swaps)
                if not reference_closures:
                    reference_closures.extend(own_closures)
                assert own_closures == reference_closures, label
                counts["matched_contribution_closures"] += len(own_closures)
            if set(probe) <= live and index + 1 < len(tape.prelude) + 2 * len(tape.contributions) + len(tape.common):
                earlier = witness(diagram, root, probe, live, rank, physical)
                probe_prefixes.append((index + 1, earlier is not None))
                counts["early_probe_queries"] += 1

        assert set(probe) <= live and all(swaps.get(name, name) == name for name in probe)
        final_witness = witness(diagram, root, probe, live, rank, physical)
        counts["final_probe_queries"] += 1
        return len(live), probe_prefixes, final_witness


def run_case(variant, k, saved, limit, interleave=False):
    tape = tree_tape(k)
    counts = Counter()
    reference_rosters = []
    reference_closures = []
    final_witnesses = {}
    early_counts = Counter()
    illegal = []
    started = perf_counter()
    labels = ("".join(ways) for ways in product("A" + variant, repeat=k))
    for index, label in enumerate(labels):
        if limit is not None and index >= limit:
            break
        live, early, final_witness = replay(tape, saved[0], label, reference_rosters, reference_closures, counts,
                                            interleave=interleave)
        assert all(live == row["live"] for row in saved), label
        for prefix, legal in early:
            early_counts[(prefix, legal)] += 1
        if final_witness is None:
            illegal.append(label)
        elif label == "A" * k or label.count("A") == 1:
            final_witnesses[label] = final_witness
    total = counts["final_probe_queries"]
    if limit is None:
        assert total == 2**k
        legal_count = total - len(illegal)
        essential = 0 if not illegal else k
        assert illegal == (["B" * k] if variant == "B" else []), illegal
        for row in saved:
            assert row["histories"] == total and row["legal_in"] == legal_count and row["essential"] == essential
            assert row["illegal_only_in_all_B"] == (variant == "B")
            assert row["births"] == len(tape.common)
    return {
        "variant": variant,
        "contributions": k,
        "counts": dict(counts),
        "final_probe": list(tape.probe),
        "final_probe_illegal_histories": illegal,
        "initial_witness_ones_for_selected_histories": final_witnesses,
        "earlier_probe_queries": [
            {"births_paid": stage, "legal": legal, "histories": count}
            for (stage, legal), count in sorted(early_counts.items())
        ],
        "elapsed_seconds": perf_counter() - started,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=("B", "C"), required=True)
    parser.add_argument("--k", type=int, nargs="+", required=True)
    parser.add_argument("--pilot", type=int, help="Replay only this many histories per k")
    parser.add_argument("--interleave", action="store_true", help="Order each join's names after its first contribution")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.pilot is not None and args.pilot < 1:
        parser.error("the pilot must include at least one history per k")
    records, sources = saved_tapes()
    result = {"truth_table_validation": truth_table_validation(), "saved_tapes": sources, "cases": []}
    for k in args.k:
        case = run_case(args.variant, k, records[(args.variant, k)], args.pilot, interleave=args.interleave)
        print(args.variant, k, case["counts"], "illegal", case["final_probe_illegal_histories"],
              f"elapsed {case['elapsed_seconds']:.3f} seconds", flush=True)
        result["cases"].append(case)
    result["complete_replay_for_reported_sizes"] = args.pilot is None
    result["variable_order_interleaves_contributions_and_joins"] = args.interleave
    if args.output:
        with args.output.open("x") as file:
            file.write(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
