"""Backwards projection check for the five-birth comparison on two fresh sixes."""

import argparse
from collections import Counter
from functools import cache
from itertools import product
import json
from math import comb

# Number of ones in retained G4, U4, V6, A6, F'6, G'6 respectively.
# An input context is a set of permitted parities of F,G on the missing list.
# Two old completions must BOTH work, for each of the five writes.
def pairs(weight):
    return ((0, 0), (1, 1)) if weight % 2 else ((0, 1), (1, 0))


@cache
def old_context(cross, g4, r4, u, v):
    if not 0 < u < 6:
        return None
    needed = set()
    for (x, y), (z, w) in product(pairs(u), pairs(v)):
        f0, g0 = ((x + z, y + w) if cross else (x + y, z + w))
        f, g = f0 + r4, g0 + g4
        if f in (0, 6) or g in (0, 6):
            return None
        needed.add((f % 2, g % 2))
    return frozenset(needed)


def required(cross, g4, u4, v, a, f, g):
    # Reverse the last three writes, keeping all possible hidden names.
    if any(t in (0, 6) for t in (v, a, f, g)):
        return None
    needed = set()
    for (x, u0), (y, u1), (z, w) in product(pairs(a), pairs(f), pairs(g)):
        old = old_context(cross, g4, x + y + z + w, u4 + u0 + u1, v)
        if old is None:
            return None
        needed.update(old)
    return frozenset(needed)


def predicted(cross, g4, u4, v, a, f, g):
    if u4 in (0, 4) or any(t in (0, 6) for t in (v, a, f, g)):
        return None
    if cross:
        if g4 in (0, 4) or g % 2:
            return None
        total = (g4 + u4 + v + a + f + g + 1) % 2
        return frozenset(((0, total), (1, 1 - total)))
    pf = (u4 + a + f + g) % 2
    pg = (g4 + 1 + v) % 2
    if (g4 in (0, 4) and v % 2) or (not pf and g % 2):
        return None
    return frozenset(((pf, pg),))


def test(pilot):
    cases = [frozenset((x,)) for x in product(range(2), repeat=2)]
    cases += [frozenset(((0, t), (1, 1 - t))) for t in range(2)]
    shape = (4, 4, 6, 6, 6, 6)
    result = {}
    for cross in (False, True):
        rows, words = 0, 0
        outcomes = {key: Counter() for key in cases}
        matched = {key: set() for key in cases}
        for weights in product(*(range(n + 1) for n in shape)):
            if pilot and weights[:2] != (2, 2):
                continue
            rows += 1
            count = 1
            for n, w in zip(shape, weights):
                count *= comb(n, w)
            words += count
            need = required(cross, *weights)
            assert need == predicted(cross, *weights), (cross, weights, need)
            if need:
                for key in cases:
                    if need <= key:
                        p, q = (w % 2 for w in weights[-2:])
                        outcomes[key][str(p) + str(q)] += count
                        matched[key].add((*weights[:4], p, q))
        table = {}
        for key in cases:
            exists = any((*other, 1 - p, 1 - q) in matched[key]
                         for *other, p, q in matched[key])
            if not pilot:
                assert exists == (not cross and any(p for p, q in key))
                assert bool(outcomes[key]) == (not cross or len(key) == 2)
                if outcomes[key]:
                    assert any(k[0] == "1" for k in outcomes[key])
            table[str(sorted(key))] = dict(missing_by_output_parities=outcomes[key],
                                          can_meet=exists)
        if not pilot:
            assert rows == 60025 and words == 2 ** 32
        result["cross" if cross else "within"] = dict(weight_vectors=rows,
                                                       represented_words=words, cases=table)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(test(parser.parse_args().pilot), sort_keys=True, indent=2))
