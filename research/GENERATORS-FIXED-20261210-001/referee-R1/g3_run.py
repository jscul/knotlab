"""G3a/b/c and distances on FAMILY-SHAPE's stored draws (own code). Usage: g3_run.py TAG OUT.jsonl [members]"""
import json, sys, time, random
from itertools import combinations, product
from collections import deque
import numpy as np
from g3lib import read_stage

BASE = '/home/jscul/p-vs-np-contact-first/research/FAMILY-SHAPE-20261210-001/runs/files/'

def diameter(K, n):
    adj = [set() for _ in range(n)]
    for a, b, c in K:
        adj[a] |= {b, c}; adj[b] |= {a, c}; adj[c] |= {a, b}
    best = 0
    for s in range(n):
        d = [-1] * n; d[s] = 0; q = deque([s])
        while q:
            x = q.popleft()
            for y in adj[x]:
                if d[y] < 0: d[y] = d[x] + 1; q.append(y)
        if min(d) < 0: return None
        best = max(best, max(d))
    return best

class Split:
    def __init__(self, part, n):
        self.part = part
        self.lists = [[v for v in range(n) if part[v] == c] for c in range(3)]
        self.loc = {}
        for c in range(3):
            for i, v in enumerate(self.lists[c]): self.loc[v] = (c, i)
        p, q, r = (len(x) for x in self.lists); self.dims = (p, q, r)
        # boxes
        E = []; O = []
        for a, a2 in combinations(range(p), 2):
            for b, b2 in combinations(range(q), 2):
                for c, c2 in combinations(range(r), 2):
                    ix = lambda x, y, z: (x * q + y) * r + z
                    E.append([ix(a, b, c), ix(a, b2, c2), ix(a2, b, c2), ix(a2, b2, c)])
                    O.append([ix(a2, b2, c2), ix(a2, b, c), ix(a, b2, c), ix(a, b, c2)])
        self.E = np.array(E); self.O = np.array(O)

    def idx(self, t):
        loc = sorted((self.loc[v] for v in t))
        assert [l[0] for l in loc] == [0, 1, 2]
        p, q, r = self.dims
        return (loc[0][1] * q + loc[1][1]) * r + loc[2][1]

    def pasch_closure(self, X):
        X = X.copy()
        while True:
            e = X[self.E].all(axis=1); o = X[self.O].all(axis=1)
            new = np.zeros_like(X); new[self.O[e].ravel()] = True; new[self.E[o].ravel()] = True
            if not (new & ~X).any(): return X
            X |= new

    def near_halves_mean(self, X3):
        p, q, r = self.dims; tot = 0; cnt = 0
        for a in range(p):
            for b in range(q):
                for c in range(r):
                    if X3[a, b, c]: continue
                    A = X3[a].astype(np.int64).copy(); Bm = X3[:, b, :].astype(np.int64).copy(); C = X3[:, :, c].astype(np.int64).copy()
                    A[b, :] = 0; A[:, c] = 0; Bm[a, :] = 0; Bm[:, c] = 0; C[a, :] = 0; C[:, b] = 0
                    tot += int(np.einsum('jk,ik,ij->', A, Bm, C)); cnt += 1
        return tot / cnt if cnt else None

def main():
    tag, outf = sys.argv[1], sys.argv[2]
    members = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
    d = json.load(open(BASE + f'draw_{tag}.json')); sp = json.load(open(BASE + f'split_{tag}.json'))['splits']
    n = d['n']; rng = np.random.default_rng(12345)
    out = open(outf, 'w')
    for j, K in enumerate(d['stages']):
        if members is not None and j not in members: continue
        t0 = time.time()
        K = [tuple(sorted(k)) for k in K]
        R = read_stage(K, n, rng)
        T, isk, struct, imp, unw = R['T'], R['isk'], R['structural'], R['implied_count'], R['unw']
        tp = sp[j]['missing_knots'] == 0
        oo = [i for i in unw if not struct[i]]
        sizes = [int(imp[i]) for i in oo]
        rec = {'n': n, 'member': j, 'knots': len(K), 'states': R['states'], 'faithful': R['faithful'], 'three_part': tp,
               'structural': int(struct[unw].sum()), 'order_only': len(oo),
               'made_hist': {str(k): int(v) for k, v in zip(*np.unique(sizes, return_counts=True))} if sizes else {},
               'made_max': max(sizes) if sizes else None, 'made_mean_over_order_only': float(np.mean(sizes)) if sizes else None,
               'made_mean_over_unwritten_zeros_incl': float(np.sum(sizes) / len(unw)), 'diameter': diameter(K, n)}
        if tp:
            S = Split(sp[j]['split'], n)
            cross_unw = [i for i in unw if len({sp[j]['split'][v] for v in T[i]}) == 3]
            rec['order_only_crossing'] = int(sum(1 for i in cross_unw if not struct[i]))
            rec['structural_crossing'] = int(sum(1 for i in cross_unw if struct[i]))
            # Pasch: implied crossing sets per crossing t, against Pasch closure of K + t
            p, q, r = S.dims
            X = np.zeros(p * q * r, bool)
            for k in K: X[S.idx(k)] = True
            mono = R['mono']
            Mu = mono[:, cross_unw]
            tot_imp = tot_hit = 0; csizes = []; psizes = []
            for jj, i in enumerate(cross_unw):
                # implied crossing u: Mono(u) within Mono(t)
                inside = ~((Mu & ~Mu[:, [jj]]).any(axis=0)); inside[jj] = False
                impl = {S.idx(T[cross_unw[k]]) for k in np.flatnonzero(inside)}
                Xt = X.copy(); Xt[S.idx(T[i])] = True
                pc = S.pasch_closure(Xt); pcs = set(np.flatnonzero(pc & ~Xt).tolist())
                assert pcs <= impl, 'Pasch closure outside implied set'
                tot_imp += len(impl); tot_hit += len(impl & pcs); csizes.append(len(impl)); psizes.append(len(pcs))
            rec['cross_implied_mean'] = float(np.mean(csizes)); rec['cross_implied_max'] = int(max(csizes))
            rec['cross_implied_zero_share'] = float(np.mean(np.array(csizes) == 0))
            rec['pasch_mean'] = float(np.mean(psizes)); rec['pasch_hit'] = tot_hit; rec['implied_total'] = tot_imp
            rec['pasch_share'] = tot_hit / tot_imp if tot_imp else None
            nh = S.near_halves_mean(X.reshape(p, q, r))
            # random sets, the authors' sampling (seed 1) and an independent seed
            cross_all = list(product(*S.lists))
            def rand_mean(rr):
                vals = []
                for _ in range(20):
                    Rr = rr.sample(cross_all, len(K)); Y = np.zeros(p * q * r, bool)
                    for u in Rr: Y[S.idx(u)] = True
                    vals.append(S.near_halves_mean(Y.reshape(p, q, r)))
                return float(np.mean(vals)), float(np.std(vals))
            rec['near_halves_mean'] = nh
            rec['near_halves_random_authors_seed'] = rand_mean(random.Random(1 * 1000 + j))
            rec['near_halves_random_own_seed'] = rand_mean(random.Random(987654 + j))
        rec['secs'] = round(time.time() - t0, 1)
        out.write(json.dumps(rec) + '\n'); out.flush()
        print(json.dumps({k: v for k, v in rec.items() if k != 'made_hist'}), flush=True)

if __name__ == '__main__':
    main()
