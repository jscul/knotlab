"""Referee R1: check the best-charge assignment explicitly at one state (loads, totals, allowed knots only), and
describe the knots that carry the largest load.

usage: python -B verify_flow.py TAPE.json.gz ARM N T
"""
import sys, os, gzip, json
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reng import Eng  # noqa: E402
from replay import ARMS  # noqa: E402
from flow import groups  # noqa: E402


def main():
    tape, arm, N, T = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    menu, cap, pair = ARMS[arm]
    d = json.load(gzip.open(tape, 'rt'))
    e = Eng(cap)
    for k in range(N):
        e.birth(d['rec']['x'][k], d['rec']['y'][k])
    cnt, M = groups(e, menu)
    sets = list(cnt.keys())
    G, K = len(sets), e.K
    for TT in (T, T - 1):
        src, snk = 0, G + K + 1
        rows, cols, caps = [], [], []
        for g, s in enumerate(sets):
            rows.append(src); cols.append(1 + g); caps.append(cnt[s])
            for v in s:
                rows.append(1 + g); cols.append(1 + G + v); caps.append(M + 1)
        for v in range(K):
            rows.append(1 + G + v); cols.append(snk); caps.append(TT)
        A = csr_matrix((np.array(caps, dtype=np.int32), (np.array(rows), np.array(cols))), shape=(snk + 1, snk + 1))
        f = maximum_flow(A, src, snk, method='dinic')
        F = f.flow.tocsr()
        if TT == T:
            # explicit checks: every group's pairs fully sent, only to allowed knots, loads <= T
            out_g = np.zeros(G)
            load = np.zeros(K)
            bad = 0
            coo = F.tocoo()
            for i, j, v in zip(coo.row, coo.col, coo.data):
                if v <= 0:
                    continue
                if 1 <= i <= G and 1 + G <= j <= G + K:
                    g = i - 1
                    kn = j - 1 - G
                    if kn not in sets[g]:
                        bad += 1
                    out_g[g] += v
                    load[kn] += v
            short = sum(1 for g, s in enumerate(sets) if out_g[g] != cnt[s])
            top = np.argsort(-load)[:5]
            print(dict(n=N, T=T, flow=int(f.flow_value), M=M, groups_short=short, disallowed=bad,
                       max_load=int(load.max()), C=(N + 1) * load.max() / M,
                       top_knots=[(int(v), int(load[v]), round(v / N, 3)) for v in top]))
        else:
            print(dict(T=TT, flow=int(f.flow_value), M=M, feasible=f.flow_value == M))


if __name__ == '__main__':
    main()
