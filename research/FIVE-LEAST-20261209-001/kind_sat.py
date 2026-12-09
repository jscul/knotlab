"""Exact search: the least faithful stage whose five names S = (0, 1, 2, 3, 4) read the five-name parity kind.

The kind (the pinned-parity census's held-by-the-whole sets): with a, b = 0, 1 and x, y, z = 2, 3, 4, a sign of the pair
(a, b) forces the exclusive-or of x, y, z, every four-name part free. On not-all-equal stages the allowed words are closed
under the global flip, so there are three signed classes (the fourth, a != b forcing x ^ y ^ z = b, is 'neq' with a and b
swapped):
  eq_same  a = b forces x ^ y ^ z = a        (missing: a = b = v and x ^ y ^ z = not v)
  eq_opp   a = b forces x ^ y ^ z = not a    (missing: a = b = v and x ^ y ^ z = v; not-all-equal over a, b, x ^ y ^ z)
  neq      a != b forces x ^ y ^ z = a       (missing: a != b and x ^ y ^ z = not a)
Each misses 8 of the 32 words; every three- and four-name part of S has all its words, so no knot lies inside S.

Encoding (the parity-stage referee's explicit solution set, `PARITY-STAGE-20261208-001/referee-R1/ref.py`, with S widened to
five names): one variable k_T per three-name set and one s_x per state up to the global flip, s_x <-> no written knot is
all-equal on x; faithfulness: every not-all-equal pattern of every T has a state, and the all-equal one unless T is written;
the class: no state with a missing word on S, a state for every allowed word. Exact: a model's k-part is a stage with the
property, and every such stage extends to exactly one model. Lex-leader symmetry breaking: the stage's k vector is no
greater than its image under each adjacent swap of outside names, and of names of S whose swap keeps the class (sound,
since the lex-least stage of each orbit satisfies every clause).
Run from the repository root:
  .venv/bin/python -B research/FIVE-LEAST-20261209-001/kind_sat.py CLASS N OUT.jsonl [--all] [--max-stages M]
      [--cap-seconds S] [--nolex]
(--all enumerates every stage under the symmetry clauses, stopping at M stages or after S seconds of solving, read between
models; --nolex drops the symmetry clauses, for the controls.)
"""
from itertools import combinations, product
from pathlib import Path
import argparse
import json
import sys
import time

import numpy as np

S = (0, 1, 2, 3, 4)
WORDS = [''.join(map(str, w)) for w in product((0, 1), repeat=5)]


def missing_rule(cls):
    if cls == 'eq_same':
        return lambda w: w[0] == w[1] and (w[2] ^ w[3] ^ w[4]) != w[0]
    if cls == 'eq_opp':
        return lambda w: w[0] == w[1] and (w[2] ^ w[3] ^ w[4]) == w[0]
    if cls == 'neq':
        return lambda w: w[0] != w[1] and (w[2] ^ w[3] ^ w[4]) != w[0]
    raise ValueError(cls)


def allowed_words(cls):
    bad = missing_rule(cls)
    return [w for w in WORDS if not bad(tuple(int(c) for c in w))]


def flip(w):
    return ''.join('1' if c == '0' else '0' for c in w)


class Enc:
    def __init__(self, n, allowed, lex=True):
        allowed = set(allowed)
        assert all(flip(w) in allowed for w in allowed), 'class not flip-closed'
        self.n = n
        self.T = list(combinations(range(n), 3))
        top = 0
        self.k = {}
        for t in self.T:
            top += 1; self.k[t] = top
        N = 1 << (n - 1)
        X = np.zeros((N, n), dtype=np.uint8)
        X[:, 1:] = (np.arange(N)[:, None] >> np.arange(n - 1)) & 1
        self.s = list(range(top + 1, top + 1 + N)); top += N
        cl = []
        alleq_of = [[] for _ in range(N)]
        for t in self.T:
            a, b, c = t
            pat = (X[:, a] ^ X[:, b]) * 2 + (X[:, a] ^ X[:, c])
            for p in range(4):
                xs = np.flatnonzero(pat == p).tolist()
                lits = [self.s[i] for i in xs]
                if p == 0:
                    for i in xs:
                        alleq_of[i].append(t)
                    cl.append([self.k[t]] + lits)
                else:
                    cl.append(lits)
        for i in range(N):
            cl.append([self.s[i]] + [self.k[t] for t in alleq_of[i]])
            for t in alleq_of[i]:
                cl.append([-self.s[i], -self.k[t]])
        wordS = [''.join(str(int(v)) for v in row) for row in X[:, list(S)]]
        for i, w in enumerate(wordS):
            if w not in allowed:
                cl.append([-self.s[i]])
        for w in allowed:
            if w[0] == '0':
                cl.append([self.s[i] for i, ww in enumerate(wordS) if ww == w])
        self.gens = []
        if lex:
            self.gens = [(j, j + 1) for j in range(len(S), n - 1)]
            for u, v in zip(S, S[1:]):
                img = {''.join(w[{u: v, v: u}.get(p, p)] for p in range(5)) for w in allowed}
                if img == allowed:
                    self.gens.append((u, v))
            for (u, v) in self.gens:
                sw = lambda x: v if x == u else u if x == v else x
                img = [self.k[tuple(sorted(sw(x) for x in t))] for t in self.T]
                a = [self.k[t] for t in self.T]
                top += 1; e_prev = top
                cl.append([e_prev])
                for ai, bi in zip(a, img):
                    if ai == bi:
                        continue
                    cl.append([-e_prev, -ai, bi])
                    top += 1; e = top
                    cl.append([-e_prev, ai, bi, e])
                    cl.append([-e_prev, -ai, -bi, e])
                    e_prev = e
        self.top = top
        self.clauses = cl

    def stage(self, model):
        m = set(l for l in model if l > 0)
        return [t for t in self.T if self.k[t] in m]


def solutions(n, knots):
    idx = np.arange(1 << n, dtype=np.int64)
    X = ((idx[:, None] >> np.arange(n)) & 1).astype(np.uint8)
    ok = np.ones(len(X), dtype=bool)
    for a, b, c in knots:
        ok &= ~((X[:, a] == X[:, b]) & (X[:, b] == X[:, c]))
    return X[ok]


def projection(sol, names):
    return sorted({''.join(str(int(v)) for v in row) for row in sol[:, list(names)]})


def faithful_brute(n, knots):
    sol = solutions(n, knots)
    if len(sol) == 0:
        return False
    code = sol.astype(np.int64)
    held = {tuple(sorted(t)) for t in knots}
    for t in combinations(range(n), 3):
        w = set((code[:, t[0]] * 4 + code[:, t[1]] * 2 + code[:, t[2]]).tolist())
        if w != set(range(8)) - ({0, 7} if t in held else set()):
            return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cls'); ap.add_argument('n', type=int); ap.add_argument('out')
    ap.add_argument('--solver', default='cadical153')
    ap.add_argument('--all', action='store_true', help='enumerate every stage under the symmetry clauses')
    ap.add_argument('--max-stages', type=int, default=10000); ap.add_argument('--cap-seconds', type=float, default=1800)
    ap.add_argument('--nolex', action='store_true')
    a = ap.parse_args()
    from pysat.solvers import Solver
    allowed = allowed_words(a.cls)
    t0 = time.time()
    e = Enc(a.n, allowed, lex=not a.nolex)
    rec = {'class': a.cls, 'n': a.n, 'solver': a.solver, 'lex': not a.nolex, 'clauses': len(e.clauses), 'vars': e.top,
           'lex_generators': [list(g) for g in e.gens], 'encode_seconds': round(time.time() - t0, 2)}
    stages = []
    t1 = time.time()
    complete = True
    with Solver(name=a.solver, bootstrap_with=e.clauses) as s:
        while s.solve():
            st = e.stage(s.get_model())
            stages.append(st)
            if not a.all:
                complete = False; break
            if len(stages) >= a.max_stages or time.time() - t1 > a.cap_seconds:
                complete = False; break
            s.add_clause([-e.k[t] if t in st else e.k[t] for t in e.T])
    rec['solve_seconds'] = round(time.time() - t1, 2)
    rec['sat'] = bool(stages)
    rec['enumeration_complete'] = complete if a.all else None
    rec['stage_count'] = len(stages)
    rec['stages'] = []
    for st in stages:
        sol = solutions(a.n, st)
        rec['stages'].append({'knots': [list(t) for t in st],
                              'names_used': len({v for t in st for v in t}),
                              'class_ok': projection(sol, S) == sorted(allowed),
                              'brute_faithful': faithful_brute(a.n, st)})
    with open(a.out, 'a') as f:
        f.write(json.dumps(rec) + '\n')
    print(json.dumps({k: v for k, v in rec.items() if k != 'stages'}), [len(x['knots']) for x in rec['stages']], flush=True)


if __name__ == '__main__':
    main()
