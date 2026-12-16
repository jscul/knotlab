#!/usr/bin/env python3
"""Independent exact prices for the registered records on pooled earlier names."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import cached_property, lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, combinations_with_replacement
import json
from math import comb
from pathlib import Path
import sys


PRIOR = Path(__file__).resolve().parents[2] / "FREE-EXPOSURE-20261215-001" / "replay" / "check.py"
SPEC = spec_from_file_location("lost_origins_pullback", PRIOR)
BACK = module_from_spec(SPEC)
sys.modules[SPEC.name] = BACK
SPEC.loader.exec_module(BACK)

PREPARE = ((1, 2), (3, 4), (5, 6))
ORIGINS = ((1, 1), (1, 2), (1, 3), (2, 2), (2, 3), (3, 3))


@lru_cache(maxsize=1024)
def admitted(question, entrance):
    if question is None:
        return False
    union = 0
    signs = []
    for block, even in question:
        assert not block & union
        union |= block
        if not even:
            signs.append(block.bit_count() % 2)
    assert union < 64
    signs += [1] * (6 - union.bit_count())
    if entrance == "all_odd":
        return bool(signs)
    return bool(signs) and (1 << (len(signs) - 1)) > (2 if any(signs) else 1)


def explicit_seed(question, entrance):
    if question is None:
        return False
    scope = 0
    for block, _ in question:
        scope |= block
    products = {}
    for w in range(64):
        row = tuple((w & block).bit_count() % 2 for block, _ in question)
        if any(even and bit for bit, (_, even) in zip(row, question, strict=True)):
            continue
        key = w & ~scope, row
        allowed_missing = w.bit_count() % 2 == 1 if entrance == "all_odd" else w.bit_count() in (2, 4)
        products[key] = products.get(key, True) and allowed_missing
    return any(products.values())


@dataclass(frozen=True)
class Cut:
    entrance: str
    groups: tuple = (tuple(range(1, 7)),)
    tape: tuple = ()

    @cached_property
    def population(self):
        return sum(map(len, self.groups))

    @property
    def next_name(self):
        return 7 + 6 * len(self.tape)

    def offered(self, pair, check=False):
        req = ((BACK.mask(pair), False),)
        for paid, fresh in reversed(self.tape):
            req = BACK.pull(req, paid, fresh)
            if req is None:
                break
        accept = admitted(req, self.entrance)
        if check:
            assert accept == explicit_seed(req, self.entrance)
        return accept

    @cached_property
    def parts(self):
        remaining = [(i, g) for i, g in enumerate(self.groups) if g]
        parts = []
        while remaining:
            (i, anchor), *tail = remaining
            part = [i]
            remaining = []
            for j, g in tail:
                if self.offered((anchor[0], g[0])):
                    part.append(j)
                else:
                    remaining.append((j, g))
            if len(anchor) > 1:
                assert self.offered(anchor[:2])
            parts.append(tuple(part))
        return tuple(parts)

    @cached_property
    def addresses(self):
        return {n: i for i, group in enumerate(self.groups) for n in group}

    @cached_property
    def degrees(self):
        result = {}
        for part in self.parts:
            n = sum(len(self.groups[i]) for i in part)
            assert n > 1
            for i in part:
                result[i] = n - 1
        assert sum(Fraction(sum(len(self.groups[i]) for i in p), self.population) for p in self.parts) == 1
        return result

    def named_rate(self, pair):
        i, j = sorted(self.addresses[n] for n in pair)
        if not any(i in p and j in p for p in self.parts):
            return Fraction()
        return Fraction(2, self.population * self.degrees[i])

    def place(self, first, second):
        a, b = self.groups[first], self.groups[second]
        multiplicity = comb(len(a), 2) if first == second else len(a) * len(b)
        if not multiplicity:
            return (), 0
        pair = a[:2] if first == second else (a[0], b[0])
        return pair, multiplicity

    def spend(self, pair):
        assert len(set(pair)) == 2 and all(n in self.addresses for n in pair)
        fresh = tuple(range(self.next_name, self.next_name + 6))
        new = tuple(tuple(n for n in g if n not in pair) for g in self.groups) + (fresh,)
        return Cut(self.entrance, new, self.tape + ((BACK.mask(pair), BACK.mask(fresh)),))


def preparation(entrance):
    cut = Cut(entrance)
    weights = []
    named = by_origin = Fraction(1)
    for pair in PREPARE:
        group = cut.groups[0]
        single = cut.named_rate(pair)
        pooled = single * comb(len(group), 2)
        assert single
        weights.append((str(single), str(pooled)))
        named *= single
        by_origin *= pooled
        cut = cut.spend(pair)
    for pair in combinations(range(7, 25), 2):
        assert bool(cut.named_rate(pair)) == cut.offered(pair, check=True)
    return cut, dict(preparation_rates=weights, named=str(named), all_original_pairs=str(by_origin),
                     parts=[sum(len(cut.groups[g]) for g in p) for p in cut.parts])


@dataclass(frozen=True)
class Prefix:
    cut: Cut
    mass: Fraction
    slots: int
    named: Fraction
    route: tuple


def preceding_birth_record(start, length):
    before = [Prefix(start, Fraction(1), 1, Fraction(1), ())]
    coverage = []
    reference_types = defaultdict(lambda: [0, 0, Fraction()])
    example = None
    for depth in range(1, length + 1):
        after = []
        refused = 0
        refused_slots = 0
        for p in before:
            choices = ORIGINS if depth == 1 else tuple((i, len(p.cut.groups) - 1) for i in (1, 2, 3))
            for bits in choices:
                pair, n = p.cut.place(*bits)
                if not n:
                    continue
                rate = p.cut.named_rate(pair)
                if not rate:
                    refused += 1
                    refused_slots += p.slots * n
                    continue
                new = p.cut.spend(pair)
                after.append(Prefix(new, p.mass * n * rate, p.slots * n, p.named * rate, p.route + (pair,)))
        old_mass = sum(p.mass for p in before)
        mass = sum((p.mass for p in after), Fraction())
        assert mass <= old_mass
        coverage.append(dict(depth=depth, probability=str(mass), leaves=len(after),
                             named_placements=sum(p.slots for p in after),
                             locally_refused_placements=refused_slots, locally_refused_types=refused,
                             first_departure_mass=str(old_mass - mass), stop_mass="0"))
        before = after
    for p in before:
        pattern = tuple(6 - len(p.cut.groups[i]) for i in (1, 2, 3))
        tally = reference_types[pattern]
        tally[0] += 1
        tally[1] += p.slots
        tally[2] += p.mass
        if pattern == (3, 3, 3) and example is None:
            example = dict(pairs=p.route, named_price=str(p.named), multiplicity=p.slots,
                           contribution=str(p.mass))
    types = [dict(withdrawals=p, leaves=a, named_placements=b, mass=str(c))
             for p, (a, b, c) in sorted(reference_types.items())]
    return dict(steps=coverage, by_true_old_group_counts=types, balanced_example=example)


def canonical(start, counters):
    cut = start
    for (i, j), how_many in zip(ORIGINS, counters, strict=True):
        for _ in range(how_many):
            pair, _ = cut.place(i, j)
            assert pair
            cut = cut.spend(pair)
    return cut


def old_doubles(start, depth):
    zero = (0,) * len(ORIGINS)
    current = {zero: (Fraction(1), 1, 1)}
    rows = []
    for k in range(1, depth + 1):
        following = defaultdict(lambda: [Fraction(), 0, 0])
        refused_types = refused_slots = 0
        for counts, (share, slots, shape) in current.items():
            cut = canonical(start, counts)
            for index, (i, j) in enumerate(ORIGINS):
                pair, copies = cut.place(i, j)
                if not copies:
                    continue
                rate = cut.named_rate(pair)
                if not rate:
                    refused_types += shape
                    refused_slots += slots * copies
                    continue
                next_counts = counts[:index] + (counts[index] + 1,) + counts[index + 1:]
                total = following[next_counts]
                total[0] += share * rate * copies
                total[1] += slots * copies
                total[2] += shape
        incoming = sum(s[0] for s in current.values())
        price = sum((s[0] for s in following.values()), Fraction())
        rows.append(dict(depth=k, probability=str(price), count_states=len(following),
                         named_placements=sum(s[1] for s in following.values()),
                         origin_tapes=sum(s[2] for s in following.values()),
                         locally_refused_types=refused_types, locally_refused_placements=refused_slots,
                         first_departure_mass=str(incoming - price), stop_mass="0"))
        current = following
    return rows


def positive_support_counts(result):
    line = result["preceding_birth"]
    if result["entrance"] == "all_odd":
        assert Fraction(line["steps"][-1]["probability"])
        if len(line["steps"]) == 8:
            assert line["balanced_example"]
    elif len(line["steps"]) == 8:
        assert line["steps"][-1]["probability"] == "0"


def run(pilot):
    results = {}
    for label, price in (("all_odd", Fraction(40, 77)), ("mixed_even", Fraction(704, 1309))):
        state, opening = preparation(label)
        chain = preceding_birth_record(state, 5 if pilot else 8)
        doubles = old_doubles(state, 3 if pilot else 9)
        assert Fraction(doubles[1]["probability"]) == price
        assert Fraction(doubles[-1]["probability"])
        result = dict(entrance=label, opening=opening, preceding_birth=chain, old_doubles=doubles)
        positive_support_counts(result)
        results[label] = result
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
