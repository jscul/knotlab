"""Exact bounded family census with literal single-omission histories."""

import argparse
import json
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import cached_property
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from math import comb
from pathlib import Path
from sys import stderr


RESEARCH = Path(__file__).resolve().parents[2]
CONSTRUCTION = RESEARCH / "CARRY-CAUSES-20261213-001/replay/fork.py"
SPEC = spec_from_file_location("carry_fork_for_roster", CONSTRUCTION)
FORK = module_from_spec(SPEC)
SPEC.loader.exec_module(FORK)
CHECK = FORK.CHECK
R, ADV = CHECK.R, CHECK.ADV
READER = ADV.READER
DIAGRAM = R.FIRST.DIAGRAM
translate = R.FIRST.POLICY.physical.PHYSICAL.translated


def serial(birth):
    return {"paid": birth.pair, "issued": birth.output}


@dataclass(frozen=True, eq=False)
class Reading:
    names: frozenset
    diagram: object
    missing: int

    @cached_property
    def transpositions(self):
        return tuple(READER.exchange_classes(self.diagram, self.missing, self.names))

    @cached_property
    def count(self):
        return self.diagram.count(self.missing, self.names)

    @cached_property
    def weight_counts(self):
        result = {}
        d = DIAGRAM()
        root = self.diagram.copy_to(self.missing, d)
        for group in self.transpositions:
            result[group] = tuple(d.count(d.both(root, d.weight(group, (k,))), self.names)
                                  for k in range(len(group) + 1))
        return result

    def projected(self, kept):
        return Reading(frozenset(kept), *R.FIRST.project(self.diagram, self.missing, frozenset(kept)))

    def offers(self, pair):
        return set(pair) <= self.names and same_word_except_pair(self.diagram, self.missing, *pair)

    def advance(self, row):
        if not set(row.pair) <= self.names:
            return None
        d = DIAGRAM()
        old = self.diagram.copy_to(self.missing, d)
        result = R.reverse_write(d, old, row.pair, row.output)
        if result == 0:
            return None
        clean = DIAGRAM()
        return Reading((self.names - set(row.pair)) | set(row.output), clean, d.copy_to(result, clean))


def same_word_except_pair(d, root, x, y):
    # Test the two paired input orientations against the exact same other word.
    first = d.fix(root, x, 0)
    second = d.fix(root, x, 1)
    return any(d.both(d.fix(first, y, bit), d.fix(second, y, 1-bit)) for bit in (0, 1))


def joined(parts):
    if len(parts) == 1:
        return parts[0]
    d = DIAGRAM()
    names = frozenset().union(*(part.names for part in parts))
    assert len(names) == sum(len(part.names) for part in parts)
    root = d.all(part.diagram.copy_to(part.missing, d) for part in parts)
    return Reading(names, d, root)


def split(reading):
    d, root, names = reading.diagram, reading.missing, reading.names
    menu = READER.meeting_pairs(d, root, names)
    groups = READER.components(names, menu)
    assert all(len(group) >= 2 for group in groups)
    assert len(menu) == sum(comb(len(group), 2) for group in groups)
    if len(groups) == 1:
        return (reading,)
    parts = tuple(reading.projected(group) for group in groups)
    combined = joined(parts)
    assert combined.missing == d.copy_to(root, combined.diagram)
    return parts


def birth_loss(acting, row, children):
    owner = {name: i for i, part in enumerate(children) for name in part.names}
    return tuple(pair for pair in combinations(sorted(acting.names - set(row.pair)), 2)
                 if owner[pair[0]] != owner[pair[1]])


def same_relation(left, right, mapping):
    d = DIAGRAM()
    return translate(left.diagram, left.missing, mapping, d) == right.diagram.copy_to(right.missing, d)


def group_profile(reading, paid):
    marked = set(paid)
    return {g: (len(g), len(marked.intersection(g)), reading.weight_counts[g])
            for g in reading.transpositions}


def matching(left, paid_left, right, paid_right):
    """Return an exact map of the full relation and the marked pair, if one exists."""
    if len(left.names) != len(right.names) or left.count != right.count:
        return None
    u, v = group_profile(left, paid_left), group_profile(right, paid_right)
    if Counter(u.values()) != Counter(v.values()):
        return None
    left_mark, right_mark = set(paid_left), set(paid_right)
    possible = {group: [other for other, key in v.items() if key == profile] for group, profile in u.items()}
    order = sorted(u, key=lambda group: (len(possible[group]), group))

    def name_order(group, marked):
        return sorted(group, key=lambda n: (n not in marked, n))

    def try_groups(index, used, mapping):
        if index == len(order):
            assert {mapping[n] for n in paid_left} == right_mark
            return mapping if same_relation(left, right, mapping) else None
        group = order[index]
        for other in possible[group]:
            if other not in used:
                local = dict(zip(name_order(group, left_mark), name_order(other, right_mark), strict=True))
                found = try_groups(index+1, used | {other}, mapping | local)
                if found is not None:
                    return found
        return None

    return try_groups(0, set(), {})


@dataclass(frozen=True)
class Candidate:
    number: int
    acting: Reading
    paid: object
    children: tuple
    tail: tuple
    causes: tuple

    def describe(self):
        total = len(self.acting.names) + 4
        issued = set(self.paid.output)
        ends_source = Fraction()
        for part in self.children:
            width = len(part.names)
            touches = comb(width, 2) - comb(len(part.names - issued), 2)
            ends_source += Fraction(2*touches, total*(width-1))
        return {"type": self.number, "first_witness_service": len(self.tail),
                "prepayment_names": sorted(self.acting.names), "paid": self.paid.pair,
                "prepayment_missing_count": self.acting.count,
                "interchangeable_group_sizes_and_marks": sorted(
                    (len(g), len(set(g) & set(self.paid.pair))) for g in self.acting.transpositions),
                "resulting_parts": sorted((sorted(p.names) for p in self.children), key=lambda g: (len(g), g)),
                "first_service_touches_receipt_probability": ends_source,
                "correspondence": [serial(row) for row in self.tail],
                "replacing_witnesses": self.causes}


class Catalogue:
    def __init__(self):
        self.entries = []
        self.buckets = {}

    def add(self, acting, row, children, tail, causes):
        number = len(self.entries)
        item = Candidate(number, acting, row, children, tail, causes)
        self.entries.append(item)
        self.buckets.setdefault((len(acting.names), acting.count), []).append(item)
        return number

    def read(self, acting, row, children, tail, causes, only=None):
        key = (len(acting.names), acting.count)
        for item in self.buckets.get(key, ()):
            if only is not None and item.number != only:
                continue
            if matching(acting, row.pair, item.acting, item.paid.pair) is not None:
                if only is None and item.number and len(tail) < len(item.tail):
                    reconsidered = Candidate(item.number, acting, row, children, tail, causes)
                    self.entries[item.number] = reconsidered
                    bucket = self.buckets[key]
                    bucket[bucket.index(item)] = reconsidered
                return item.number
        return self.add(acting, row, children, tail, causes) if only is None else None


def safe_groups(acting, row):
    used = set(row.pair)
    groups = tuple(tuple(n for n in group if n not in used) for group in acting.transpositions)
    return tuple(group for group in groups if group) + (row.output,)


def orbits(part, groups):
    present_groups = [tuple(n for n in group if n in part.names) for group in groups]
    present_groups = [group for group in present_groups if group]
    assert sum(map(len, present_groups)) == len(part.names)
    for i, first in enumerate(present_groups):
        if len(first) > 1:
            yield first[:2], comb(len(first), 2)
        for second in present_groups[i+1:]:
            yield tuple(sorted((first[0], second[0]))), len(first)*len(second)


class Census:
    def __init__(self, catalogue, candidate, rank, first_new_name, only=None, progress=False):
        self.catalogue = catalogue
        self.root = candidate
        self.rank = rank
        self.first_new_name = first_new_name
        self.only = only
        self.progress = progress
        self.later_control = None
        self.rows = [dict(probability=Fraction(), named_tapes=0, representatives=0,
                          actual_losses=Fraction(), reached_losses=Fraction(), classes=Counter(),
                          first_of_class=Counter(), fresh_mean=Counter(), fresh_distribution=Counter(),
                          causes=Counter()) for _ in range(rank+1)]

    def run(self):
        self.visit(self.root.children, ((0, self.root.acting),), safe_groups(self.root.acting, self.root.paid),
                   (), (), frozenset(), Fraction(1), 1, None, ())
        return self.rows

    def visit(self, factors, omissions, groups, tail, stock, seen, weight, tape_count, lost, causes):
        level = len(tail)
        stats = self.rows[level]
        stats["probability"] += weight
        stats["named_tapes"] += tape_count
        stats["representatives"] += 1
        stats["fresh_distribution"][sum(kind == self.root.number for kind, _ in stock)] += weight
        for kind, _ in stock:
            stats["fresh_mean"][kind] += weight
        if lost is not None:
            stats["actual_losses"] += weight
        if causes:
            stats["reached_losses"] += weight
            stats["causes"][len(causes)] += weight
            if lost is not None and lost >= 0:
                stats["classes"][lost] += weight
                if lost not in seen:
                    stats["first_of_class"][lost] += weight
                    seen |= {lost}
        if level == self.rank:
            return
        total = sum(len(part.names) for part in factors)
        assert total == len(self.root.acting.names) + 4*(level+1)
        assert sum(Fraction(len(part.names), total) for part in factors) == 1
        begin = self.first_new_name + 6*level
        # Keep every initial part. The part containing the paid input determines the weight.
        for i, part in enumerate(factors):
            siblings = factors[:i] + factors[i+1:]
            family_weight = Fraction(2, total*(len(part.names)-1))
            pair_count = 0
            for pair, orbit_size in orbits(part, groups):
                pair_count += orbit_size
                row = R.step(f"family {level+1}", pair, begin)
                after = part.advance(row)
                assert after is not None
                children = split(after)
                losses = birth_loss(part, row, children) if len(children) > 1 else ()
                next_omissions, restored = [], []
                if losses or level+1 < self.rank:
                    for cause, older in omissions:
                        advance = older.advance(row)
                        if advance is None:
                            continue
                        next_omissions.append((cause, advance))
                        watches = tuple(w for w in losses if older.offers(w) and advance.offers(w))
                        if watches:
                            restored.append((cause, len(watches), watches[0]))
                label = -1 if losses else None
                prefix = (*tail, row)
                next_stock = tuple((kind, names) for kind, names in stock if names.isdisjoint(pair))
                if restored:
                    found = self.catalogue.read(part, row, children, prefix, tuple(restored), only=self.only)
                    if found is not None:
                        label = found
                        next_stock += ((found, after.names),)
                    if len(restored) > 1 and self.later_control is None:
                        self.later_control = Candidate(label, part, row, children, prefix, tuple(restored))
                    if level+1 < self.rank:
                        next_omissions.append((level+1, joined(factors)))
                remaining = tuple(tuple(n for n in group if n not in pair) for group in groups)
                self.visit(siblings + children, tuple(next_omissions), tuple(g for g in remaining if g) + (row.output,),
                           prefix, next_stock, seen, weight*orbit_size*family_weight,
                           tape_count*orbit_size, label, restored)
                if self.progress and level == 0:
                    print(f"Finished initial pair {pair} ({orbit_size} named pairs)", file=stderr, flush=True)
            assert pair_count == comb(len(part.names), 2)


def seed():
    base, _, detail = ADV.plan(3)
    actual, _ = ADV.BASE.turn(R.POLICY.seed(), base, ())
    assert len(base) == 35 and len(actual) == 36
    order, pair, table = FORK.root_type(actual, base, detail)
    before = Reading(frozenset(order), *ADV.BASE.FAN.local_factor(actual[-2], order))
    assert before.count == sum(table) == 5640 and pair == base[-1].pair
    after = before.advance(base[-1])
    assert after is not None
    d, h = ADV.BASE.FAN.local_factor(actual[-1], after.names)
    physical = Reading(after.names, d, h)
    assert same_relation(after, physical, {n: n for n in after.names})
    parts = split(after)
    assert sorted((len(part.names), part.count) for part in parts) == [(2, 2), (16, 27900)]
    assert birth_loss(before, base[-1], parts)
    catalogue = Catalogue()
    assert catalogue.add(before, base[-1], parts, (), ()) == 0
    return base, catalogue


def reject_audit(base, record):
    full = base + record.tail
    actual, stop = CHECK.raw_tape(full)
    assert stop is None
    observed = []
    for source, count, watch in record.causes:
        assert count
        skip = "f" if source == 0 else record.tail[source-1].role
        without, stopped = CHECK.raw_tape(full, (skip,))
        assert stopped is None
        verdict = CHECK.raw_comparison((actual, stop), len(full), watch)
        omission = CHECK.raw_comparison((without, stopped), len(full), watch)
        assert verdict["watch_before_after"] == ["written", "refused"]
        assert omission["watch_before_after"] == ["written", "written"]
        observed.append({"source": source, "watch": watch, "actual": verdict, "withheld": omission})
    return observed


def encoded(rows):
    for entry in rows:
        assert entry["probability"] == 1
        assert sum(entry["fresh_distribution"].values()) == 1
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rank", type=int, default=4)
    parser.add_argument("--fresh-rank", type=int, default=0)
    parser.add_argument("--fresh-types", type=int, nargs="+")
    parser.add_argument("--raw", action="store_true")
    parser.add_argument("--progress", action="store_true")
    args = parser.parse_args()
    base, catalogue = seed()
    first_new_name = base[-1].output[-1] + 1
    initial = Census(catalogue, catalogue.entries[0], args.rank, first_new_name, progress=args.progress)
    discovery = encoded(initial.run())
    records = [entry.describe() for entry in catalogue.entries]
    checks, restarted = {}, {}
    chain = initial.later_control.describe() if initial.later_control else None
    if args.raw:
        first_by_width = {}
        for entry in catalogue.entries[1:]:
            first_by_width.setdefault(len(entry.acting.names), entry)
        checks = {entry.number: reject_audit(base, entry) for entry in first_by_width.values()}
        if chain:
            chain["raw_controls"] = reject_audit(base, initial.later_control)
        invalid = R.step("receipt control", base[-1].output[:2], first_new_name)
        _, bad = CHECK.raw_tape(base + (invalid,), ("f",))
        assert bad is not None and bad["status"] == "unavailable" and bad["missing"] == list(invalid.pair)
        checks["using the absent receipt"] = bad
    if args.fresh_rank:
        candidates = catalogue.entries if args.fresh_types is None else [catalogue.entries[i] for i in args.fresh_types]
        for item in candidates:
            if args.progress:
                print(f"Reopening type {item.number} with {len(item.acting.names)} acting names", file=stderr, flush=True)
            resumed = Census(catalogue, item, args.fresh_rank, first_new_name + 6*len(item.tail), only=item.number)
            restarted[item.number] = encoded(resumed.run())
    print(json.dumps({"physical_prefix": [serial(row) for row in base],
                      "candidates": records, "discovery": discovery, "raw_witness_controls": checks,
                      "later_link_control": chain, "fixed_family_restarts": restarted}, indent=2, default=str))


if __name__ == "__main__":
    main()
