"""Exact local prices and full-turnover weights for the proposed missing factors."""

import argparse
import json
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import cached_property
from itertools import combinations, combinations_with_replacement
from math import comb, factorial


@dataclass(frozen=True)
class Factor:
    old: int
    issues: int
    missing: frozenset

    @cached_property
    def sizes(self):
        return (1,) * self.old + (6,) * self.issues

    def admits_flips(self, *masks):
        return any(all(word ^ mask in self.missing for mask in masks) for word in self.missing)

    @cached_property
    def offered(self):
        return {(i, j): self.admits_flips((1 << i) ^ (1 << j))
                for i in range(len(self.sizes)) for j in range(len(self.sizes))}

    @cached_property
    def degrees(self):
        return tuple(sum(size - (i == j) for j, size in enumerate(self.sizes) if self.offered[i, j])
                     for i in range(len(self.sizes)))

    def host_degree(self, i, j):
        """Possible partners of a single slot of the new six after the specified draw."""
        result = 5
        x, y = 1 << i, 1 << j
        for k, size in enumerate(self.sizes):
            remaining = size - (k == i) - (k == j)
            if remaining and self.admits_flips(x ^ y, x ^ (1 << k), y ^ (1 << k)):
                result += remaining
        return result

    def score(self):
        """Factor contribution when the common global 30/[N(N+4)] is removed."""
        result = Fraction()
        total = Fraction()
        for i, j in combinations_with_replacement(range(len(self.sizes)), 2):
            ways = comb(self.sizes[i], 2) if i == j else self.sizes[i] * self.sizes[j]
            if not ways or not self.offered[i, j]:
                continue
            assert self.degrees[i] == self.degrees[j] > 0
            price = Fraction(2 * ways, self.degrees[i])
            result += price / self.host_degree(i, j)
            total += price
        assert total == sum(self.sizes)
        return result

    def pay_old(self, i, j):
        assert i < j < self.old and self.offered[i, j]
        width = self.old + self.issues
        remaining = [k for k in range(width) if k not in (i, j)]
        fresh_bit = 1 << len(remaining)
        next_missing = set()
        for reduced in range(fresh_bit):
            old_base = sum(((reduced >> b) & 1) << k for b, k in enumerate(remaining))
            if (old_base ^ (1 << i)) in self.missing and (old_base ^ (1 << j)) in self.missing:
                next_missing.add(reduced)
            if old_base in self.missing and (old_base ^ (1 << i) ^ (1 << j)) in self.missing:
                next_missing.add(reduced | fresh_bit)
        assert next_missing
        return Factor(self.old - 2, self.issues + 1, frozenset(next_missing))


def opening(size, triples, parity):
    rows = frozenset(word for word in range(1 << size) if word.bit_count() % 2 == parity
                     and all(((word >> (3 * j)) & 7) not in (0, 7) for j in range(triples)))
    return Factor(size, 0, rows)


SPECS = {
    'free6_odd': (6, 0, 1), 'one_triple6_even': (6, 1, 0),
    **{f'{kind}8_{colour}': (8, groups, parity)
       for kind, groups in [('free', 0), ('one_triple', 1), ('two_triples', 2)]
       for colour, parity in [('even', 0), ('odd', 1)]},
}

COMPARISONS = {
    'six_plus_eight': {
        'A': ('free6_odd', 'two_triples8_odd'),
        'B': ('one_triple6_even', 'one_triple8_even'),
    },
    'eight_plus_eight': {
        'A': ('free8_odd', 'two_triples8_odd'),
        'B': ('one_triple8_even', 'one_triple8_even'),
    },
}


def run_one(spec, depth):
    first = opening(*spec)
    stages = [{first: Fraction(1)}]
    for _ in range(min(first.old // 2, depth)):
        next_states = defaultdict(Fraction)
        for state, mass in stages[-1].items():
            for i, j in combinations(range(state.old), 2):
                if state.offered[i, j]:
                    assert state.degrees[i] == state.degrees[j] > 0
                    next_states[state.pay_old(i, j)] += mass * Fraction(2, state.degrees[i])
        stages.append(next_states)
    result = {'initial_names': first.old, 'missing_words': len(first.missing),
              'immediate_score': str(first.score()), 'states_by_depth': [len(st) for st in stages]}
    for st in stages:
        assert all(all(deg > 0 for deg in f.degrees) for f in st)
    if depth >= first.old // 2:
        terminal = stages[-1]
        total_weight = sum(terminal.values())
        assert total_weight > 0
        result['completion_weight'] = str(total_weight)
        result['interleaving_factor'] = str(total_weight / factorial(first.old // 2))
        result['mean_terminal_score'] = str(sum(p * f.score() for f, p in terminal.items()) / total_weight)
    return result


def report(depth):
    factors = {name: run_one(spec, depth) for name, spec in SPECS.items()}
    comparisons = {}
    for comparison, sides in COMPARISONS.items():
        totals = {}
        for side, names in sides.items():
            left, right = (factors[name] for name in names)
            fields = {'immediate_special_score': str(Fraction(left['immediate_score']) + Fraction(right['immediate_score']))}
            if 'interleaving_factor' in right and 'interleaving_factor' in left:
                fields['special_interleaving_factor'] = str(Fraction(left['interleaving_factor']) * Fraction(right['interleaving_factor']))
                fields['mean_terminal_special_score'] = str(Fraction(left['mean_terminal_score']) + Fraction(right['mean_terminal_score']))
            totals[side] = fields
        difference = {k: str(Fraction(v) - Fraction(totals['B'][k])) for k, v in totals['A'].items()}
        comparisons[comparison] = {'by_opening': totals, 'A_minus_B': difference}
    return {'factors': factors, 'comparisons': comparisons}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--depth', type=int, default=4)
    arguments = parser.parse_args()
    print(json.dumps(report(arguments.depth), indent=2))
