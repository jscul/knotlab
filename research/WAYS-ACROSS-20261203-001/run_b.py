"""run_b.py: Part B, a second count.  WAYS-ACROSS-20261203-001 (README.md, P8-P10).

Closed rows from a source under two weightings: the step-by-step weighting (each step to one of the member's
neighbours, each equally) and every row once (each row of k steps from the source counted once).  D_return = -2 x
the slope of log P(k) against log k on even k in [4, R^2/4] (at least [4, 16]); D_ball = slope of log B(r) against
log r on [2, R].  R: the source's steps to the nearest member with fewer neighbours than the most any member has.
Deviation recorded before the run (deviations.md): a corner source lies on the rim (R = 0), so every source of one
structure uses the balanced member's window.  Writes b.json."""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ways as W


def chain(n):
    return {i: {j for j in (i - 1, i + 1) if 0 <= j < n} for i in range(n)}


def comb(spine, tooth):
    adj = collections.defaultdict(set)
    nm = lambda i, j: i * (tooth + 1) + j
    for i in range(spine):
        if i + 1 < spine:
            adj[nm(i, 0)].add(nm(i + 1, 0)); adj[nm(i + 1, 0)].add(nm(i, 0))
        for j in range(tooth):
            adj[nm(i, j)].add(nm(i, j + 1)); adj[nm(i, j + 1)].add(nm(i, j))
    return dict(adj), nm(spine // 2, 0)


def gasket(level):
    tri = [((0, 0), (1, 0), (0, 1))]
    for _ in range(level):
        new = []
        for a, b, c in tri:
            A, B, C = (2 * a[0], 2 * a[1]), (2 * b[0], 2 * b[1]), (2 * c[0], 2 * c[1])
            ab, ac, bc = (a[0] + b[0], a[1] + b[1]), (a[0] + c[0], a[1] + c[1]), (b[0] + c[0], b[1] + c[1])
            new += [(A, ab, ac), (ab, B, bc), (ac, bc, C)]
        tri = new
    V = {}
    for t in tri:
        for p in t:
            V.setdefault(p, len(V))
    adj = {i: set() for i in V.values()}
    for a, b, c in tri:
        for p, q in ((a, b), (a, c), (b, c)):
            adj[V[p]].add(V[q]); adj[V[q]].add(V[p])
    return adj


def centre(adj, cands=None):
    best = None
    for u in sorted(cands if cands is not None else adj):
        ecc = max(W.bfs(adj, u).values())
        if best is None or ecc < best[0]:
            best = (ecc, u)
    return best[1]


def rows_once(adj, src, kmax):
    nodes = sorted(adj); idx = {u: i for i, u in enumerate(nodes)}
    r, c = [], []
    for u in nodes:
        for v in adj[u]:
            r.append(idx[v]); c.append(idx[u])
    A = csr_matrix((np.ones(len(r)), (r, c)), shape=(len(nodes), len(nodes)))
    x = np.zeros(len(nodes)); x[idx[src]] = 1.0
    out = [1.0]
    for _ in range(kmax):
        x = A @ x; tot = x.sum(); x = x / tot
        out.append(float(x[idx[src]]))
    return out


def rim_R(adj, src):
    top = max(len(v) for v in adj.values())
    d = W.bfs(adj, src)
    rim = [d[u] for u in adj if len(adj[u]) < top]
    return min(rim) if rim else max(d.values()), d


def read(nm, adj, sources, R=None, ball_from=None):
    """sources: {label: member}; the first is the balanced one and fixes the window."""
    first = next(iter(sources.values()))
    if R is None:
        R, _ = rim_R(adj, first)
    kmax = max(16, R * R // 4)
    ks = list(range(4, kmax + 1, 2))
    rec = {'structure': nm, 'members': len(adj), 'R': R, 'k window': [4, kmax], 'sources': {}}
    for lab, s in sources.items():
        d = W.bfs(adj, s); p = W.profile(d); B = np.cumsum(p)
        rs = [r for r in range(2, R + 1) if r < len(B)]
        sw = W.closed_rows(adj, s, kmax); ro = rows_once(adj, s, kmax)
        e = {'D_ball': W.slope(rs, [B[r] for r in rs]) if len(rs) > 1 else None}
        # added after the close consultation (deviations.md): the count at exactly k steps, p(k) ~ k^(D - 1)
        e['D_exact (1 + slope of the count at exactly k)'] = 1 + W.slope(rs, [p[r] for r in rs]) if len(rs) > 1 else None
        for wn, P in (('step-by-step', sw), ('every row once', ro)):
            kk = [k for k in ks if P[k] > 0]
            e[f'D_return, {wn}'] = -2 * W.slope(kk, [P[k] for k in kk])
            h = len(kk) // 2
            if h >= 3:
                e[f'D_return, {wn}, halves'] = [-2 * W.slope(kk[:h], [P[k] for k in kk[:h]]), -2 * W.slope(kk[h:], [P[k] for k in kk[h:]])]
        rec['sources'][lab] = e
        print(nm, lab, {a: (round(b, 3) if isinstance(b, float) else [round(x, 3) for x in b] if isinstance(b, list) else b) for a, b in e.items()}, flush=True)
    return rec


if __name__ == '__main__':
    out = []
    for key, t in (('census:19', 66), ('census:177', 41)):
        G = W.grow(key, 'L0', t, knot_bound=400000)
        assert len(G.members) - 1 == t, (key, len(G.members) - 1, G.stop)
        adj, nparts, upto = W.part_at(G)
        poles = W.poles_of(adj)
        # balanced: least greatest steps to the extra members (the graph centre on these rosters), ties to the least name
        dp = [W.bfs(adj, p) for p in poles]
        bal = min(sorted(adj), key=lambda u: max(d[u] for d in dp))
        (q0,) = adj[poles[0]]
        out.append(read(f'roster of {key}, round {t}', adj, {'balanced': bal, 'extra member': poles[0], 'pure sum': q0}))
    out.append(read('drawn chain of 801', chain(801), {'middle': 400}))
    cadj, cmid = comb(101, 100)
    out.append(read('drawn comb, spine 101, teeth 100', cadj, {'spine middle': cmid}, R=50))
    g = gasket(7)
    out.append(read('Sierpinski gasket, level 7', g, {'centre': centre(g)}))
    json.dump(out, open(HERE / 'b.json', 'w'), indent=0)
