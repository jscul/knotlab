"""Check the equal-count witness with individual physical draws and the original grouping."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
import sys

from insert import PREVIOUS, RESEARCH, closed_arms, loss, origin, parts, pay, where

sys.path.insert(0, str(RESEARCH / "KEPT-CHANGES-20261214-001/code"))
from law3 import birth, seed_part, six, var_names


def rename(n):
    if n in (19, 20, 25, 26):
        return n + 6 if n <= 20 else n - 6
    if 52 <= n <= 56:
        return n + 24
    if 76 <= n <= 80:
        return n - 24
    return 51 if n == 75 else n


def cohorts(tape):
    state = [seed_part()]
    for i, pair in enumerate(tape, 1):
        owner, = [p for p in state if pair[0] in p.names]
        children = birth(owner, *pair, six(i))
        state = [p for p in state if p is not owner] + list(children)
    names = frozenset(n for p in state for n in p.names)
    issuers = defaultdict(set)
    for x in names:
        issuers[origin(x)].add(x)
    mixed = {frozenset(var_names(v)) for p in state for b in p.blocks for v in b.vars}
    return names, {frozenset(s) for s in issuers.values()}, mixed


def check():
    start, _ = closed_arms("01")
    first, second = ((18, 51), (24, 81)), ((24, 75), (18, 81))
    tapes, groupings = [], []
    prior, = [r for r in json.loads((PREVIOUS / "census/results.json").read_text())["rows"] if r["settings"] == "01"]
    assert [tuple(sorted(p)) for p in prior["preparation"]] == [tuple(sorted((r.x, r.y))) for r in start]
    for a, b in (first, second):
        one = pay(start, a)
        assert len(parts(one)) == 1
        two = pay(one, b)
        z = b[0]
        alt = pay(one, (27, z))
        assert loss(one, two, z) and not loss(one, alt, z)
        tapes.append(two)
        groupings.append(cohorts([*prior["preparation"], a, b]))
    left, right = tapes
    (ln, li, lg), (rn, ri, rg) = groupings
    assert len({rename(n) for n in ln}) == len(ln) == len(rn)
    assert {rename(n) for n in ln} == set(rn)
    lift = lambda collection: {frozenset(rename(n) for n in s) for s in collection}
    assert lift(parts(left)) == set(parts(right)) and lift(li) == ri and lift(lg) == rg
    counts, probabilities = Counter(), [Fraction(), Fraction()]
    examples = {}
    for part in parts(left):
        for p in combinations(sorted(part), 2):
            p2 = tuple(rename(n) for n in p)
            a, b = pay(left, p), pay(right, p2)
            x, y = loss(left, a, p[0]), loss(right, b, p2[0])
            weight = Fraction(2, 64 * (len(part) - 1))
            probabilities[0] += weight * x
            probabilities[1] += weight * y
            counts[(len(part), x, y)] += 1
            if p in ((27, 35), (27, 64)):
                for u, v in combinations(sorted(part.difference(p)), 2):
                    ax = where(a, u) == where(a, v)
                    bx = where(b, rename(u)) == where(b, rename(v))
                    if ax != bx:
                        examples[str(p)] = {"left_watch": [u, v], "right_watch": [rename(u), rename(v)],
                                            "offered_after": [ax, bx]}
                        break
    return {"parts": sorted(map(len, parts(left))), "map_transports_all_groups": True,
            "physical_success_by_part": {str(k): v for k, v in sorted(counts.items())},
            "probabilities": list(map(str, probabilities)), "watches": examples}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
