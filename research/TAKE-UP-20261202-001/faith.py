"""faith.py: is the substitution tower's stage S_h faithful as a whole?  TAKE-UP-20261202-001.

By the taking-up rule's closure lemma (proof.md), every pair order of a faithful, pair-connected stage is legal under
the taking-up rule; so "S_h faithful for every h" is the prediction behind "the taking-up rule reaches every height".
proof.md proves it from S_1 and S_2 being faithful.  This script checks the two finite inputs again with the exact
reader and the registered gate, and checks S_3 and S_4 directly as tests of the proof's prediction: S_4 has 2,401 laws
on 243 distinctions, so every pair and all 2,362,041 triples are read (words seen on sampled states, every unseen word
decided by SAT).
Usage: faith.py H [SAMPLES]"""
import sys, json, itertools, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
_argv = sys.argv[:]
import takeup as tk
import tower
sys.argv = _argv


def triples_by_first(V):
    """all triples a < b < c, in chunks by a"""
    for a in range(V - 2):
        bc = np.array(list(itertools.combinations(range(a + 1, V), 2)), dtype=np.int32)
        yield np.column_stack([np.full(len(bc), a, dtype=np.int32), bc])


def read_whole(h, samples):
    laws, n = tower.stage(h)
    t0 = time.time()
    R = tk.Reader(n, laws, samples=samples, seed=h)
    pm = R.pair_missing()
    free = np.ones((n, n), dtype=bool)
    for (a, b) in pm:
        free[a, b] = free[b, a] = False
    ks = {tuple(sorted(l)) for l in laws}
    extra = {}; knot_words = {}; checked = 0
    for T in triples_by_first(n):
        keep = free[T[:, 0], T[:, 1]] & free[T[:, 0], T[:, 2]] & free[T[:, 1], T[:, 2]]
        T = T[keep]; checked += len(T)
        for w in range(4):
            seen = (R.bits[w & 1][T[:, 0]] & R.bits[(w >> 1) & 1][T[:, 1]] & R.bits[(w >> 2) & 1][T[:, 2]]).any(axis=1)
            for i in np.nonzero(~seen)[0]:
                t = tuple(int(x) for x in T[i])
                if not R.sat(t, w):
                    (knot_words if t in ks else extra).setdefault(t, []).extend([w, 7 - w])
    out = {'height': h, 'laws': len(laws), 'distinctions': n, 'samples': samples,
           'pairs missing a word': len(pm), 'triples read (all pairs free)': checked,
           'triples in all': n * (n - 1) * (n - 2) // 6,
           'knots missing exactly 000 and 111': sum(sorted(v) == [0, 7] for v in knot_words.values()),
           'extra three-place bonds': len(extra), 'SAT calls': R.calls,
           'faithful (exact reader)': not pm and not extra and len(knot_words) == len(laws)
           and all(sorted(v) == [0, 7] for v in knot_words.values()),
           'seconds': round(time.time() - t0, 1)}
    if h <= 3:
        t1 = time.time()
        out['faithful (registered gate)'] = tk.registered(n, laws)
        out['registered seconds'] = round(time.time() - t1, 1)
    order, connected = tower.pair_order(laws)
    out['pair-connected'] = connected
    return out


if __name__ == '__main__':
    h = int(sys.argv[1]); samples = int(sys.argv[2]) if len(sys.argv) > 2 else 512
    out = read_whole(h, samples)
    print(json.dumps(out), flush=True)
    json.dump(out, open(HERE / f'out/faith_h{h}.json', 'w'), indent=1)
