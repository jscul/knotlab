"""Referee: the writes at which a set's words stop, by a forward pass (not the authors' bisection).

Every word W takes at N0 names gets a full witness state. The knots from N0 to N1 are added in birth order. A knot with a
name not yet born extends every witness (the new name is set so the knot's names are not all equal), so it never stops a
word: the newborn lemma, shown by construction. At an old write, a witness that ties the write's three names is first
repaired by flipping one of those names outside W when every knot on that name still holds; failing that, a SAT call
under the word's literals decides. A word with no state left stops at that write.
Usage: a2_forward.py OUT.json TAG W0 N0 N1 NMID
"""
import sys, json, time
from collections import defaultdict
from math import log2
import numpy as np
from pysat.solvers import Solver
sys.path.insert(0, 'research/LEVEL-LOCAL-20261210-001/referee-R1')
import rr

outp, tag, w0, N0, N1, NM = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7])
W = list(range(w0, w0 + 16)); Ws = set(W)
start, acc = rr.load(tag)
kn0, b0 = rr.stage(start, acc, N0)
kn1, b1 = rr.stage(start, acc, N1)
_, bm = rr.stage(start, acc, NM)
t0 = time.time()
nv = max(v for k in kn1 for v in k) + 1
s = Solver(name='glucose4')
for k in kn0:
    s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
s.add_clause([nv, -nv])                                   # every name a variable
lit = lambda v, b: (v + 1) if b else -(v + 1)
words, mods = [], []


def rec(depth, ass, word, model):
    if depth == len(W):
        words.append(word); mods.append(model); return
    v = W[depth]; b = model[v] > 0
    rec(depth + 1, ass + [lit(v, b)], word | (int(b) << depth), model)
    if s.solve(assumptions=ass + [lit(v, not b)]):
        rec(depth + 1, ass + [lit(v, not b)], word | (int(not b) << depth), s.get_model())


assert s.solve(); rec(0, [], 0, s.get_model())
n0 = len(words)
X = np.zeros((n0, nv), dtype=np.int8)
for i, m in enumerate(mods):
    X[i] = (np.array(m[:nv]) > 0)
del mods
alive = np.ones(n0, dtype=bool)
seen = {v for k in kn0 for v in k}
on = defaultdict(list)                                    # knots on each name (current stage)
adj = defaultdict(set)
for k in kn0:
    for v in k:
        on[v].append(k); adj[v].update(u for u in k if u != v)
wl = [[lit(v, (w >> j) & 1) for j, v in enumerate(W)] for w in words]
writes = []
calls = repaired = 0
for i in range(b0 + 1, b1 + 1):
    k = acc[i - 1]
    new = [v for v in k if v not in seen]
    s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    if new:
        old = [v for v in k if v not in new]
        if len(old) == 2:
            a, b = old; c = new[0]
            X[:, c] = np.where(X[:, a] == X[:, b], 1 - X[:, a], 0)
        elif len(old) == 1:
            X[:, new[0]] = 1 - X[:, old[0]]; X[:, new[1]] = 0
        else:
            X[:, new[0]] = 0; X[:, new[1]] = 1; X[:, new[2]] = 0
        assert not np.any((X[:, k[0]] == X[:, k[1]]) & (X[:, k[1]] == X[:, k[2]]))
        for v in k:
            on[v].append(k); adj[v].update(u for u in k if u != v)
        seen.update(k)
        continue
    # an old write: distance from W just before it (co-knotted steps)
    d = {v: 0 for v in W}; q = list(W)
    while q:
        nq = []
        for u in q:
            for x in adj[u]:
                if x not in d:
                    d[x] = d[u] + 1; nq.append(x)
        q = nq
    dist = min(d.get(v, 99) for v in k)
    for v in k:
        on[v].append(k); adj[v].update(u for u in k if u != v)
    idx = np.nonzero(alive & (X[:, k[0]] == X[:, k[1]]) & (X[:, k[1]] == X[:, k[2]]))[0]
    for x in k:                                           # local repair: flip one name outside W
        if x in Ws or len(idx) == 0:
            continue
        Y = X[idx].copy(); Y[:, x] = 1 - Y[:, x]
        ok = np.ones(len(idx), dtype=bool)
        for kk in on[x]:
            ok &= ~((Y[:, kk[0]] == Y[:, kk[1]]) & (Y[:, kk[1]] == Y[:, kk[2]]))
        X[idx[ok]] = Y[ok]; repaired += int(ok.sum())
        idx = idx[~ok]
    died = 0
    for r in idx:
        calls += 1
        if s.solve(assumptions=wl[r]):
            m = s.get_model(); X[r] = (np.array(m[:nv]) > 0)
        else:
            alive[r] = False; died += 1
    writes.append({'birth': i, 'half': 1 if i <= bm else 2, 'holds_set_name': any(v in Ws for v in k),
                   'oldest_name': min(k), 'distance': dist, 'words_removed': died})
s.delete()
# independent checks: alive counts at the mid and end reads against fresh enumerations by the branching reader
knm, _ = rr.stage(start, acc, NM)
n_mid_enum = len(rr.words(knm, W)); n_end_enum = len(rr.words(kn1, W))
n_mid_fwd = n0 - sum(w['words_removed'] for w in writes if w['half'] == 1)
rec_ = {'tag': tag, 'set': W, 'N0': N0, 'N1': N1, 'mid': NM, 'b0': b0, 'b_mid': bm, 'b1': b1, 'words_start': n0,
        'words_mid_forward': n_mid_fwd, 'words_mid_enum': n_mid_enum,
        'words_end_forward': int(alive.sum()), 'words_end_enum': n_end_enum, 'sat_calls': calls, 'repaired': repaired,
        'seconds': round(time.time() - t0, 1), 'old_writes': writes}
json.dump(rec_, open(outp, 'w'))
print(tag, n0, n_mid_fwd, n_mid_enum, int(alive.sum()), n_end_enum, calls, repaired, rec_['seconds'], flush=True)
