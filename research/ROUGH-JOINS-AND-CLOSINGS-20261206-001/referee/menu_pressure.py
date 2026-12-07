"""Independently sum actual successor changes on small unlabelled physical rosters."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "ROUGH-WEAVE-20261206-001/referee"))
from local_check import SEED
from physical_menu import canonical


@cache
def read(rows):
    counts = Counter(x for t in rows for x in t)
    held = Counter(p for t in rows for p in combinations(t, 2))
    singles = {p for p, n in held.items() if n == 1}
    neighbors = {x: set() for x in counts}
    ends = {x: set() for x in counts}
    for a, b in held:
        neighbors[a].add(b)
        neighbors[b].add(a)
        if (a, b) in singles:
            ends[a].add(b)
            ends[b].add(a)
    open_names = {v for v, others in ends.items() if others}
    odd = {x for x in open_names if counts[x] >= 3 and counts[x] % 2 == 1}
    q = open_names - odd
    w = sum(4 if x in odd else 6 if counts[x] == 1 else 5 for x in open_names)
    defect = sum(a in q and b in q for a, b in singles)
    new = max(counts) + 1
    menu = Counter({(*p, new): 1 for p in singles})
    for a, b in sorted(singles):
        for x, left in ((a,b), (b,a)):
            if x not in odd:
                continue
            right, = ends[x] - {left}
            if right not in neighbors[left] and neighbors[left] & neighbors[right] == {x}:
                menu[tuple(sorted((x,left,right)))] += 1
    assert all(m == (1 if new in t else 2) for t, m in menu.items())
    return (len(singles), len(odd), w, defect), menu


def cell(rows):
    (l, odd, w, defect), menu = read(rows)
    sum_w = sum_d = 0
    for t, mult in menu.items():
        (_, _, next_w, next_d), _ = read(tuple(sorted((*rows, t))))
        sum_w += mult * (next_w - w)
        sum_d += mult * (next_d - defect)
    assert sum_w >= 4 * defect
    assert sum_d >= 2 * odd - 7 * defect
    odd_pairs = 2 * odd + defect - l
    assert sum_w >= 4 * (defect + odd_pairs)
    assert sum_d >= 2 * l - 9 * defect
    mass = sum(menu.values())
    assert mass <= 4 * odd + defect
    drift = Fraction(2 * sum_w + sum_d, 2 * mass)
    assert drift >= Fraction(1, 2)
    return menu, drift


def scan(last=10):
    states = {canonical((SEED,))}
    levels = []
    for n in range(1, last+1):
        later = set()
        slots = 0
        minimum = None
        for rows in states:
            menu, drift = cell(rows)
            minimum = drift if minimum is None else min(minimum, drift)
            slots += sum(menu.values())
            if n < last:
                for t in menu:
                    later.add(canonical((*rows, t)))
        levels.append({"knots": n, "physical_classes": len(states), "combined_payer_slots": slots,
                       "minimum_drift_W_plus_D_over_two": str(minimum)})
        states = later
        read.cache_clear()
    return levels


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--through", type=int, default=10)
    print(json.dumps(scan(p.parse_args().through), indent=2))
