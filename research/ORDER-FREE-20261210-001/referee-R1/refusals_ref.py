"""Referee R1, own code: regrow one stored history to N names with the archived grower and class every offer the gate
decides, with an exact reader written here (numpy word scan over sampled states, every missing word confirmed by SAT).

For every offer t at the current stage S (S as accepted so far), the stage S + t is read exactly:
  no_state   S + t allows no state
  tie        some pair takes one relation only
  mixed      some three names miss a mixed class (a = b != c, a = c != b, a != b = c)
  order_only none of these, but some unwritten three names miss their one-colour class (count recorded)
  faithful   none of these at all
The gate's verdict is compared with this reading (accepted <=> faithful), and the regrown births with the stored ones.
Usage (repository root):  .venv/bin/python -B referee-R1/refusals_ref.py LAW SEED N OUT.json
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import gzip
import json
import random
import sys
import time

import numpy as np
from pysat.solvers import Solver

ROOT = Path(__file__).resolve().parents[3]
STORED = ROOT / 'research/LATE-KINDS-20261209-001/histories'


def lit(v, val):
    return (v + 1) if val else -(v + 1)


class Reader:
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.tri_cache = {}

    def triples(self, n):
        if n not in self.tri_cache:
            t = np.array(list(combinations(range(n), 3)), dtype=np.int32)
            self.tri_cache = {n: (t[:, 0].copy(), t[:, 1].copy(), t[:, 2].copy())}
        return self.tri_cache[n]

    def solver(self, knots):
        s = Solver(name='cadical153')
        for a, b, c in knots:
            s.add_clause([a + 1, b + 1, c + 1]); s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
        return s

    def model(self, s, n):
        m = s.get_model()
        return np.array([1 if m[v] > 0 else 0 for v in range(n)], dtype=np.uint8)

    def read(self, knots, n, bank, extra_samples=12):
        """Exact reading of the stage `knots` on names 0..n-1. bank: candidate states (rows), filtered here.
        Returns (verdict, implied triples, rows of allowed states)."""
        s = self.solver(knots)
        try:
            if not s.solve():
                return 'no_state', [], None
            rows = [self.model(s, n)]
            for _ in range(extra_samples):
                s.set_phases([lit(v, self.rng.random() < 0.5) for v in range(n)])
                if s.solve():
                    rows.append(self.model(s, n))
            K = np.array(knots, dtype=np.int64)
            if bank is not None and len(bank):
                B = bank
                ok = ~((B[:, K[:, 0]] == B[:, K[:, 1]]) & (B[:, K[:, 1]] == B[:, K[:, 2]])).any(axis=1)
                B = B[ok]
                if len(B):
                    rows.append(B)
            Y = np.vstack([r if r.ndim == 2 else r[None, :] for r in rows])
            # ties: a pair taking one relation in every sampled state, confirmed by SAT
            for x, y in combinations(range(n), 2):
                d = Y[:, x] ^ Y[:, y]
                if d.min() == d.max():
                    other = 1 - int(d[0])
                    if s.solve(assumptions=[lit(x, 0), lit(y, other)]):
                        Y = np.vstack([Y, self.model(s, n)[None, :]])
                    else:
                        return 'tie', [], None
            # three-name words
            pad = (-len(Y)) % 64
            Yp = np.vstack([Y, np.repeat(Y[:1], pad, axis=0)]) if pad else Y
            P = np.ascontiguousarray(np.packbits(Yp.T, axis=1, bitorder='little')).view(np.uint64)   # n x words
            A, Bi, C = self.triples(n)
            miss = np.zeros(len(A), dtype=np.uint8)
            CH = 65536
            for lo in range(0, len(A), CH):
                a, b, c = A[lo:lo + CH], Bi[lo:lo + CH], C[lo:lo + CH]
                pa = P[a]
                dab = pa ^ P[b]
                dac = pa ^ P[c]
                m = np.zeros(len(a), dtype=np.uint8)
                m |= (~((~dab & ~dac).any(axis=1))).astype(np.uint8) << 0
                m |= (~((~dab & dac).any(axis=1))).astype(np.uint8) << 1
                m |= (~((dab & ~dac).any(axis=1))).astype(np.uint8) << 2
                m |= (~((dab & dac).any(axis=1))).astype(np.uint8) << 3
                miss[lo:lo + CH] = m
            held = {tuple(k) for k in knots}
            cand = np.flatnonzero(miss)
            implied, extra_rows = [], []
            mixed_found = False
            for i in cand.tolist():
                t = (int(A[i]), int(Bi[i]), int(C[i]))
                for w in range(4):
                    if not miss[i] >> w & 1:
                        continue
                    if w == 0 and t in held:
                        continue
                    # class w: (a, b, c) relative to a: w=0 (0,0,0), 1 (0,0,1), 2 (0,1,0), 3 (0,1,1)
                    want = (0, (0, 0, 1, 1)[w], (0, 1, 0, 1)[w])
                    # a row found earlier for another candidate may already show it
                    hit = False
                    for r in extra_rows:
                        if (r[t[0]] ^ r[t[1]], r[t[0]] ^ r[t[2]]) == (want[1], want[2]):
                            hit = True
                            break
                    if hit:
                        continue
                    if s.solve(assumptions=[lit(t[0], 0), lit(t[1], want[1]), lit(t[2], want[2])]):
                        extra_rows.append(self.model(s, n))
                    elif w == 0:
                        implied.append(t)
                    else:
                        mixed_found = True
                        break
                if mixed_found:
                    break
            if mixed_found:
                return 'mixed', [], None
            if extra_rows:
                Y = np.vstack([Y] + [r[None, :] for r in extra_rows])
            return ('order_only' if implied else 'faithful'), implied, Y
        finally:
            s.delete()


class Done(Exception):
    pass


def core(knots):
    """The largest self-implying set: remove knots the rest does not imply until none is left to remove."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from bits_ref import redundant
    U = [tuple(k) for k in knots]
    while U:
        r = redundant(U)
        if len(r) == len(U):
            break
        U = r
    return U


def main():
    law, seed, N, outp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    want_core = len(sys.argv) > 5 and sys.argv[5] == 'core'
    cores = []
    if law == 'W':
        sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
        import grow_walk as mod
        mod.STOP[0] = 0.5
    else:
        sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
        import grow_chance as mod
    growth = mod.growth
    start = ((0, 1, 2),)
    R = Reader(seed + 12345)
    cur = [tuple(k) for k in start]
    width = [3]
    bank = [None]
    tally = Counter()
    disagreements = []
    implied_sizes = Counter()
    accepted = []
    t0 = time.time()

    def trace(batch, ok, reason):
        (t,) = batch
        t = tuple(t)
        n_new = max(width[0], t[-1] + 1)
        fresh = t[-1] >= width[0]
        B = bank[0]
        if B is not None and n_new > B.shape[1]:
            # extend the bank's states to the new name exactly: forced when the pair is equal, else uniform
            a, b = t[0], t[1]
            z = np.where(B[:, a] == B[:, b], 1 - B[:, a], np.array([R.rng.random() < 0.5 for _ in range(len(B))], dtype=np.uint8))
            B = np.hstack([B, z.astype(np.uint8)[:, None]])
        verdict, implied, Y = R.read(cur + [t], n_new, B)
        if ok != (verdict == 'faithful'):
            disagreements.append({'offer': t, 'gate': bool(ok), 'reason': reason, 'read': verdict, 'births': len(accepted)})
        if ok:
            accepted.append(list(t))
            cur.append(t)
            width[0] = n_new
            if len(Y) > 384:
                Y = Y[np.array(sorted(R.rng.sample(range(len(Y)), 384)))]
            bank[0] = Y
            if width[0] > N:
                raise Done
            return
        tally['|'.join((reason, 'fresh' if fresh else 'old', verdict))] += 1
        if verdict == 'order_only':
            implied_sizes[len(implied)] += 1
            if want_core:
                C = core(cur + [t] + implied)
                cores.append({'births': len(accepted), 'offer': t, 'implied': implied, 'core_size': len(C),
                              'core_names': len({v for k in C for v in k})})

    try:
        growth.generate(start, 'pair', 1, 0.9, seed, 10 ** 5, trace=trace)
    except Done:
        pass
    stored = json.loads(gzip.decompress((STORED / f'{law}_{seed}.json.gz').read_bytes()))['accepted']
    acc = accepted[:-1]
    out = {'law': law, 'seed': seed, 'N': N, 'births': len(acc), 'same_as_stored': stored[:len(acc)] == acc,
           'tally': dict(sorted(tally.items())), 'implied_per_order_only': dict(sorted(implied_sizes.items())),
           'gate_vs_reader_disagreements': disagreements, 'seconds': round(time.time() - t0, 1)}
    if want_core:
        out['blocked_for_ever'] = sum(1 for c in cores if c['core_size'])
        out['core_sizes'] = sorted(c['core_size'] for c in cores if c['core_size'])
        out['cores'] = cores
    Path(outp).write_text(json.dumps(out) + '\n')
    print(json.dumps(out))


if __name__ == '__main__':
    main()
