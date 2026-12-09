"""Direction 2 alongside: is the five-name kind held only on a history's first names?

On each of the 16 stored histories (the pinned-parity census's), at reads 400 and 600 (the stage just before that name is
born), every five-name set of the kind lying wholly inside a window of 100 names is read exactly: windows start at names 0,
50, 100, ..., up to the read minus 100 (stride 50, so a set within 50 names of a window edge is seen by the next window).
The reader is the rate study's (sampled states over the whole stage give candidates; every pin with under 16 sampled states is
topped up; each candidate set is graded by SAT), restricted to pins and triples inside the window.
Recorded per history, read and window: the kind sets found, with class and pin.
Run from the repository root:
  .venv/bin/python -B research/LAYER-SCALE-20261209-001/first_names.py HISTORY OUT.json
"""
from itertools import combinations, product
from pathlib import Path
import json
import random
import sys
import time

import numpy as np
from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/FIVE-LEAST-20261209-001'))
import kind_sat as KS   # noqa: E402
import native as N   # noqa: E402

CLASS_WORDS = {c: sorted(KS.allowed_words(c)) for c in ('eq_same', 'eq_opp', 'neq')}


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def read_window(s, names, X, window, rng):
    ix = {v: i for i, v in enumerate(names)}
    W = [v for v in names if v in window]
    wi = [ix[v] for v in W]

    def words(S):
        return sorted(''.join(map(str, w)) for w in product((0, 1), repeat=5)
                      if s.solve(assumptions=[lit(v, b) for v, b in zip(S, w)]))
    found = {}; other = set()
    for ia, ib in combinations(wi, 2):
        for rel in (0, 1):
            R = X[(X[:, ia] ^ X[:, ib]) == rel]
            if len(R) < 16:
                extra = []
                for t_ in range(64):
                    va = t_ % 2
                    ass = [lit(names[ia], va), lit(names[ib], va ^ rel)] + \
                          [lit(v, rng.random() < 0.5) for v in rng.sample(names, 6)]
                    if s.solve(assumptions=ass):
                        m = s.get_model(); extra.append([1 if m[v] > 0 else 0 for v in names])
                    if len(R) + len(extra) >= 16:
                        break
                if extra:
                    R = np.vstack([R, np.array(extra, dtype=np.uint8)]) if len(R) else np.array(extra, dtype=np.uint8)
            if len(R) < 2:
                continue
            D = R[:, wi] ^ R[:, [ia]]
            D = D ^ D[0]
            col = {wi[j]: int.from_bytes(np.packbits(D[:, j]).tobytes(), 'big') for j in range(len(wi))}
            others = [v for v in wi if v not in (ia, ib)]
            by = {}
            for v in others:
                by.setdefault(col[v], []).append(v)
            for x, y in combinations(others, 2):
                for z in by.get(col[x] ^ col[y], ()):
                    if z <= y:
                        continue
                    key = tuple(sorted((ia, ib, x, y, z)))
                    if key in found or (key, ia, ib) in other:
                        continue
                    a, b = names[ia], names[ib]
                    hit = None
                    for first, second in ((a, b), (b, a)):
                        w = words([first, second, names[x], names[y], names[z]])
                        for cls, cw in CLASS_WORDS.items():
                            if w == cw and (cls == 'neq' or first < second):
                                hit = {'set': sorted(names[i] for i in key), 'class': cls, 'pair': [first, second]}
                    if hit:
                        found[key] = hit
                    else:
                        other.add((key, ia, ib))
    return list(found.values())


def main():
    h, outp = sys.argv[1], sys.argv[2]
    st, acc = N.history(h)
    kn_all = st + acc
    res = {'history': h, 'reads': {}}
    t0 = time.time()
    for read in (400, 600):
        cut = next((i for i, k in enumerate(kn_all) if max(k) >= read), None)
        if cut is None:
            res['reads'][read] = 'history too short'; continue
        kn = kn_all[:cut]
        names = sorted({v for k in kn for v in k}); n = max(names) + 1
        s = Cadical195()
        for k in kn:
            s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
        rng = random.Random(read)
        rows = []
        while len(rows) < 1500:
            if s.solve(assumptions=[lit(v, rng.random() < 0.5) for v in rng.sample(names, 8)]):
                m = s.get_model(); rows.append([1 if m[v] > 0 else 0 for v in names])
        X = np.array(rows, dtype=np.uint8)
        res['reads'][read] = {}
        for lo in range(0, read - 99, 50):
            window = set(range(lo, lo + 100))
            ks = read_window(s, names, X, window, rng)
            res['reads'][read][lo] = ks
            print(h, read, lo, len(ks), round(time.time() - t0, 1), flush=True)
        s.delete()
    res['seconds'] = round(time.time() - t0, 1)
    Path(outp).write_text(json.dumps(res) + '\n')


if __name__ == '__main__':
    main()
