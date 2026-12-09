"""Referee R1: an independent exact reader of the five-name kind under held pins (no import of the study's modules).

Method (written for this check; it shares no code with pin_reader.py / late_read.py):
- stage at N: the knots before the first knot holding name N (names are born in order 0, 1, 2, ...);
- a pool of solutions from Glucose4 with fresh random phases on every call;
- per pin (a, b, rel): pool rows with a ^ b = rel, topped up to >= 48 by phase-randomised solves under the pin;
  d_v = v ^ a; columns normalised so row 0 is zero; an all-zero column is an apparent forced name, equal columns an
  apparent tie. ALL apparent forced names and ties are verified at once by one SAT query on a fresh per-pin solver:
  "with a = 0, b = rel, some apparent relation is violated" (one auxiliary per relation, one disjunction). A model
  is a new row; repeat until UNSAT. Then every apparent weight-1/weight-2 relation holds on every allowed state.
- candidates: triples of distinct free classes whose columns sum to zero, found by a random GF(2) projection of the
  columns to 64 bits (a linear map, so every true triple hashes to a matching triple) and exact comparison;
- each candidate member (x, y, z) is graded by ENUMERATING its five-name words with blocking clauses on the per-pin
  solver (guarded by a fresh activation literal), and classed by the missing words directly, with every 3- and
  4-name part checked free.
Usage (repo root):  .venv/bin/python -B ref_reader.py HISTORY.json.gz OUT.json N[,N...] [SAMPLE_PINS SEED]
(SAMPLE_PINS < 0: every held pin with both names >= -SAMPLE_PINS)
"""
from itertools import combinations, product
import gzip
import json
import random
import sys
import time

import numpy as np
from pysat.solvers import Glucose4


def stage_at(h, N):
    kn = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]
    for i, k in enumerate(kn):
        if k[2] >= N:
            return kn[:i]
    return None


def clauses_of(kn):
    cl = []
    for k in kn:
        cl.append([v + 1 for v in k]); cl.append([-(v + 1) for v in k])
    return cl


def L(v, bit):
    return (v + 1) if bit else -(v + 1)


def missing_class(miss, S):
    """S = (a, b, x, y, z); miss = set of missing 5-bit tuples. Return (class, [first, second]) or None."""
    a, b = S[0], S[1]
    pats = {}
    for w in product((0, 1), repeat=5):
        p = w[2] ^ w[3] ^ w[4]
        if w[0] == w[1] and p != w[0]:
            pats.setdefault(('eq_same', (a, b)), set()).add(w)
        if w[0] == w[1] and p == w[0]:
            pats.setdefault(('eq_opp', (a, b)), set()).add(w)
        if w[0] != w[1] and p != w[0]:
            pats.setdefault(('neq', (a, b)), set()).add(w)
        if w[0] != w[1] and p != w[1]:
            pats.setdefault(('neq', (b, a)), set()).add(w)
    for (c, pr), ws in pats.items():
        if ws == miss:
            if c != 'neq':
                pr = (min(pr), max(pr))
            return c, list(pr)
    return None


def parts_free(allowed):
    """Every 3- and 4-name part of the five has all its words."""
    for k in (3, 4):
        for idx in combinations(range(5), k):
            if len({tuple(w[i] for i in idx) for w in allowed}) != 2 ** k:
                return False
    return True


class RefStage:
    def __init__(self, kn, seed, pool=700):
        self.kn = kn
        self.n = max(max(k) for k in kn) + 1
        self.cl = clauses_of(kn)
        self.rng = random.Random(seed)
        self.s = Glucose4(bootstrap_with=self.cl)
        rows = []
        for _ in range(pool):
            self.randphase(self.s)
            assert self.s.solve()
            rows.append(self.model(self.s))
        self.pool = np.array(rows, dtype=np.uint8)
        self.M = np.random.default_rng(seed).integers(0, 2, size=(4096, 64)).astype(np.float32)
        self.calls = 0

    def randphase(self, s):
        s.set_phases([L(v, self.rng.random() < 0.5) for v in range(self.n)])

    def model(self, s):
        m = s.get_model()
        return (np.array(m[:self.n]) > 0).astype(np.uint8)

    def read(self, a, b, rel):
        R = list(self.pool[(self.pool[:, a] ^ self.pool[:, b]) == rel])
        tries = 0
        while len(R) < 48 and tries < 96:
            tries += 1
            self.randphase(self.s)
            if not self.s.solve(assumptions=[L(a, tries % 2), L(b, (tries % 2) ^ rel)]):
                break
            R.append(self.model(self.s))
        if not R:
            return None
        R = np.array(R, dtype=np.uint8)
        others = np.array([v for v in range(self.n) if v != a and v != b])
        ps = Glucose4(bootstrap_with=self.cl)
        top = [self.n + 1]

        def new():
            top[0] += 1
            return top[0] - 1
        pin = [L(a, 0), L(b, rel)]
        while True:
            D = R[:, others] ^ R[:, [a]]
            D = D ^ D[0]                      # normalise: row 0 zero (constant <=> all zero)
            base = (R[0, others] ^ R[0, a]).astype(np.int64)   # d_v on row 0
            keys = np.packbits(D, axis=0).T.copy()           # one byte-string per column
            groups = {}
            for j in range(len(others)):
                groups.setdefault(keys[j].tobytes(), []).append(j)
            zero = np.zeros(keys.shape[1], dtype=np.uint8).tobytes()
            rels = []   # (kind, ...) apparent relations
            for key, js in groups.items():
                if key == zero:
                    for j in js:
                        rels.append(('f', int(others[j]), int(base[j])))
                elif len(js) > 1:
                    r0 = js[0]
                    for j in js[1:]:
                        rels.append(('t', int(others[r0]), int(others[j]), int(base[r0] ^ base[j])))
            if not rels:
                break
            act = new(); es = []
            for rr in rels:
                e = new(); es.append(e)
                if rr[0] == 'f':          # violation: x_v = 1 - c (a = 0, so d_v = x_v)
                    ps.add_clause([-e, L(rr[1], 1 - rr[2])])
                else:                     # violation: x_u ^ x_v = 1 ^ c
                    u, v, c = rr[1], rr[2], rr[3]
                    if c == 0:   # violation: differ
                        ps.add_clause([-e, u + 1, v + 1]); ps.add_clause([-e, -(u + 1), -(v + 1)])
                    else:        # violation: equal
                        ps.add_clause([-e, u + 1, -(v + 1)]); ps.add_clause([-e, -(u + 1), v + 1])
            ps.add_clause([-act] + es)
            self.calls += 1
            ok = ps.solve(assumptions=pin + [act])
            ps.add_clause([-act])
            if not ok:
                break
            R = np.vstack([R, self.model(ps)[None, :]])
        free = [(js, key) for key, js in groups.items() if key != zero]
        out = {'rows': len(R), 'forced': len(groups.get(zero, [])), 'kinds': [], 'candidates': 0, 'parities': 0}
        if len(free) >= 3:
            m = len(R)
            C = np.array([D[:, js[0]] for js, _ in free], dtype=np.float32)        # F x m
            if m > self.M.shape[0]:
                raise RuntimeError('too many rows')
            P = (C @ self.M[:m]).astype(np.int64) & 1                           # F x 64, GF(2) projection
            h = (P.astype(np.uint64) << np.arange(64, dtype=np.uint64)).sum(axis=1, dtype=np.uint64)
            order = np.argsort(h, kind='stable'); hs = h[order]
            F = len(free)
            for i in range(F):
                tgt = h[i] ^ h[i + 1:]
                lo = np.searchsorted(hs, tgt, 'left'); hi = np.searchsorted(hs, tgt, 'right')
                for jj in np.flatnonzero(hi > lo).tolist():
                    j = i + 1 + jj
                    for p in range(int(lo[jj]), int(hi[jj])):
                        k = int(order[p])
                        if k > j and np.array_equal(C[i].astype(np.uint8) ^ C[j].astype(np.uint8),
                                                    C[k].astype(np.uint8)):
                            out['candidates'] += 1
                            for x, y, z in product(free[i][0], free[j][0], free[k][0]):
                                S = (a, b, int(others[x]), int(others[y]), int(others[z]))
                                allowed = self.enum_words(ps, S, new)
                                if len({w[0] ^ w[2] ^ w[3] ^ w[4] for w in allowed if (w[0] ^ w[1]) == rel}) == 1:
                                    out['parities'] += 1
                                miss = set(product((0, 1), repeat=5)) - allowed
                                cls = missing_class(miss, S)
                                if cls and parts_free(allowed):
                                    out['kinds'].append({'set': sorted(S), 'class': cls[0], 'pair': cls[1]})
        ps.delete()
        return out

    def enum_words(self, ps, S, new):
        act = new()
        got = set()
        while True:
            self.calls += 1
            self.randphase(ps)
            if not ps.solve(assumptions=[act]):
                break
            m = ps.get_model()
            w = tuple(int(m[v] > 0) for v in S)
            got.add(w)
            ps.add_clause([-act] + [-L(v, bit) for v, bit in zip(S, w)])
        ps.add_clause([-act])
        return got


def main():
    path, outp, sizes = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')]
    sample = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    sseed = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    h = json.loads(gzip.decompress(open(path, 'rb').read()))
    res = {'seed': h['seed'], 'arm': h['arm'], 'reads': {}}
    t0 = time.time()
    for N in sizes:
        kn = stage_at(h, N)
        st = RefStage(kn, seed=1000 + N)
        held = sorted({p for k in kn for p in combinations(k, 2)})
        pins = held
        if sample > 0:
            pins = sorted(random.Random(sseed).sample(held, min(sample, len(held))))
        elif sample < 0:   # every held pin with both names >= -sample
            pins = [p for p in held if p[0] >= -sample]
        kinds = {}
        notallowed = 0
        for a, b in pins:
            for rel in (0, 1):
                o = st.read(a, b, rel)
                if o is None:
                    notallowed += 1
                    continue
                for x in o['kinds']:
                    key = tuple(x['set'])
                    assert key not in kinds or kinds[key] == x, (key, kinds[key], x)
                    kinds[key] = x
        res['reads'][N] = {'knots': len(kn), 'names': st.n, 'held': len(held), 'pins_read': len(pins),
                           'pins': [list(p) for p in pins] if sample else None, 'not_allowed': notallowed,
                           'kinds': sorted(kinds.values(), key=lambda x: x['set']), 'calls': st.calls,
                           'seconds': round(time.time() - t0, 1)}
        print(h['seed'], N, 'pins', len(pins), 'kinds', len(kinds), round(time.time() - t0, 1), flush=True)
        st.s.delete()
    json.dump(res, open(outp, 'w'))


if __name__ == '__main__':
    main()
