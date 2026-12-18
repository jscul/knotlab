"""Referee R1: the best charge constant of the uniform pair draw at a state, by max-flow.

A charge rule may send each allowed pair {x, y} to any knot that holds x or y before the birth (Fact 1), and may
randomize.  With every allowed pair carrying chance 1/M, the least possible largest chance of one knot is
T*/M, where T* is the least integer knot capacity for which every pair can be sent (integral assignment; the
fractional optimum lies within 1 of it).  C*_n = (n + 1) T* / M.  Pairs are grouped by their set of allowed knots.

usage: python -B flow.py TAPE.json.gz ARM OUT.json --pts 400,1600,6400
"""
import sys, os, gzip, json, time, argparse
from collections import defaultdict
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reng import Eng  # noqa: E402
from replay import ARMS, partners  # noqa: E402


def groups(e, menu):
    keys, sizes, has, deg, pairs, z, used = partners(e, menu, True)
    kidx = {k: i for i, k in enumerate(keys)}
    # holder groups per class
    hg = []
    for k in keys:
        g = defaultdict(int)
        for x in e.cls[k]:
            g[tuple(e.holders[x])] += 1
        hg.append(list(g.items()))
    cnt = defaultdict(int)
    M = 0
    if used in ('FT', 'F'):
        for i, k in enumerate(keys):
            if k == 0 or sizes[i] < 2:
                continue
            G = hg[i]
            for a in range(len(G)):
                ha, na = G[a]
                if na >= 2:
                    s = frozenset(ha)
                    cnt[s] += na * (na - 1) // 2
                    M += na * (na - 1) // 2
                for b in range(a + 1, len(G)):
                    hb, nb = G[b]
                    s = frozenset(ha) | frozenset(hb)
                    cnt[s] += na * nb
                    M += na * nb
    if pairs is not None and used in ('FT', 'T'):
        PI, PJ = pairs
        for i, j in zip(PI.tolist(), PJ.tolist()):
            if i >= j:
                continue
            for ha, na in hg[i]:
                fa = frozenset(ha)
                for hb, nb in hg[j]:
                    cnt[fa | frozenset(hb)] += na * nb
                    M += na * nb
    # check M against the degree sum
    tot = 0
    for i, k in enumerate(keys):
        tot += int(deg[i]) * int(sizes[i])
    assert tot == 2 * M, (tot, M)
    return cnt, M


def feasible(cnt_list, sets, K, M, T):
    G = len(sets)
    # nodes: 0 source, 1..G groups, G+1..G+K knots, G+K+1 sink
    src, snk = 0, G + K + 1
    rows, cols, caps = [], [], []
    BIG = M + 1
    for g, (s, c) in enumerate(zip(sets, cnt_list)):
        rows.append(src); cols.append(1 + g); caps.append(c)
        for v in s:
            rows.append(1 + g); cols.append(1 + G + v); caps.append(BIG)
    for v in range(K):
        rows.append(1 + G + v); cols.append(snk); caps.append(T)
    A = csr_matrix((np.array(caps, dtype=np.int32), (np.array(rows), np.array(cols))), shape=(snk + 1, snk + 1))
    f = maximum_flow(A, src, snk, method='dinic')
    return f.flow_value == M


def best_T(cnt, M, K, hi):
    sets = list(cnt.keys())
    cl = [cnt[s] for s in sets]
    lo = -(-M // K)            # every knot at most T: need K*T >= M
    lo = max(lo, max(-(-c // len(s)) for s, c in zip(sets, cl)))
    hi = lo
    while not feasible(cl, sets, K, M, hi):
        lo = hi + 1
        hi = hi * 2
    while lo < hi:
        mid = (lo + hi) // 2
        if feasible(cl, sets, K, M, mid):
            hi = mid
        else:
            lo = mid + 1
    return lo, len(sets)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('tape')
    ap.add_argument('arm')
    ap.add_argument('out')
    ap.add_argument('--pts', default='400,1600,6400')
    a = ap.parse_args()
    menu, cap, pair = ARMS[a.arm]
    d = json.load(gzip.open(a.tape, 'rt'))
    rx, ry = d['rec']['x'], d['rec']['y']
    pts = sorted(map(int, a.pts.split(',')))
    e = Eng(cap)
    res = []
    t0 = time.time()
    for k in range(1, max(pts) + 1):
        e.birth(rx[k - 1], ry[k - 1])
        if k in pts:
            cnt, M = groups(e, menu)
            K = e.K
            # frozen-rule upper bound on T: random end gives each knot sum deg/2 over its origin names -> use M
            Tstar, G = best_T(cnt, M, K, hi=M)
            r = dict(n=k, M=M, K=K, groups=G, Tstar=Tstar, Cstar=(k + 1) * Tstar / M,
                     Cstar_lo=(k + 1) * (Tstar - 1) / M, sec=round(time.time() - t0, 1))
            res.append(r)
            print(a.arm, os.path.basename(a.tape), r, flush=True)
    json.dump(dict(tape=os.path.basename(a.tape), arm=a.arm, res=res), open(a.out, 'w'))


if __name__ == '__main__':
    main()
