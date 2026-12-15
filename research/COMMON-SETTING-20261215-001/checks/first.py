"""Check the seed, then use literal allowed-word joins as a small independent control."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'WHY-EIGHT-20261215-001'/'checks'))
from start import verdict, by_weight


def allowed(word):
    return sum(word) % 2 == 1 or len(set(word)) == 1


def missing(left, right):
    return not any(allowed(left+t) and allowed(t+right) for t in product((0, 1), repeat=2))


def first_step():
    bits = list(product((0, 1), repeat=6))
    h = set()
    for u, v in product(bits, repeat=2):
        absent = missing(u, v)
        assert absent == (len(set(u)) == len(set(v)) == 2 and (sum(u)+sum(v)) % 2 == 1)
        if absent:
            h.add(u+v)
    by_word = Counter()
    pairs = {}
    for i, j in combinations(range(12), 2):
        k = 0
        exits = set()
        for x in h:
            if x[i] != x[j]:
                k += 1
                y = list(x)
                y[i], y[j] = y[j], y[i]
                if tuple(y) not in h:
                    exits.add(x)
                    by_word[x] += 1
        pairs[i,j] = k, exits
    counts = Counter((2**11-k,len(exits)) for k,exits in pairs.values())
    assert len(h) == 1920 and counts == {(1056,0):30, (1088,60):36}
    assert set(by_word) == {x for x in h if sum(x[:6]) in (1,5) or sum(x[6:]) in (1,5)}
    assert len(by_word) == 720
    for k, exits in pairs.values():
        if exits:
            assert exits <= set(by_word)
            values = (Fraction(len(exits),len(h)),
                      Fraction(2*len(exits),len(h)+len(by_word)),
                      Fraction(len(exits),2*len(by_word)))
            assert values == (Fraction(1,32),Fraction(1,22),Fraction(1,24))
    return dict(missing=len(h),some_loss=len(by_word),
                count_losses_multiplicity=[(c,l,n) for (c,l),n in sorted(counts.items())],
                crossing=[str(t) for t in values])


def main():
    seed = verdict(8,by_weight(8,[2,4,6]))
    negative = verdict(8,by_weight(8,[1,2,4,6]))
    assert seed['is_knot'] and not negative['is_knot']
    print(json.dumps(dict(seed=seed,adjacent_missing=negative,first=first_step()),indent=2))


if __name__ == '__main__':
    main()
