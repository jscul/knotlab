"""For each carrying template of the referee's census: finite-stretch brute force (all states of L blocks as paths of
the transfer graph; exact for the endless chain since every block state extends both ways). Per carrying seed t (placed
at blocks s, s+1): implied triples at every span inside the stretch, lost words, groups, backward implications;
three-part (own DFS); the removal classifier on the stretch."""
import json, sys
from itertools import combinations, product
import numpy as np

def paths(B, M, L):
    nb = len(B); cur = [np.array([i]) for i in range(nb)]
    P = np.arange(nb)[:, None]
    for _ in range(L - 1):
        last = P[:, -1]
        rows, nxt = np.nonzero(M[last])
        P = np.concatenate([P[rows], nxt[:, None]], axis=1)
    bits = np.concatenate([B[P[:, i]] for i in range(L)], axis=1)
    return bits

def build(b, inner, cross, L):
    K = set()
    for i in range(L):
        for k in inner: K.add(tuple(sorted(i * b + v for v in k)))
        if i + 1 < L:
            for k in cross: K.add(tuple(sorted(i * b + v for v in k)))
    return K

def three_part(K, n):
    adj = {v: [] for v in range(n)}
    for k in K:
        for v in k: adj[v].append(k)
    col = [-1] * n
    order = sorted(range(n), key=lambda v: -len(adj[v]))
    def ok(v):
        for k in adj[v]:
            cs = [col[x] for x in k if col[x] >= 0]
            if len(cs) != len(set(cs)): return False
        return True
    def dfs(i):
        if i == n: return True
        v = order[i]
        for c in range(3):
            col[v] = c
            if ok(v) and dfs(i + 1): return True
        col[v] = -1
        return False
    col[order[0]] = 0
    return dfs(1)

def groups(tr):
    tr = [set(u) for u in tr]; seen = [False] * len(tr); out = []
    for s in range(len(tr)):
        if seen[s]: continue
        seen[s] = True; st = [s]; c = 0
        while st:
            u = st.pop(); c += 1
            for v in range(len(tr)):
                if not seen[v] and tr[u] & tr[v]: seen[v] = True; st.append(v)
        out.append(c)
    return sorted(out, reverse=True)

def analyse(b, inner, cross, t_local, L, s):
    allb = np.array(list(product((0, 1), repeat=b)), dtype=np.uint8)
    B = allb[[all(not (a[x] == a[y] == a[z]) for x, y, z in inner) for a in allb]]
    M = np.array([[all(not ((tuple(a) + tuple(c))[x] == (tuple(a) + tuple(c))[y] == (tuple(a) + tuple(c))[z]) for x, y, z in cross) for c in B] for a in B])
    X = paths(B, M, L); n = b * L
    K = build(b, inner, cross, L)
    T = list(combinations(range(n), 3)); Ta = np.array(T)
    codes = X[:, Ta[:, 0]] | (X[:, Ta[:, 1]] << 1) | (X[:, Ta[:, 2]] << 2)
    isk = np.array([u in K for u in T])
    pres = np.stack([(codes == c).any(axis=0) for c in range(8)])
    faithful = bool(pres[1:7].all() and not (pres[0] | pres[7])[isk].any() and (pres[0] & pres[7])[~isk].all())
    t = tuple(sorted(v + s * b for v in t_local)); ti = T.index(t)
    keep = ~((codes[:, ti] == 0) | (codes[:, ti] == 7))
    pr = np.stack([(codes[keep] == c).any(axis=0) for c in range(8)])
    lost = [T[j] for j in np.flatnonzero(~pr[1:7].all(axis=0))]
    imp = [T[j] for j in np.flatnonzero(~(pr[0] | pr[7]) & ~isk) if j != ti]
    # removal: for each implied u, implied by K + (imp - u) without t?
    Kfull = K | set(imp)
    held = []
    for u in imp:
        # states of K + (imp - u): filter X by every other implied triple not mono
        ok = np.ones(len(X), bool)
        for w in imp:
            if w == u: continue
            j = T.index(w); ok &= ~((codes[:, j] == 0) | (codes[:, j] == 7))
        j = T.index(u)
        held.append(not (((codes[ok, j] == 0) | (codes[ok, j] == 7)).any()))
    seed_held = not (((codes[np.ones(len(X), bool) & np.all([~((codes[:, T.index(w)] == 0) | (codes[:, T.index(w)] == 7)) for w in imp], axis=0), ti] == 0) |
                       (codes[np.all([~((codes[:, T.index(w)] == 0) | (codes[:, T.index(w)] == 7)) for w in imp], axis=0), ti] == 7)).any()) if imp else False
    spans = [max(u) // b - min(u) // b for u in imp]
    return {'L': L, 'seed_at_block': s, 'states': int(len(X)), 'faithful': faithful, 't': t, 'lost': len(lost),
            'implied': len(imp), 'implied_backward': sum(1 for u in imp if min(u) // b < s),
            'max_span_blocks': max(spans) if spans else None, 'groups': groups(imp),
            'farthest_block': max(max(u) // b for u in imp) if imp else None,
            'held_by_others_without_seed': sum(held), 'need_seed': len(held) - sum(held), 'seed_held_by_implied': seed_held,
            'three_part': three_part(K, n)}

if __name__ == '__main__':
    rows = [json.loads(l) for l in open(sys.argv[1])][1:]
    L = int(sys.argv[2]); s = int(sys.argv[3])
    out = []
    for r in rows:
        if not r.get('carriers'): continue
        b, inner, cross = r['tpl']
        for c in r['carriers']:
            res = analyse(b, [tuple(k) for k in inner], [tuple(k) for k in cross], c['t'], L, s)
            res.update({'tpl': r['tpl'], 't_local': c['t'], 'window_far_count': len(c['far']), 'r_from': c['r_from'], 'r_period': c['r_period']})
            out.append(res); print(json.dumps(res), flush=True)
    json.dump(out, open(sys.argv[4], 'w'), indent=1)
