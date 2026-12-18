"""Referee R1: the set of knots that forces the best charge constant (a min cut at T* - 1), at one state.
usage: cutset.py TAPE ARM N TSTAR"""
import sys, os, gzip, json
from collections import deque, Counter
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reng import Eng
from replay import ARMS
from flow import groups
tape, arm, N, T = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]) - 1
menu, cap, pair = ARMS[arm]
d = json.load(gzip.open(tape, 'rt')); e = Eng(cap); h = [0]
for k in range(N):
    x = d['rec']['x'][k]; h.append(h[e.origin[x]] + 1); e.birth(x, d['rec']['y'][k])
cnt, M = groups(e, menu); sets = list(cnt); G, K = len(sets), e.K
src, snk = 0, G + K + 1
rows, cols, caps = [], [], []
for g, s in enumerate(sets):
    rows.append(src); cols.append(1 + g); caps.append(cnt[s])
    for v in s: rows.append(1 + g); cols.append(1 + G + v); caps.append(M + 1)
for v in range(K): rows.append(1 + G + v); cols.append(snk); caps.append(T)
A = csr_matrix((np.array(caps, dtype=np.int32), (np.array(rows), np.array(cols))), shape=(snk + 1, snk + 1))
f = maximum_flow(A, src, snk, method='dinic'); F = f.flow.tocsr()
R = (A - F).tocsr(); R.data[R.data < 0] = 0  # forward residual; reverse residual = flow
Ft = F.T.tocsr()
seen = np.zeros(snk + 1, bool); seen[src] = True; q = deque([src])
while q:
    u = q.popleft()
    for mat in (A, ):
        pass
    row = (A[u] - F[u]).tocoo()
    for j, c in zip(row.col, row.data):
        if c > 0 and not seen[j]: seen[j] = True; q.append(j)
    col = F[:, u].tocoo()   # flow into u: can push back along u -> i if F[i,u] > 0
    for i, c in zip(col.row, col.data):
        if c > 0 and not seen[i]: seen[i] = True; q.append(i)
S = [v for v in range(K) if seen[1 + G + v]]
conf = sum(cnt[s] for s in sets if all(seen[1 + G + v] for v in s))
cls_of_S = Counter()
for v in S:
    for nm in e.live:
        pass
names_S = [nm for nm in e.live if any(hh in set(S) for hh in e.holders[nm])]
keys_S = Counter(e.key[nm] for nm in names_S)
print(dict(n=N, Tm1=T, flow=int(f.flow_value), M=M, S_size=len(S), confined=conf, density=round(conf / max(1, len(S)), 1),
           S_birth_fracs=sorted(round(v / N, 3) for v in S)[:20], S_depths=sorted(h[v] for v in S)[:20],
           S_names=len(names_S), S_classes=len(keys_S), S_class_sizes=sorted((len(e.cls[k]) for k in keys_S), reverse=True)[:10]))
