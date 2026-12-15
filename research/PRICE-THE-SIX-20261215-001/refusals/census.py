"""Count losses of the initial even parity on private services of one raw six."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations_with_replacement
import json
from math import comb
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "SELF-ORGANIZE-20261214-001/referee-R1"))
from literal_histories import Diagram, SEED


OUTSIDE = tuple(range(3, 9))
ORIGINAL = tuple(range(9, 15))


def issue_groups(names):
    groups = defaultdict(list)
    for name in sorted(names):
        groups[(name - 9) // 6 if name >= 9 else -1].append(name)
    return tuple(tuple(group) for group in groups.values())


def pair_types(groups):
    for a, b in combinations_with_replacement(groups, 2):
        if a != b:
            yield (a[0], b[0]), len(a) * len(b)
        elif len(a) > 1:
            yield a[:2], comb(len(a), 2)


def partition(diagram, allowed, groups):
    group_of = {name: group for group in groups for name in group}
    neighbors = {name: {name} for name in group_of}
    for pair, _ in pair_types(groups):
        if diagram.meet(allowed, pair):
            a, b = map(group_of.__getitem__, pair)
            for name in a:
                neighbors[name].update(b)
            for name in b:
                neighbors[name].update(a)
    for group in neighbors.values():
        assert len(group) >= 2 and all(neighbors[name] == group for name in group)
    return frozenset(frozenset(group) for group in neighbors.values())


def parity(diagram, names):
    even, odd = 1, 0
    for name in reversed(sorted(names)):
        even, odd = diagram.node(name, even, odd), diagram.node(name, odd, even)
    return odd, even


def sector_choices(diagram, missing, tests):
    return tuple(bit for bit, sector in enumerate(tests) if diagram.and_(missing, sector))


def verify_factors(diagram, missing, live, parts):
    if len(parts) < 2:
        return
    for part in parts:
        x = diagram.exists(missing, live - part)
        y = diagram.exists(missing, part)
        assert diagram.and_(x, y) == missing


def new_six(rank):
    first = 15 + 6 * rank
    return tuple(range(first, first + 6))


def payment(diagram, allowed, pair, fresh):
    joint = diagram.and_(allowed, diagram.primitive(pair + fresh))
    return diagram.exists(joint, set(pair))


def origin_successor(pieces, pair, fresh):
    touched = tuple(p for p in pieces if set(pair) & p[1])
    originals = frozenset.union(*(p[0] for p in touched))
    live = frozenset.union(*(p[1] for p in touched)).difference(pair).union(fresh)
    return tuple(p for p in pieces if p not in touched) + ((originals, live),)


class NamedRelations:
    """Complete truth functions under the increasing-name correspondence."""

    def __init__(self):
        self.nodes = {}

    def identify(self, diagram, allowed, live):
        slot = {name: i for i, name in enumerate(sorted(live))}
        seen = {0: 0, 1: 1}

        def visit(root):
            if root not in seen:
                name, low, high = diagram.nodes[root]
                key = (slot[name], visit(low), visit(high))
                seen[root] = self.nodes.setdefault(key, 2 + len(self.nodes))
            return seen[root]

        return visit(allowed)


@dataclass
class Totals:
    representative_prefixes: int = 0
    physical_prefixes: int = 0
    private_menu_mass: Fraction = Fraction()

    def add(self, multiplicity, mass):
        self.representative_prefixes += 1
        self.physical_prefixes += multiplicity
        self.private_menu_mass += mass

    def data(self):
        return vars(self)


def local_reversal(diagram, new_missing, old_missing, pair, fresh):
    """Independently reconstruct both old completions for every fresh word."""
    fresh_odd, fresh_even = parity(diagram, fresh)
    payer_odd, payer_even = parity(diagram, pair)
    neg = diagram.negate

    def all_completions(old_payer_section):
        bad = diagram.and_(neg(old_missing), old_payer_section)
        return neg(diagram.exists(bad, set(pair)))

    a = diagram.and_(all_completions(payer_odd), fresh_even)
    b = diagram.and_(all_completions(payer_even), fresh_odd)
    backwards = neg(diagram.and_(neg(a), neg(b)))
    for constant in (0, 1):
        forbidden = 1
        for name in reversed(fresh):
            forbidden = diagram.node(name, 0, forbidden) if constant else diagram.node(name, forbidden, 0)
        backwards = diagram.and_(backwards, neg(forbidden))
    assert backwards == new_missing


def run(depth):
    diagram = Diagram()
    b_sectors = parity(diagram, OUTSIDE)
    rel = NamedRelations()
    outside_group = frozenset(OUTSIDE)
    by_rank = defaultdict(Totals)
    by_shape = [defaultdict(Totals) for _ in range(depth + 1)]
    menus = [defaultdict(Totals) for _ in range(depth)]
    named_types = [set() for _ in range(depth + 1)]
    refusal_examples = {}
    topology_examples = {}
    counters = Counter()
    root = payment(diagram, diagram.primitive(SEED), (1, 2), ORIGINAL)
    initial = tuple((frozenset((name,)), frozenset((name,))) for name in ORIGINAL)
    seed_rows = (((1, 2), ORIGINAL),)

    def walk(allowed, pieces, rows, multiplicity, mass):
        rank = len(rows)
        live = outside_group.union(*(p[1] for p in pieces))
        missing = diagram.negate(allowed)
        assert missing
        sectors = sector_choices(diagram, missing, b_sectors)
        assert sectors in ((0, 1), (1,))
        all_groups = issue_groups(live)
        active_groups = tuple(
            group for group in all_groups[1:] if diagram.meet(allowed, (OUTSIDE[0], group[0]))
        )
        active = frozenset().union(*active_groups)
        h = len(active)
        assert (h > 0) == (sectors == (0, 1))
        if h + len(OUTSIDE) == len(live):
            parts = frozenset((live,))
        else:
            parts = partition(diagram, allowed, all_groups)
            assert next(part for part in parts if OUTSIDE[0] in part) == outside_group | active
            verify_factors(diagram, missing, live, parts)

        named_types[rank].add(rel.identify(diagram, allowed, live))
        by_rank[rank, sectors].add(multiplicity, mass)
        sizes = tuple(sorted(map(len, parts)))
        orig = tuple(sorted(len(piece[0]) for piece in pieces))
        by_shape[rank][sectors, h, sizes, orig].add(multiplicity, mass)
        if len(parts) > 1:
            topology_examples.setdefault((rank, sectors, h, sizes), rows)
        if rank == depth or sectors == (1,):
            return

        pair_count = comb(h, 2)
        represented = refusals = 0
        for payers, ways in pair_types(active_groups):
            represented += ways
            assert diagram.meet(allowed, payers)
            fresh = new_six(rank)
            new_allowed = payment(diagram, allowed, payers, fresh)
            new_missing = diagram.negate(new_allowed)
            result = sector_choices(diagram, new_missing, b_sectors)
            target_pieces = origin_successor(pieces, payers, fresh)
            next_rows = rows + ((payers, fresh),)
            if rank < 3 or result == (1,):
                local_reversal(diagram, new_missing, missing, payers, fresh)
                counters["reversal_edges"] += 1
            if result == (1,):
                refusals += ways
                classification = (rank + 1, orig, tuple(sorted(len(p[0]) for p in target_pieces)))
                if classification not in refusal_examples:
                    assert diagram.from_all_knots(seed_rows + next_rows) == new_allowed
                    refusal_examples[classification] = next_rows
                    counters["full_tape_reversals"] += 1
            counters["active_role_transitions"] += 1
            walk(new_allowed, target_pieces, next_rows, multiplicity * ways, mass * Fraction(ways, pair_count))
        assert represented == pair_count
        menus[rank][h, refusals, orig].add(multiplicity, mass)

    walk(root, initial, (), 1, Fraction(1))
    for rank in range(1, depth + 1):
        arrivals = sum(value.private_menu_mass for key, value in by_rank.items() if key[0] == rank)
        assert arrivals == by_rank[rank - 1, (0, 1)].private_menu_mass
    return {
        "through_private_H_services": depth,
        "origin_H": ORIGINAL,
        "physical_exterior_B": OUTSIDE,
        "seed_birth": seed_rows[0],
        "literal_checks": counters,
        "diagram_nodes": len(diagram.nodes),
        "prefix_totals": [
            {"rank": rank, "original_H_parities": sectors, **value.data()}
            for (rank, sectors), value in sorted(by_rank.items())
        ],
        "complete_relations_under_increasing_name_matching": [len(level) for level in named_types],
        "whole_parts_and_origins": [
            [
                {"original_H_parities": sectors, "h": h, "part_sizes_including_B": sizes,
                 "original_piece_sizes": orig, **value.data()}
                for (sectors, h, sizes, orig), value in sorted(level.items())
            ] for level in by_shape
        ],
        "active_menus": [
            [
                {"h": h, "h_times_h_minus_one": h * (h - 1), "refusing_unordered_pairs": refusal,
                 "original_piece_sizes": orig, **value.data()}
                for (h, refusal, orig), value in sorted(level.items())
            ] for level in menus
        ],
        "representative_refusals": [
            {"private_rank": rank, "original_piece_sizes_before": before,
             "original_piece_sizes_after": after, "payments_and_issues": rows}
            for (rank, before, after), rows in sorted(refusal_examples.items())
        ],
        "representative_detachments": [
            {"private_rank": rank, "original_H_parities": sectors, "h": h,
             "part_sizes_including_B": sizes, "payments_and_issues": rows}
            for (rank, sectors, h, sizes), rows in sorted(topology_examples.items())
        ],
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, choices=range(1, 6), default=5)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = json.dumps(run(args.depth), indent=2, default=str) + "\n"
    if args.output:
        args.output.write_text(report)
    else:
        print(report, end="")


if __name__ == "__main__":
    main()
