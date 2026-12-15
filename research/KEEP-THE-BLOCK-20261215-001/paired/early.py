"""Complete literal seed menus through four payments, up to issuer symmetry."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement
import json
from math import comb
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "FIRST-USE-20261215-001/audit"))
from paired import Diagram, SEED, compact, issue_groups, literal_parts, pay, rename


def canonical_menu(diagram, state):
    parts = sorted(literal_parts(diagram, state), key=lambda names: (len(names), min(names)))
    return parts, tuple(map(len, parts))


def launches(diagram, state, rank):
    groups = issue_groups(state[1])
    parts, _ = canonical_menu(diagram, state)
    membership = {name: index for index, part in enumerate(parts) for name in part}
    output_names = tuple(range(9 + 6 * rank, 15 + 6 * rank))
    counted = 0
    for i, j in combinations_with_replacement(range(len(groups)), 2):
        first, second = groups[i], groups[j]
        if i == j:
            if len(first) < 2:
                continue
            pair, multiplicity = first[:2], comb(len(first), 2)
        else:
            pair, multiplicity = (first[0], second[0]), len(first) * len(second)
        if not membership[pair[0]] == membership[pair[1]]:
            assert not diagram.meet(state[0], pair)
            continue
        child, status = pay(diagram, state, pair, output_names)
        assert status == "paid"
        counted += multiplicity
        yield pair, multiplicity, child
    assert counted == sum(comb(len(group), 2) for group in parts)


def profile(diagram, state):
    parts, sizes = canonical_menu(diagram, state)
    ordered = [name for group in parts for name in sorted(group)]
    mapping = dict(zip(ordered, range(1, len(ordered) + 1)))
    return sizes, rename(diagram, state[0], mapping)


def search(depth):
    recorded = defaultdict(lambda: defaultdict(dict))
    prefix_counts = Counter()
    weighted_counts = Counter()
    max_nodes = 0

    def explore(diagram, state, tape, multiplicity):
        nonlocal max_nodes
        rank = len(tape)
        prefix_counts[rank] += 1
        weighted_counts[rank] += multiplicity
        sizes, root = profile(summary_diagram, insert(summary_diagram, diagram, state))
        recorded[rank][sizes].setdefault(root, tape)
        if rank < depth:
            for pair, weight, child in launches(diagram, state, rank):
                max_nodes = max(max_nodes, len(diagram.nodes))
                fresh, states = compact(diagram, {"child": child})
                explore(fresh, states["child"], (*tape, pair), multiplicity * weight)

    diagram = Diagram()
    summary_diagram = Diagram()
    explore(diagram, (diagram.primitive(SEED), frozenset(SEED)), (), 1)
    by_rank = []
    panels = []
    for rank in range(depth + 1):
        menus = recorded[rank]
        by_rank.append({"rank": rank, "representative_tapes": prefix_counts[rank],
                        "literal_labelled_tapes": weighted_counts[rank],
                        "normalized_tables_by_menu": {str(sizes): len(group) for sizes, group in sorted(menus.items())}})
        for sizes, group in sorted(menus.items()):
            for (first, first_tape), (second, second_tape) in combinations(group.items(), 2):
                intersection = summary_diagram.and_(first, second)
                if intersection == first:
                    small, large = second_tape, first_tape
                elif intersection == second:
                    small, large = first_tape, second_tape
                else:
                    continue
                panels.append({"rank": rank, "part_sizes": sizes, "smaller_missing_table": small,
                               "larger_missing_table": large})
    return {"cut": depth, "coverage": by_rank, "peak_local_diagram_nodes": max_nodes,
            "strict_inclusions_under_sorted_alignment": len(panels), "first_inclusions": panels[:24]}


def insert(target, original, state):
    seen = {0: 0, 1: 1}

    def copy(root):
        if root not in seen:
            name, low, high = original.nodes[root]
            seen[root] = target.node(name, copy(low), copy(high))
        return seen[root]

    return copy(state[0]), state[1]


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, choices=(2, 3, 4), default=4)
    options = parser.parse_args()
    print(json.dumps(search(options.depth), indent=2))
