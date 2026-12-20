"""Actual-word multiplicities and all one-letter restorations, before the part total."""

import argparse
import json
import resource
import time
from collections import Counter
from itertools import combinations_with_replacement, product
from math import comb, prod


def pay(sizes, rows, a, b):
    """Every row stands for every word with these exact holder weights."""
    rem = list(sizes)
    rem[a] -= 1
    rem[b] -= 1
    updated = set()
    for kept in product(*(range(n+1) for n in rem)):
        counts = list(kept)
        for sign in (0, 1):
            old_payers = ((0, 1), (1, 0)) if sign == 0 else ((0, 0), (1, 1))
            for x, y in old_payers:
                counts[a] += x
                counts[b] += y
                allowed = tuple(counts) in rows
                counts[a] -= x
                counts[b] -= y
                if not allowed:
                    break
            else:
                updated.update(kept + (w,) for w in range(1, 6) if w % 2 == sign)
    return tuple(rem) + (6,), updated


def inspect(sizes, rows):
    """A common remainder for settings 0 and 1 changes just one named letter."""
    signs = sorted({sum(row) % 2 for row in rows})
    strong = []
    active = 0
    weak = 0
    for i, size in enumerate(sizes):
        possible = set()
        for row in rows:
            if row[i] < size and row[:i] + (row[i]+1,) + row[i+1:] in rows:
                possible.add(sum(row) % 2)
        active += size * bool(possible)
        weak += size * (len(possible) == 1)
        strong.append(sorted(possible))
    assert all(tuple(n-x for n, x in zip(sizes, row)) in rows for row in rows)
    nwords = sum(prod(comb(n, x) for n, x in zip(sizes, row)) for row in rows)
    return dict(signs=signs, active=active, weak=weak, words=nwords, remainder_signs=strong)


def choices(sizes):
    for i, j in combinations_with_replacement(range(len(sizes)), 2):
        count = comb(sizes[i], 2) if i == j else sizes[i]*sizes[j]
        if count:
            yield i, j, count


def two_internal(pilot):
    out = {}
    for s in ((2,) if pilot else (2, 3, 4)):
        rows = {(r,x) for r in range(s+1) for x in range(1,6) if x%2 == 0 or 0 < r < s}
        cases = []
        for a,b,w in choices((s,6)):
            live, h = pay((s,6), rows, a,b)
            cases.append(dict(pair=(a,b), multiplicity=w, **inspect(live,h)))
        out[s] = cases
    return out


def depth_four(pilot):
    states = [((), (6,), {(k,) for k in range(1, 6)}, 1)]
    levels = {}
    worst = []
    for step in range(1, (2 if pilot else 4)+1):
        nex = []
        all_rows = Counter()
        for history, sizes, relation, mult in states:
            good = 0
            n = sum(sizes)
            for a,b,w in choices(sizes):
                nn, hh = pay(sizes, relation, a, b)
                record = inspect(nn,hh)
                ok = record['active'] == n+4 and len(record['signs']) == 2
                all_rows['active' if ok else 'discard'] += w*mult
                if ok:
                    assert record['weak'] == 0
                    good += w
                    if step < 4:
                        nex.append((history+((a,b),), nn, hh, mult*w))
            if step == 4:
                worst.append(dict(history=history, parent=list(sizes), protected=good, available=comb(n,2)))
        levels[step] = dict(all_rows)
        states = nex
    return dict(per_level=levels, fourth_draws=worst,
                least_protected=min((row['protected'] for row in worst), default=None))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    start = time.monotonic()
    answer = dict(after_double=two_internal(args.pilot), deeper=depth_four(args.pilot))
    answer.update(seconds=round(time.monotonic()-start,4), peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print(json.dumps(answer, indent=2))
