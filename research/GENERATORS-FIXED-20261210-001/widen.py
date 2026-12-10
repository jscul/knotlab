"""R2: which faithful stages H can be widened? W(H): each name x of H becomes a part of two names, each knot (x,y,z)
becomes all eight triples across its three parts. For every faithful H on 4 to 6 names using every name (brute force,
states up to the flip as bit masks), read: three-part or not, and whether W(H) (8 to 12 names) is faithful.
Usage: widen.py N OUT.json"""
import json, sys
from itertools import combinations, product
import numpy as np

def masks(n):
    T = list(combinations(range(n), 3)); S = 1 << (n - 1)
    st = np.arange(S)
    bits = [(st >> v) & 1 for v in range(n)]
    nae, cls = [], []
    for a, b, c in T:
        x, y, z = bits[a], bits[b], bits[c]
        nae.append(int(''.join('1' if not (x[s] == y[s] == z[s]) else '0' for s in reversed(range(S))), 2))
        k = (x ^ y) * 2 + (x ^ z)
        cls.append([int(''.join('1' if k[s] == w else '0' for s in reversed(range(S))), 2) for w in range(4)])
    return T, S, nae, cls

def faithful_list(n):
    T, S, nae, cls = masks(n); NT = len(T); FULL = (1 << S) - 1; out = []
    for m in range(1, 1 << NT):
        ks = [i for i in range(NT) if m >> i & 1]
        if len({v for i in ks for v in T[i]}) < n: continue
        sol = FULL
        for i in ks: sol &= nae[i]
        if not sol: continue
        ok = True
        for i in range(NT):
            c = cls[i]
            if not (sol & c[1] and sol & c[2] and sol & c[3]): ok = False; break
            if not (m >> i & 1) and not sol & c[0]: ok = False; break
        if ok: out.append([T[i] for i in ks])
    return out

def three_part(K, n):
    for col in product(range(3), repeat=n):
        if all(len({col[v] for v in k}) == 3 for k in K): return True
    return False

def widen_faithful(K, n, s=2):
    N = n * s
    WK = set()
    for a, b, c in K:
        for x, y, z in product(range(s), repeat=3):
            WK.add(tuple(sorted((a * s + x, b * s + y, c * s + z))))
    st = np.arange(1 << N, dtype=np.int64)
    ok = np.ones(len(st), dtype=bool)
    for a, b, c in WK:
        x = (st >> a) & 1; y = (st >> b) & 1; z = (st >> c) & 1
        ok &= ~((x == y) & (y == z))
    S = st[ok]
    if len(S) == 0: return False
    for t in combinations(range(N), 3):
        w = ((S >> t[0]) & 1) | (((S >> t[1]) & 1) << 1) | (((S >> t[2]) & 1) << 2)
        u = np.unique(w)
        if t in WK:
            if len(u) != 6: return False
        elif len(u) != 8: return False
    return True

if __name__ == '__main__':
    n = int(sys.argv[1])
    H = faithful_list(n)
    rows = {'n': n, 'faithful_using_every_name': len(H), 'three_part': 0, 'widening_faithful': 0,
            'three_part_and_widening_faithful': 0, 'not_three_part_widening_faithful': [], 'three_part_widening_not_faithful': []}
    for K in H:
        tp = three_part(K, n); wf = widen_faithful(K, n)
        rows['three_part'] += tp; rows['widening_faithful'] += wf; rows['three_part_and_widening_faithful'] += tp and wf
        if wf and not tp and len(rows['not_three_part_widening_faithful']) < 20: rows['not_three_part_widening_faithful'].append(K)
        if tp and not wf and len(rows['three_part_widening_not_faithful']) < 20: rows['three_part_widening_not_faithful'].append(K)
    json.dump(rows, open(sys.argv[2], 'w')); print(json.dumps({k: v if not isinstance(v, list) else len(v) for k, v in rows.items()}))
