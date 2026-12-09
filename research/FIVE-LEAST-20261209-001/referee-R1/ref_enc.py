"""Referee R1's own SAT encoding: faithful not-all-equal stages on n names whose names 0..4 read one class exactly.

Variables: one per three-name set (written or not) and one per state of the n names with name 0 = 0 (the global flip
pairs every state with one such state); a state variable is true exactly when no written knot is all-equal on it.
Constraints: every three-name set shows each of its three mixed patterns on some state, and its all-equal pattern on some
state exactly when it is not written; on names 0..4 no state shows a missed word, and each allowed word (up to the flip)
shows on some state. Optional: at most K knots (sequential counter); symmetry breaking 'outside' (lex-leader on the
adjacent swaps of names 5..n-1 only; sound because the least labelled stage of each orbit under those swaps satisfies it)
or 'none'. Enumeration blocks each stage's knot vector.

Usage: ref_enc.py CLASS N MODE OUT.jsonl [--maxk K] [--all] [--cap SECONDS] [--solver NAME] [--limit M] [--allused]
(--allused: every name lies in some knot; --stream FILE: append each stage as found, one JSON line each.)
"""
from itertools import combinations, product
import argparse
import json
import time

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver

from ref_common import TEMPLATE


def build(cls, n, mode, maxk=None, allused=False):
    trip = list(combinations(range(n), 3))
    var = {}
    top = 0
    for t in trip:
        top += 1; var[('k', t)] = top
    states = [s for s in product((0, 1), repeat=n) if s[0] == 0]
    for i in range(len(states)):
        top += 1; var[('s', i)] = top
    cnf = []
    # state variable <-> no written knot all-equal on it
    alleq = {t: [] for t in trip}
    pat = {(t, p): [] for t in trip for p in range(3)}
    for i, s in enumerate(states):
        on = []
        for t in trip:
            a, b, c = (s[v] for v in t)
            if a == b == c:
                on.append(t); alleq[t].append(i)
            elif a == b:
                pat[(t, 0)].append(i)   # c is the odd one
            elif a == c:
                pat[(t, 1)].append(i)   # b is the odd one
            else:
                pat[(t, 2)].append(i)   # a is the odd one
        sv = var[('s', i)]
        for t in on:
            cnf.append([-sv, -var[('k', t)]])
        cnf.append([sv] + [var[('k', t)] for t in on])
    for t in trip:
        for p in range(3):
            cnf.append([var[('s', i)] for i in pat[(t, p)]])
        cnf.append([var[('k', t)]] + [var[('s', i)] for i in alleq[t]])
    allowed = TEMPLATE[cls]
    for i, s in enumerate(states):
        if tuple(s[:5]) not in allowed:
            cnf.append([-var[('s', i)]])
    for w in allowed:
        if w[0] == 0:
            cnf.append([var[('s', i)] for i, s in enumerate(states) if tuple(s[:5]) == w])
    if mode in ('outside', 'full'):
        swaps = [(u, u + 1) for u in range(5, n - 1)]
        if mode == 'full':   # also adjacent swaps inside names 0..4 that keep the class's words
            for u in range(4):
                img = frozenset(tuple(w[u + 1] if j == u else w[u] if j == u + 1 else w[j] for j in range(5)) for w in allowed)
                if img == allowed:
                    swaps.append((u, u + 1))
        for u, v in swaps:
            sw = lambda x: v if x == u else (u if x == v else x)
            pos = [(var[('k', t)], var[('k', tuple(sorted(sw(x) for x in t)))]) for t in trip]
            pos = [(p, q) for p, q in pos if p != q]
            top += 1; eq = top
            cnf.append([eq])
            for p, q in pos:
                cnf.append([-eq, -p, q])            # while equal so far: p <= q
                top += 1; nxt = top
                cnf.append([-eq, -p, nxt])          # p = q = 1 keeps equality
                cnf.append([-eq, q, nxt])           # p = q = 0 keeps equality
                eq = nxt
    elif mode != 'none':
        raise ValueError(mode)
    if allused:
        for v in range(n):
            cnf.append([var[('k', t)] for t in trip if v in t])
    if maxk is not None:
        card = CardEnc.atmost(lits=[var[('k', t)] for t in trip], bound=maxk, top_id=top, encoding=EncType.seqcounter)
        cnf.extend(card.clauses); top = max(top, card.nv)
    return cnf, var, trip, top


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cls'); ap.add_argument('n', type=int); ap.add_argument('mode'); ap.add_argument('out')
    ap.add_argument('--maxk', type=int); ap.add_argument('--all', action='store_true')
    ap.add_argument('--cap', type=float, default=1100); ap.add_argument('--solver', default='cadical195')
    ap.add_argument('--limit', type=int, default=10**9); ap.add_argument('--allused', action='store_true'); ap.add_argument('--stream')
    a = ap.parse_args()
    t0 = time.time()
    cnf, var, trip, top = build(a.cls, a.n, a.mode, a.maxk, a.allused)
    enc = time.time() - t0
    found = []
    complete = True
    t1 = time.time()
    with Solver(name=a.solver, bootstrap_with=cnf) as s:
        while True:
            if time.time() - t1 > a.cap:
                complete = False; break
            if not s.solve():
                break
            m = set(l for l in s.get_model() if l > 0)
            st = [t for t in trip if var[('k', t)] in m]
            found.append(st)
            if a.stream:
                with open(a.stream, 'a') as fs:
                    fs.write(json.dumps({'class': a.cls, 'n': a.n, 'stages': [[list(t) for t in st]]}) + '\n')
            if not a.all or len(found) >= a.limit:
                complete = not a.all and False
                break
            s.add_clause([-var[('k', t)] if t in st else var[('k', t)] for t in trip])
    rec = {'class': a.cls, 'n': a.n, 'mode': a.mode, 'maxk': a.maxk, 'allused': a.allused, 'solver': a.solver, 'clauses': len(cnf), 'vars': top,
           'encode_s': round(enc, 2), 'solve_s': round(time.time() - t1, 2), 'all': a.all,
           'complete': complete if a.all else None, 'sat': bool(found), 'count': len(found),
           'stages': [[list(t) for t in st] for st in found]}
    with open(a.out, 'a') as f:
        f.write(json.dumps(rec) + '\n')
    print(json.dumps({k: v for k, v in rec.items() if k != 'stages'}), flush=True)


if __name__ == '__main__':
    main()
