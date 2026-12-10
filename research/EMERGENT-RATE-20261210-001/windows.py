"""How much a fixed set of names hides from its parts as the stage grows, split by the size of the part.

For a set W of m names on a stage, let R_W be the words W takes on the stage's allowed states, and C_k the words on W that
agree with every k-name part's words (each k-name projection of the word is a word of that part). Then
  R_W ⊆ C_5 ⊆ C_4 ⊆ C_3 ⊆ C_2 ⊆ all 2^m words,
and the bits W hides from its pairs, log2|C_2| − log2|R_W| (the emergence measure E of EMERGENCE-BITS-20261021-001), split
exactly into the facts first seen at three names (log2|C_2| − log2|C_3|), at four (log2|C_3| − log2|C_4|), at five
(log2|C_4| − log2|C_5|) and wider (log2|C_5| − log2|R_W|). What pairs see is m − log2|C_2| (forced names and ties). Every
term is a property of W alone, with the rest of the stage hidden (the setting of EMERGENCE-BITS' hidden joints); the whole
stage hides nothing from its three-name parts, so a fixed set is the whole this reads.

A fresh birth leaves the words of old names unchanged and an old write only removes words (the relation study's lemma), so
R_W only shrinks as the history grows and W hides at most m − 1 bits ever. Read on the late-kinds study's stored histories
(law A, the walk law, arm D and the tree start) at 150, 300, 600 and 1,200 names, for W the first 16 names, the 16 names
from name 100, and the 16 names from name 300 (read once they are all born).
Run from the repository root:
  .venv/bin/python -B research/EMERGENT-RATE-20261210-001/windows.py HISTORY.json.gz OUT.json
"""
from itertools import combinations
from math import log2
from pathlib import Path
import gzip
import json
import sys
import time

import numpy as np
from pysat.solvers import Solver

ROOT = Path(__file__).resolve().parents[2]
SIZES = (150, 300, 600, 1200)
WINDOWS = {'first 16': list(range(16)), 'from 100': list(range(100, 116)), 'from 300': list(range(300, 316))}


def prefix(start, acc, N):
    """The longest prefix with at most N names (the stage just before name N + 1 is born), as in the late-kinds reader."""
    seen = {v for k in start for v in k}
    for i, k in enumerate(acc):
        new = seen | set(k)
        if len(new) > N:
            return start + acc[:i], i
        seen = new
    return None, None


def words_on(knots, W):
    """Every word W takes on the allowed states (find one, block it, repeat), as ints with W[j] at bit j."""
    s = Solver(name='cadical153')
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    out = []
    while s.solve():
        m = s.get_model()
        w = [1 if m[v] > 0 else 0 for v in W]
        out.append(sum(b << j for j, b in enumerate(w)))
        s.add_clause([-(v + 1) if b else (v + 1) for v, b in zip(W, w)])
    s.delete()
    return np.array(sorted(out), dtype=np.int64)


def closures(R, m):
    """|C_k| for k = 2..5: the words on m names agreeing with every k-name part of R."""
    allw = np.arange(1 << m, dtype=np.int64)
    bits = [(allw >> j) & 1 for j in range(m)]
    rbits = [(R >> j) & 1 for j in range(m)]
    keep = np.ones(1 << m, dtype=bool)
    sizes = {}
    for k in (2, 3, 4, 5):
        for T in combinations(range(m), k):
            idx_r = sum(rbits[t] << i for i, t in enumerate(T))
            table = np.zeros(1 << k, dtype=bool)
            table[idx_r] = True
            idx = sum(bits[t] << i for i, t in enumerate(T))
            keep &= table[idx]
        sizes[k] = int(keep.sum())
    return sizes


def main():
    hp, outp = sys.argv[1], sys.argv[2]
    h = json.loads(gzip.open(hp).read())
    start = [tuple(sorted(k)) for k in h['start']]
    acc = [tuple(sorted(k)) for k in h['accepted']]
    rec = {'arm': h['arm'], 'seed': h['seed'], 'reads': {}}
    t0 = time.time()
    for N in SIZES:
        kn, births = prefix(start, acc, N)
        if kn is None:
            rec['reads'][str(N)] = None
            continue
        names = {v for k in kn for v in k}
        r = {'births': births, 'knots': len(kn), 'names': len(names), 'windows': {}}
        for name, W in WINDOWS.items():
            if not all(v in names for v in W):
                r['windows'][name] = None
                continue
            m = len(W)
            R = words_on(kn, W)
            c = closures(R, m)
            assert c[5] >= len(R) and c[4] >= c[5] and c[3] >= c[4] and c[2] >= c[3]
            lr = log2(len(R))
            r['windows'][name] = {
                'words': int(len(R)), 'closure_sizes': c,
                'seen_by_pairs': m - log2(c[2]), 'three': log2(c[2]) - log2(c[3]), 'four': log2(c[3]) - log2(c[4]),
                'five': log2(c[4]) - log2(c[5]), 'wider': log2(c[5]) - lr, 'hidden_from_pairs': log2(c[2]) - lr,
                'total': m - lr, 'knots_inside': sum(1 for k in kn if all(v in W for v in k))}
        rec['reads'][str(N)] = r
    rec['seconds'] = round(time.time() - t0, 1)
    Path(outp).write_text(json.dumps(rec) + '\n')
    print(h['arm'], h['seed'], rec['seconds'], flush=True)


if __name__ == '__main__':
    main()
