"""Referee R1, claim 5: exact chance that law A from the single knot (0,1,2) reaches the four-name closure before a
fifth name is born, with this referee's own brute-force gate (all 2^n states), and the count of stalls in the
author's 200 seeds against it.

Law: a uniform distinct held pair; third a uniform present name with chance 9/10, the next fresh name with 1/10;
repeats and refusals spend the draw, so the next accepted birth has chance proportional to (offer chance x accepted).
"""
from fractions import Fraction as F
from itertools import combinations, product
from functools import lru_cache
from pathlib import Path
import json
import math

OUT = Path(__file__).resolve().parents[1] / 'results'
STUDY = Path(__file__).resolve().parents[2]
B_OLD = F(9, 10)


def gate(knots, n):
    states = [x for x in product((0, 1), repeat=n) if all(not (x[a] == x[b] == x[c]) for a, b, c in knots)]
    ks = set(knots)
    for t in combinations(range(n), 3):
        a, b, c = t
        classes = {((x[a] ^ x[b]), (x[a] ^ x[c])) for x in states}
        need = {(0, 1), (1, 0), (1, 1)} | (set() if t in ks else {(0, 0)})
        if not need <= classes:
            return False
    return True


def offers(knots, n):
    pairs = sorted({p for a, b, c in knots for p in ((a, b), (a, c), (b, c))})
    dist = {}
    for p in pairs:
        for z in range(n + 1):
            pz = (B_OLD / n) if z < n else (1 - B_OLD)
            t = tuple(sorted((*p, z)))
            if len(set(t)) < 3 or t in knots:
                continue
            dist[t] = dist.get(t, 0) + F(1, len(pairs)) * pz
    return dist


@lru_cache(maxsize=None)
def reach(knots):
    """Chance of ending stalled before the fifth name, from this stage (knots sorted tuple)."""
    knots = tuple(sorted(knots))
    n = max(max(k) for k in knots) + 1
    if n >= 5:
        return F(0)
    acc = {t: w for t, w in offers(set(knots), n).items() if gate(list(knots) + [t], max(n, t[-1] + 1))}
    if not acc:
        return F(1)
    tot = sum(acc.values())
    return sum(w / tot * reach(tuple(sorted(knots + (t,)))) for t, w in acc.items())


def main():
    p = reach(((0, 1, 2),))
    # the four-name closure is stalled; check that every stall here is that closure
    closure = tuple(sorted(combinations(range(4), 3)))
    stalled_closure = not {t for t in offers(set(closure), 4) if gate(list(closure) + [t], max(4, t[-1] + 1))}
    stall = json.loads((STUDY / 'histories/stall_rate.json').read_text())
    k, m = stall['stalled'], stall['of']
    pf = float(p)
    mean, sd = m * pf, math.sqrt(m * pf * (1 - pf))
    # two-sided binomial tail for k
    pmf = [math.comb(m, i) * pf ** i * (1 - pf) ** (m - i) for i in range(m + 1)]
    tail = sum(x for x in pmf if x <= pmf[k] * (1 + 1e-12))
    res = {'p_stall_before_fifth_name': str(p), 'float': pf, 'closure_stalls': stalled_closure,
           'counted': [k, m], 'expected': mean, 'sd': sd, 'z': (k - mean) / sd, 'two_sided_p': tail}
    (OUT / 'r5_stall.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res))


if __name__ == '__main__':
    main()
