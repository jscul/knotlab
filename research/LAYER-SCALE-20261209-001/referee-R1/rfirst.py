"""Referee R1, Part 4: five-name sets of the kind lying wholly inside 100-name windows, own reader.

Stage: a stored history cut just before the read's name is born (as the study). States are sampled with Glucose 4 under
random assumptions (own sampler, own seed). For each window [lo, lo + 100) and each pair (a, b) of its names with each
relation r: up to 256 sampled states with a xor b = r (topped up by SAT to at least 24 when fewer; a pin with no state
is skipped). Every forced parity {a, x, y, z} of a kind pinned on (a, b) is constant on those states, so the
candidates (x, y, z in the window, the parity constant on the states, found by a linear 64-bit hash of the difference
columns) contain every kind of the window with that pin: sampling adds false candidates, never loses a kind. Each
candidate five-name set is graded once, by its full 32 words on the whole stage (rlib.kind_of: missing words exactly a
pin and a four-name parity through one pinned name), after a sound filter: its five names must have independent
nonzero signatures in the exact unpinned forced space (a kind's four-name parts are free).
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/LAYER-SCALE-20261209-001/referee-R1/rfirst.py HISTORY READ LOS OUT.json
LOS: comma-separated window starts (e.g. 50,100,...,500).
"""
from itertools import combinations
from pathlib import Path
import json
import random
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib as L   # noqa: E402

M64 = (1 << 64) - 1


def rot(a, k):
    return ((a << np.uint64(k)) | (a >> np.uint64(64 - k)))


def col_hash(C):
    """C: rows x cols uint8 (at most 256 rows). Linear (over GF(2)) 64-bit hash of each column."""
    nrow = C.shape[0]
    pad = np.zeros((256, C.shape[1]), dtype=np.uint8)
    pad[:nrow] = C
    P = np.packbits(pad, axis=0)             # 32 bytes x cols
    W = P.reshape(4, 8, -1)
    words = np.zeros((4, C.shape[1]), dtype=np.uint64)
    for j in range(4):
        w = np.zeros(C.shape[1], dtype=np.uint64)
        for b in range(8):
            w = (w << np.uint64(8)) | W[j, b].astype(np.uint64)
        words[j] = w
    return words[0] ^ rot(words[1], 13) ^ rot(words[2], 29) ^ rot(words[3], 47)


def main():
    hist, read, los, outp = sys.argv[1], int(sys.argv[2]), [int(x) for x in sys.argv[3].split(',')], sys.argv[4]
    t0 = time.time()
    width = int(next((a.split('=')[1] for a in sys.argv if a.startswith('--width=')), 100))
    if hist.startswith('rate:'):               # rate:LAW:SEED, regrown and cut at the rate row's read (READ = 150)
        _, law, sd = hist.split(':')
        v = L.rate_rows(law)[int(sd)]['reads'][str(read)]
        kn = L.regrow(law, int(sd), v['births'])
        assert len({u for k in kn for u in k}) == v['names'] and len(kn) == v['knots']
    else:
        kn = L.stored_stage(hist, read)
    names = sorted({v for k in kn for v in k})
    ix = {v: i for i, v in enumerate(names)}
    rng = random.Random(7700 + read)
    rd = L.Reader(kn)
    s = rd.s
    rows = []
    while len(rows) < 2000:
        if s.solve(assumptions=[L.lit(v, rng.random() < 0.5) for v in rng.sample(names, 8)]):
            m = s.get_model()
            rows.append([1 if m[v] > 0 else 0 for v in names])
    X = np.array(rows, dtype=np.uint8)
    U = L.Forced(kn, [], rng, names=names)
    print(hist, read, 'names', len(names), 'knots', len(kn), 'sampled', len(X), 'unpinned forced dim', len(U.F),
          round(time.time() - t0, 1), flush=True)
    graded = {}
    res = {'history': hist, 'read': read, 'names': len(names), 'knots': len(kn), 'windows': {}}
    for lo in los:
        Wn = [v for v in names if lo <= v < lo + width]
        wi = np.array([ix[v] for v in Wn])
        found = {}
        ncand = 0; ngrade = 0
        for a, b in combinations(Wn, 2):
            for rel in (0, 1):
                sel = np.nonzero((X[:, ix[a]] ^ X[:, ix[b]]) == rel)[0]
                R = X[sel[:256]]
                if len(R) < 24:
                    extra = []
                    for t_ in range(200):
                        va = t_ % 2
                        if s.solve(assumptions=[L.lit(a, va), L.lit(b, va ^ rel)] +
                                   [L.lit(v, rng.random() < 0.5) for v in rng.sample(names, 6)]):
                            m = s.get_model(); extra.append([1 if m[v] > 0 else 0 for v in names])
                        if len(R) + len(extra) >= 24:
                            break
                    if extra:
                        R = np.vstack([R, np.array(extra, dtype=np.uint8)]) if len(R) else np.array(extra, dtype=np.uint8)
                if len(R) < 2:
                    continue
                C = R[:, wi] ^ R[0, wi]
                h = col_hash(C)
                ha = h[Wn.index(a)]
                others = [j for j, v in enumerate(Wn) if v not in (a, b)]
                ho = h[others]
                order = np.argsort(ho, kind='stable')
                hs = ho[order]
                # all pairs x < y among others
                I, J = np.triu_indices(len(others), 1)
                target = ha ^ ho[I] ^ ho[J]
                lo_i = np.searchsorted(hs, target, 'left')
                hi_i = np.searchsorted(hs, target, 'right')
                hitp = np.nonzero(hi_i > lo_i)[0]
                for p in hitp:
                    for q in range(lo_i[p], hi_i[p]):
                        k = order[q]
                        if k <= J[p]:
                            continue
                        x, y, z = Wn[others[I[p]]], Wn[others[J[p]]], Wn[others[k]]
                        key = tuple(sorted((a, b, x, y, z)))
                        ncand += 1
                        if key in graded:
                            if graded[key]:
                                found[key] = graded[key]
                            continue
                        # sound filter: independent nonzero unpinned signatures
                        if U.rank_of(key) < 5:
                            graded[key] = None; continue
                        ngrade += 1
                        kd = L.kind_of(key, rd.words(key))
                        graded[key] = {'set': list(key), 'pair': list(kd[0]), 'sign': kd[1], 't': kd[2]} if kd else None
                        if graded[key]:
                            found[key] = graded[key]
        res['windows'][lo] = sorted(found.values(), key=lambda d: d['set'])
        print(hist, read, lo, 'kinds', len(found), 'candidates', ncand, 'graded', ngrade, round(time.time() - t0, 1),
              [d['set'] for d in res['windows'][lo]][:12], flush=True)
        Path(outp).write_text(json.dumps(res) + '\n')
    res['seconds'] = round(time.time() - t0, 1)
    Path(outp).write_text(json.dumps(res) + '\n')


if __name__ == '__main__':
    main()
