"""Independent actual-word replay on the small openings and suffixes of leaf D."""

import argparse
import json
import resource
import time
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from math import comb


MIXED_SIX = [tuple(w for w in range(1, 63) if w.bit_count() % 2 == p) for p in (0, 1)]


def parity(x):
    return x.bit_count() % 2


def mix(x, n):
    return 0 < x < (1 << n) - 1


def signatures(words, n, pairs):
    """Companion bits and fresh signs for which *every* old orientation is missing."""
    masks = [(1 << a) | (1 << b) for a, b in pairs]
    deltas = {0}
    for mask in masks:
        deltas.update([d ^ mask for d in deltas])
    spent = {i for pair in pairs for i in pair}
    keep = [i for i in range(n) if i not in spent]
    out = set()
    for w in words:
        if any(w & (1 << a) for a, b in pairs):
            continue
        if all(w ^ delta in words for delta in deltas):
            rem = sum(((w >> i) & 1) << k for k, i in enumerate(keep))
            signs = tuple(1 ^ parity(w & mask) for mask in masks)
            out.add((rem, signs))
    return out


def pay(words, labels, a, b, new):
    i, j = labels.index(a), labels.index(b)
    keep = tuple(t for t in labels if t not in (a, b))
    out = set()
    for rem, (p,) in signatures(words, len(labels), [(i, j)]):
        out.update(rem | (z << len(keep)) for z in MIXED_SIX[p])
    return out, keep + tuple((new, k) for k in range(6))


def pair_classes(labels):
    groups = {}
    for idx, (name, _) in enumerate(labels):
        groups.setdefault(name, []).append(idx)
    for first, second in combinations_with_replacement(groups, 2):
        left, right = groups[first], groups[second]
        if first == second and len(left) < 2:
            continue
        members = list(combinations(left, 2)) if first == second else list(product(left, right))
        yield first + second, members


def parts(words, labels):
    links = {i: set() for i in range(len(labels))}
    for _, members in pair_classes(labels):
        i, j = members[0]
        mask = (1 << i) | (1 << j)
        if any(w ^ mask in words for w in words):
            for i, j in members:
                links[i].add(j)
                links[j].add(i)
    components = {frozenset({i} | s) for i, s in links.items()}
    assert sum(map(len, components)) == len(labels), 'expected complete, disjoint menus'
    return sorted(map(len, components))


def verify_opening():
    seed = {w for w in range(256) if mix(w, 8) and not parity(w)}
    opening, labels = pay(seed, tuple(('O', k) for k in range(8)), ('O', 0), ('O', 1), 'T')
    expected = {w for w in range(4096) if mix(w & 63, 6) and mix(w >> 6, 6) and parity(w)}
    assert opening == expected and parts(opening, labels) == [12]
    crossed = signatures(opening, 12, [(0, 6), (1, 7), (2, 8)])
    predicted = {(r, s) for r in range(64) for s in product(range(2), repeat=3)
                 if mix(r & 7, 3) and mix(r >> 3, 3) and parity(r) == sum(s) % 2}
    assert crossed == predicted
    switch = []
    for total in (0, 1):
        base = {w for w in range(512) if mix(w & 7, 3) and mix(w >> 3, 6) and parity(w) == total}
        for arm, pairs in enumerate(([(0, 1), (2, 3)], [(0, 3), (2, 1)])):
            rows = signatures(base, 9, pairs)
            target = {(r, s) for r in range(32) for s in product(range(2), repeat=2)
                      if mix(r, 5) and s[arm] == 0 and parity(r) ^ s[1-arm] == total}
            assert rows == target
            switch.append(len(rows))
    return dict(seed_missing=len(seed), first_missing=len(opening), three_cross_signatures=len(crossed),
                switch_signatures_by_total_and_arm=switch)


def verify_old_matching():
    even = set(MIXED_SIX[0])
    s = signatures(even, 6, [(0, 1), (2, 3), (4, 5)])
    assert s == {(0, sig) for sig in product(range(2), repeat=3) if sum(sig) == 1}
    start = {a | (b << 6) | (c << 12) for _, sig in s
             for a, b, c in product(*(MIXED_SIX[p] for p in sig))}
    data = []
    for arm, pairs in enumerate(([(0, 1), (6, 12), (7, 13)], [(0, 6), (13, 12), (7, 1)])):
        rows = signatures(start, 18, pairs)
        target = set()
        for a, b, c in product(range(1, 15), repeat=3):
            for x, y, z in product(range(2), repeat=3):
                odd10 = (parity(a) ^ x) if arm == 0 else (parity(c) ^ y)
                odd20 = (parity(b ^ c) ^ y ^ z) if arm == 0 else (parity(a ^ b) ^ x ^ z)
                if odd10 and odd20:
                    target.add((a | (b << 4) | (c << 8), (x, y, z)))
        assert rows == target
        data.append(len(rows))
    raw = [(a, b) for a in range(1, 15) for b in range(1, 63)]
    c = [sum(parity(a ^ b) == k for a, b in raw) for k in (0, 1)]
    d = [c[0]**2 + c[1]**2, 2*c[0]*c[1]]
    return dict(three_doubles_missing=len(start), matched_signatures=data, counts_10=c, counts_20=d,
                fraction_given_one_total=str(Fraction(c[1]*d[1], c[0]*d[0]+c[1]*d[1])))


def verify_suffix(fam, sign, full):
    labels = tuple(('R', k) for k in range(6))
    first, labels = pay(set(MIXED_SIX[sign]), labels, ('R', 0), ('R', 1), 'U')
    pair = (('R', 2), ('U', 0)) if fam == 'F' else (('R', 2), ('R', 3))
    second, labels = pay(first, labels, *pair, 'V')
    if fam == 'F':
        target = {a | (b << 3) | (c << 8) for a, b, c in product(range(8), range(1, 31), range(1, 63))
                  if (sign or mix(a, 3)) and parity(a ^ b ^ c) == sign}
    else:
        target = {a | (b << 2) | (c << 8) for a, b, c in product(range(4), range(1, 63), range(1, 63))
                  if (mix(a, 2) or not (parity(b) and parity(c))) and parity(a ^ b ^ c) == sign}
    assert second == target
    rec = dict(missing=len(second), parts=parts(second, labels))
    if sign == 0 and full:
        ans = {}
        for pair_type, members in pair_classes(labels):
            i, j = members[0]
            third, live = pay(second, labels, labels[i], labels[j], 'W')
            ans[pair_type] = [len(members), parts(third, live)]
        rec['third_by_physical_group_pair'] = ans
        eligible = sum(row[0] for row in ans.values() if row[1] == [2, 16])
        rec['fraction_2_16_given_chosen_part'] = str(Fraction(eligible, comb(14, 2)))
        rec['fraction_2_16_every_competitor'] = str(Fraction(14, 48) * Fraction(eligible, comb(14, 2)))
    return rec


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    started = time.monotonic()
    result = {'opening': verify_opening(), 'F0': verify_suffix('F', 0, not args.pilot)}
    if not args.pilot:
        result['old_matching'] = verify_old_matching()
        for f, p in [('F', 1), ('G', 0), ('G', 1)]:
            result[f + str(p)] = verify_suffix(f, p, True)
    result['wall_seconds'] = round(time.monotonic() - started, 4)
    result['peak_KiB'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps(result, sort_keys=True, indent=2))
