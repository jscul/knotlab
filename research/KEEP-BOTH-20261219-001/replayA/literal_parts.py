"""A named literal replay with verified products of independent factors."""

import sys
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from math import comb, prod
from pathlib import Path


PREVIOUS = Path(__file__).resolve().parents[2] / "PRODUCT-REUSE-20261219-001"
sys.path.insert(0, str(PREVIOUS / "separate_checks"))
from literal import (
    State, check_twelve, count, fixed_word, named_price, parity_counts, parts,
    project_counts, resources, witness, words,
)
from replay import trim_caches


@dataclass(frozen=True)
class Factor:
    root: int
    names: frozenset
    words: int
    even_odd: tuple

    @classmethod
    def found(cls, root):
        names = frozenset(words.labels(root))
        even_odd = parity_counts(root)
        assert len(names) >= 2 and sum(n > 0 for n in even_odd) == 1
        return cls(root, names, sum(even_odd), even_odd)


def split_root(root):
    """Check factorization by counting the actual existential projections."""
    blocks = parts(root)
    if len(blocks) == 1:
        component = Factor.found(root)
        adj = words.menu(root)[0]
        assert all(mask.bit_count() == len(component.names)-1 for mask in adj.values())
        return (component,)
    representative = witness(root)
    live = set(words.labels(root))
    separated = []
    for block in blocks:
        outside = tuple((name, name in representative) for name in live - block)
        frozen = Factor.found(fixed_word(root, outside))
        assert frozen.names == block
        assert frozen.even_odd == project_counts(root, block)
        adj = words.menu(frozen.root)[0]
        assert all(mask.bit_count() == len(block)-1 for mask in adj.values())
        separated.append(frozen)
    assert prod(f.words for f in separated) == count(root)
    return tuple(separated)


@dataclass
class StateParts:
    factors: tuple
    fresh: int

    def copy(self):
        return StateParts(self.factors, self.fresh)

    def live(self):
        return set().union(*(f.names for f in self.factors))

    def missing(self):
        return prod(f.words for f in self.factors)

    def at(self, name):
        return next(factor for factor in self.factors if name in factor.names)

    def birth(self, pair, steps, stage):
        assert len(set(pair)) == 2
        left, right = [self.at(name) for name in pair]
        eligible = sum(len(f.names) for f in self.factors)
        pairs = sum(comb(len(f.names), 2) for f in self.factors)
        degrees = [len(f.names)-1 for f in (left, right)]
        result = words.pay(left.root, *pair, self.fresh) if left is right else 0
        assert bool(result) == (left is right)
        issued = tuple(range(self.fresh, self.fresh+6)) if result else ()
        price = sum(Fraction(1, d) for d in degrees)/eligible if result else Fraction(0)
        steps.append({"stage": stage, "pair": pair, "issued": issued, "eligible": eligible,
                      "pairs": pairs, "degrees": degrees, "price": str(price)})
        if result:
            assert set(words.labels(result)) == (left.names - set(pair)).union(issued)
            updated = split_root(result)
            self.factors = tuple(f for f in self.factors if f is not left) + updated
            self.fresh += 6
        trim_caches()
        return issued


def require(state, pair, steps, stage):
    issue = state.birth(pair, steps, stage)
    if not issue:
        raise AssertionError(f"Required payment refused: {steps[-1]}")
    return issue


def ledger(state):
    records = sorted(state.factors, key=lambda f: min(f.names))
    return {
        "eligible": sum(len(f.names) for f in records),
        "offered_pairs": sum(comb(len(f.names), 2) for f in records),
        "missing": state.missing(),
        "parts": [{"names": sorted(f.names), "even_odd": f.even_odd} for f in records],
    }


def project(state, groups):
    """Find and count the actual support on the given named groups."""
    nw = len(groups)
    total = 1 << nw
    keep = (1 << total) - 1
    zero_patterns = [sum(1 << rank for rank in range(total) if not (rank >> i & 1))
                     for i in range(nw)]
    slots = {name: i for i, group in enumerate(groups) for name in group}
    assert len(slots) == sum(map(len, groups))
    assert set(slots) <= state.live()
    support = {0}
    words_count = 1
    for factor in state.factors:
        retained = factor.names.intersection(slots)
        if not retained:
            continue

        @cache
        def parity_table(root):
            if root < 2:
                return root
            name, zero, one = words.nodes[root]
            low, high = parity_table(zero), parity_table(one)
            if name not in slots:
                return low | high
            i = slots[name]
            shift = 1 << i
            mask = zero_patterns[i]
            changed = ((high & mask) << shift) | ((high & (keep ^ mask)) >> shift)
            return low | changed

        attainable = tuple(words.positions(parity_table(factor.root)))
        support = {a ^ b for a in support for b in attainable}
        words_count *= sum(project_counts(factor.root, retained))
        parity_table.cache_clear()
    return support, words_count


def seed_check_and_state():
    root = words.seed()
    trace = []
    exact = State(root, 9)
    require(exact, (1, 2), trace, "seed")
    verified = check_twelve(exact.root)
    return StateParts((Factor.found(root),), 9), verified
