"""The bases for the lift: grown stages holding a knot K = (u1, u2, u3) and a name r with every (ui, r) held and r free of K
(the four names miss exactly K's four words). (a) The earliest such prefix of four stored histories (law A seeds 0 and 2;
walk law seeds 1 and 3), grown by the law, so every prefix passed the gate. (b) Three (K, r) drawn with seed 1 from all
valid ones on each history's stage at 300 births (their count recorded). (c) A control on law A seed 0 at 300 births: three
names that are not a knot, each tied to r, with the four names free (all 16 words). Run from the repository root:
  .venv/bin/python -B research/LIFT-KNOT-20261209-001/bases.py OUTDIR
"""
from itertools import product
from pathlib import Path
import gzip
import json
import sys

from pysat.solvers import Cadical195

ROOT = Path(__file__).resolve().parents[2]
H = {'A_s0': 'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s0_b3000.json.gz', 'A_s2': 'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s2_b3000.json.gz',
     'W_s1': 'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s1_b1600.json.gz', 'W_s3': 'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s3_b1600.json.gz'}


def hist(p):
    h = json.loads(gzip.decompress((ROOT / p).read_bytes()))
    return [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]


def finds(kn, limit, control=False):
    nb = {}
    for k in kn:
        for v in k:
            nb.setdefault(v, set()).update(u for u in k if u != v)
    s = Cadical195()
    for k in kn:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    out = []
    triples = kn
    if control:
        from itertools import combinations as C
        have = set(kn)
        triples = [t for v in sorted(nb) for t in (tuple(sorted(x)) for x in C(sorted(nb[v]), 3)) if t not in have][:4000]
    for K in triples:
        for r in sorted((nb[K[0]] & nb[K[1]] & nb[K[2]]) - set(K)):
            S = list(K) + [r]
            miss = [w for w in product((0, 1), repeat=4) if not s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in zip(S, w)])]
            want = [] if control else [(0, 0, 0, 0), (0, 0, 0, 1), (1, 1, 1, 0), (1, 1, 1, 1)]
            if sorted(miss) == want:
                out.append((list(K), r))
                if len(out) >= limit:
                    break
        if len(out) >= limit:
            break
    s.delete()
    return out


def main():
    od = Path(sys.argv[1]); od.mkdir(parents=True, exist_ok=True)
    for tag, p in H.items():
        kn = hist(p)
        for i in range(4, 600):
            f = finds(kn[:i], 1)
            if f:
                (od / f'base_{tag}_earliest.json').write_text(json.dumps({'source': tag, 'prefix': i, 'knots': [list(k) for k in kn[:i]], 'K': f[0][0], 'r': f[0][1]}) + '\n')
                print(tag, 'earliest prefix', i, f[0]); break
        allv = finds(kn[:301], 10 ** 6)
        import random
        for j, (K, r) in enumerate(random.Random(1).sample(allv, min(3, len(allv)))):
            (od / f'base_{tag}_b300_{j}.json').write_text(json.dumps({'source': tag, 'prefix': 301, 'valid_count': len(allv), 'knots': [list(k) for k in kn[:301]], 'K': K, 'r': r}) + '\n')
            print(tag, 'b300', K, r, 'of', len(allv))
        if tag == 'A_s0':
            c = finds(kn[:301], 1, control=True)
            if c:
                (od / 'control_A_s0_b300.json').write_text(json.dumps({'source': tag, 'prefix': 301, 'control': True, 'knots': [list(k) for k in kn[:301]], 'K': c[0][0], 'r': c[0][1]}) + '\n')
                print('control', c[0])


if __name__ == '__main__':
    main()
