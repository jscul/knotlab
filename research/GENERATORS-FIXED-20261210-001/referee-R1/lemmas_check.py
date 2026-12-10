"""L4 and L7 checks by enumeration (own code)."""
import json, random
from itertools import combinations, product
import numpy as np

def states(K, n):
    S = np.arange(1 << n, dtype=np.int64); ok = np.ones(len(S), bool)
    for a, b, c in K:
        x = (S >> a) & 1; y = (S >> b) & 1; z = (S >> c) & 1; ok &= ~((x == y) & (y == z))
    return S[ok]

def wordsets(S, n):
    T = list(combinations(range(n), 3)); out = {}
    for t in T:
        w = ((S >> t[0]) & 1) | (((S >> t[1]) & 1) << 1) | (((S >> t[2]) & 1) << 2)
        out[t] = set(np.unique(w).tolist()) if len(S) else set()
    return out

MIX = {1, 2, 3, 4, 5, 6}
def faithful(K, n):
    K = {tuple(sorted(k)) for k in K}; S = states(sorted(K), n)
    if len(S) == 0: return False
    W = wordsets(S, n)
    return all((W[t] == MIX) if t in K else (len(W[t]) == 8) for t in W)

def implied(K, n):
    K = {tuple(sorted(k)) for k in K}; S = states(sorted(K), n); W = wordsets(S, n)
    return {t for t in W if t not in K and not (W[t] & {0, 7})}

out = {}
# L4
L4 = []
for sizes in [(2,2,2),(2,2,3),(2,3,3),(3,3,3),(2,3,4),(2,2,5),(3,3,4),(4,4,4)]:
    p, q, r = sizes; n = p + q + r
    part = [0]*p + [1]*q + [2]*r
    K = [t for t in combinations(range(n), 3) if len({part[v] for v in t}) == 3]
    S = states(K, n)
    f = faithful(K, n)
    each_implied = all(tuple(sorted(k)) in implied([j for j in K if j != k], n) for k in K) if n <= 12 else None
    addable = []
    if n <= 12:
        for u in combinations(range(n), 3):
            if u in set(K): continue
            if faithful(K + [u], n): addable.append(u)
    L4.append({'sizes': sizes, 'states': int(len(S)), 'formula': 2*(2**p+2**q+2**r-3), 'faithful': f,
               'every_knot_implied_by_others': each_implied, 'addable_triples': len(addable) if n <= 12 else None})
out['L4'] = L4
# L7: random faithful stages on 6 and 7 names: closed subsets faithful; intersections faithful
rng = random.Random(7)
def rand_faithful(n, tries=20000):
    T = list(combinations(range(n), 3)); res = []
    for _ in range(tries):
        k = rng.randint(1, len(T) // 2)
        K = rng.sample(T, k)
        if faithful(K, n): res.append(sorted(tuple(sorted(x)) for x in K))
        if len(res) >= 60: break
    return res
L7 = {'closed_subsets_tested': 0, 'closed_subsets_unfaithful': 0, 'intersections_tested': 0, 'intersections_unfaithful': 0,
      'closed_satisfiable_unfaithful_example': None}
for n in (6, 7):
    F = rand_faithful(n)
    for K in F:
        # all subsets for small K, sampled otherwise
        subs = []
        for _ in range(60):
            X = [k for k in K if rng.random() < 0.5]
            if X: subs.append(X)
        for X in subs:
            imp = implied(X, n)
            if imp <= set(X) | set():
                L7['closed_subsets_tested'] += 1
                if not faithful(X, n): L7['closed_subsets_unfaithful'] += 1
    for i in range(len(F)):
        for j in range(i+1, min(len(F), i+8)):
            I = sorted(set(F[i]) & set(F[j]))
            if not I: continue
            L7['intersections_tested'] += 1
            if not faithful(I, n): L7['intersections_unfaithful'] += 1
# a closed, satisfiable set that is not faithful (to sharpen the wording "closed consistent sets")
for n in (5, 6):
    T = list(combinations(range(n), 3))
    for _ in range(20000):
        K = rng.sample(T, rng.randint(2, 8))
        Kset = {tuple(sorted(k)) for k in K}
        S = states(sorted(Kset), n)
        if len(S) == 0: continue
        if implied(K, n) <= Kset and not faithful(K, n):
            L7['closed_satisfiable_unfaithful_example'] = {'n': n, 'K': sorted(Kset)}; break
    if L7['closed_satisfiable_unfaithful_example']: break
out['L7'] = L7
json.dump(out, open('lemmas_check.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
