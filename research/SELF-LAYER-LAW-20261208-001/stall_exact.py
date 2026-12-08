"""The walk law's exact chance of stalling, by enumerating its first accepted writes with exact fractions.

At a stage the accepted write has law proportional to the raw mass of each admitted offer: a uniform held pair, then the
fresh branch (1 - b) or a walk from a uniform name of the pair with a geometric length (stop chance s each step), whose end
law from v is the row v of s·M·(I − (1 − s)·M)^(−1) for the partner walk M. Faithfulness is checked by brute force on the
stage's names (every written triple admits its six mixed words, every unwritten one all eight), which is what the
archived gate decides. A stage stalls when no offer is admitted. Run from the repository root:
  .venv/bin/python -B research/SELF-LAYER-LAW-20261208-001/stall_exact.py
"""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import json
import sympy

HERE = Path(__file__).resolve().parent


def faithful(knots, n):
    states = [w for w in product((0, 1), repeat=n) if all(not (w[a] == w[b] == w[c]) for a, b, c in knots)]
    ks = set(knots)
    for t in combinations(range(n), 3):
        seen = {tuple(w[i] for i in t) for w in states}
        if len(seen) != (6 if t in ks else 8):
            return False
    return True


def offers(knots, b, s):
    n = max(max(k) for k in knots) + 1
    pairs = sorted({p for k in knots for p in combinations(k, 2)})
    nb = {v: sorted({u for k in knots if v in k for u in k if u != v}) for v in range(n)}
    M = sympy.zeros(n, n)
    for v in range(n):
        for u in nb[v]:
            M[v, u] = sympy.Rational(1, len(nb[v]))
    E = (s * M * (sympy.eye(n) - (1 - s) * M).inv())
    mass = {}
    for p in pairs:
        t = tuple(sorted((*p, n)))
        mass[t] = mass.get(t, 0) + sympy.Rational(1, len(pairs)) * (1 - b)
        for v in p:
            for z in range(n):
                if z in p or E[v, z] == 0:
                    continue
                t = tuple(sorted((*p, z)))
                mass[t] = mass.get(t, 0) + sympy.Rational(1, len(pairs)) * b * sympy.Rational(1, 2) * E[v, z]
    out = {}
    for t, m in mass.items():
        if t in knots:
            continue
        nn = max(n, max(t) + 1)
        if faithful(list(knots) + [t], nn):
            out[t] = m
    return out


def main(b=sympy.Rational(9, 10), s=sympy.Rational(1, 2), depth=4):
    frontier = {((0, 1, 2),): sympy.Integer(1)}
    stalls = []
    for step in range(1, depth + 1):
        nxt = {}
        for stage, pr in frontier.items():
            off = offers(stage, b, s)
            if not off:
                stalls.append((len(stage) - 1, pr))
                continue
            tot = sum(off.values())
            for t, m in off.items():
                key = tuple(sorted(stage + (t,)))
                nxt[key] = nxt.get(key, 0) + pr * m / tot
        frontier = nxt
    total = sympy.nsimplify(sum(p for _, p in stalls))
    return {'b': str(b), 's': str(s), 'stall_chance_within': depth, 'stall': str(sympy.simplify(total)),
            'stall_float': float(total), 'stalls_at_births': sorted({k for k, _ in stalls})}


if __name__ == '__main__':
    res = [main(sympy.Rational(9, 10)), main(sympy.Rational(1, 2))]
    (HERE / 'stall_exact.json').write_text(json.dumps(res, indent=1) + '\n')
    print(res)
