"""Direct fixed-law joins, every named qualitative test, and both marked continuations."""

import argparse
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'WHY-EIGHT-20261215-001' / 'checks'))
from start import by_weight, verdict


def seed_join(q, f):
    mask = (1 << q) - 1
    missing = set()
    for word in range(1 << (2*q)):
        a = (word & mask).bit_count()
        b = (word >> q).bit_count()
        if not any(a + shared.bit_count() not in f and b + shared.bit_count() not in f
                   for shared in range(4)):
            missing.add(word)
    return missing


def next_join(h, size, pair, q, f, support_only=False):
    """Check all four true hidden assignments directly at each possible exterior."""
    i, j = pair
    masks = tuple(((v & 1) << i) | ((v >> 1) << j) for v in range(4))
    alive = [b for b in range(size) if b not in pair]
    hole = set()
    for outside in {w & ~masks[3] for w in h}:
        allows = [v for v, mask in enumerate(masks) if (outside | mask) not in h]
        weights = [t for t in range(q+1) if all(t + v.bit_count() in f for v in allows)]
        if not weights:
            continue
        if support_only:
            return True
        old = sum(((outside >> b) & 1) << k for k, b in enumerate(alive))
        hole.update(old | (u << len(alive)) for u in range(1 << q) if u.bit_count() in weights)
    return hole if not support_only else False


def check(q):
    r = q + 2
    f = (0, 2, q, r)
    native = verdict(r, by_weight(r, f))
    assert native['is_knot']
    h = seed_join(q, f)
    size = 2*q
    allbits = (1 << q) - 1
    centers = [0, allbits, allbits << q, (1 << size) - 1]
    assert h == {s ^ (1 << j) for s in centers for j in range(size)}
    pairs = list(combinations(range(size), 2))
    masks = {p: sum(1 << i for i in p) for p in pairs}
    support = {p: {w for w in h if (w ^ mask) in h} for p, mask in masks.items()}
    assert all(support.values())
    true_count = 0
    for p, t in combinations(pairs, 2):
        mask = masks[p] ^ masks[t]
        interference = any((w ^ mask) not in h for w in support[p] & support[t])
        assert interference == bool(set(p) & set(t))
        true_count += interference
    assert all(next_join(h, size, p, q, f, support_only=True) for p in pairs)
    numbers = set()
    for p, mask in masks.items():
        unequal = [w for w in h if ((w >> p[0]) ^ (w >> p[1])) & 1]
        lost = sum((w ^ mask) not in h for w in unequal)
        expected_within = int(p[0] // q == p[1] // q)
        c = (1 << (size-1)) - len(unequal)
        d = Fraction(lost, len(h))
        if expected_within:
            assert c == (1 << (size-1)) - 8 and not d
        else:
            assert c == (1 << (size-1)) - 4*q and d == Fraction(q-1, 2*q)
        numbers.add((expected_within, c, str(d)))
    updates = {}
    for name, marked in [('within', (0, 1)), ('across', (0, q))]:
        later = next_join(h, size, marked, q, f)
        width = size - 2 + q
        choices = {p for p in combinations(range(width), 2)
                   if next_join(later, width, p, q, f, support_only=True)}
        expected = set() if name == 'within' else set(combinations(range(size-2, width), 2))
        assert choices == expected
        updates[name] = dict(missing=len(later), legal_next_pairs=len(choices),
                             next_occurs_and_uses_two_fresh=int(bool(choices)))
    return dict(arity=r, seed_verdict=native, opening_missing=len(h), legal_pairs=len(pairs),
                pair_of_pair_tests=len(pairs)*(len(pairs)-1)//2, positive_interferences=true_count,
                numerical_types=[dict(within=bool(w), C=c, d=d) for w, c, d in sorted(numbers)],
                after_marked_payment=updates)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true', help='the smaller arity only')
    args = parser.parse_args()
    print(json.dumps([check(q) for q in ((6,) if args.pilot else (6, 8))], indent=2))
