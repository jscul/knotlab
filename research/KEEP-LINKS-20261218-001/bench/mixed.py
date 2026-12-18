"""Settle the 42 mixed knot rules (missing counts of both parities) on larger wirings.

Wirings: every rule multigraph the law's birth process makes through P payments (each birth links a new knot of eight
places to the knots of two living names and leaves it six living names), one per relabelling of knots.
Groups: wirings with the same reduced data (the tree of blocks and cut knots, each knot's living names, and the number
of links each knot sends into each of its blocks); by the advisor's theorem every rule whose missing words share one
parity, W0 among them, gives every wiring of a group the same table.  The question: does a mixed rule give two wirings
of one group different tables?  Tables are compared by invariants (number of missing words, and for each knot the
missing words by its number of ones, sorted over knots); different invariants mean different tables under every renaming.
"""
import sys, os, json, itertools, time
from math import comb
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from scan import ALL_W, is_knot_rule

ODD, EVEN = frozenset({1, 3, 5, 7}), frozenset({0, 2, 4, 6, 8})
KNOT = [W for W in ALL_W if is_knot_rule(W)]
MIXED = [W for W in KNOT if not (ODD <= W or EVEN <= W)]
PARITY = [W for W in KNOT if (ODD <= W or EVEN <= W)]
W0 = frozenset({0, 1, 3, 5, 7, 8})


def canon_graph(living, links):
    R = len(living)
    deg = [0] * R
    for a, b in links:
        deg[a] += 1; deg[b] += 1
    keyv = [(living[v], deg[v]) for v in range(R)]
    order = sorted(range(R), key=lambda v: keyv[v])
    groups = [list(g) for _, g in itertools.groupby(order, key=lambda v: keyv[v])]
    best = None
    for choice in itertools.product(*[itertools.permutations(g) for g in groups]):
        perm = [v for g in choice for v in g]          # new id i -> old knot perm[i]
        inv = {old: new for new, old in enumerate(perm)}
        key = (tuple(living[perm[i]] for i in range(R)),
               tuple(sorted(tuple(sorted((inv[a], inv[b]))) for a, b in links)))
        if best is None or key < best:
            best = key
    return best


def blocks_of(R, links):
    adj = [[] for _ in range(R)]
    for e, (a, b) in enumerate(links):
        adj[a].append((b, e)); adj[b].append((a, e))
    disc, low, out, stack, t = [-1] * R, [0] * R, [], [], [0]

    def dfs(u, pe):
        disc[u] = low[u] = t[0]; t[0] += 1
        for w, e in adj[u]:
            if e == pe:
                continue
            if disc[w] == -1:
                stack.append(e); dfs(w, e); low[u] = min(low[u], low[w])
                if low[w] >= disc[u]:
                    comp = []
                    while True:
                        f = stack.pop(); comp.append(f)
                        if f == e:
                            break
                    out.append(comp)
            elif disc[w] < disc[u]:
                stack.append(e); low[u] = min(low[u], disc[w])
    dfs(0, -1)
    return out


def reduced_key(living, links):
    """Blocks with, for each knot in the block, its number of links in the block; living names per knot."""
    R = len(living)
    bl = blocks_of(R, links)
    best = None
    deg = [0] * R
    for a, b in links:
        deg[a] += 1; deg[b] += 1
    keyv = [(living[v], deg[v]) for v in range(R)]
    order = sorted(range(R), key=lambda v: keyv[v])
    groups = [list(g) for _, g in itertools.groupby(order, key=lambda v: keyv[v])]
    for choice in itertools.product(*[itertools.permutations(g) for g in groups]):
        perm = [v for g in choice for v in g]
        inv = {old: new for new, old in enumerate(perm)}
        bks = []
        for comp in bl:
            cnt = {}
            for e in comp:
                for v in links[e]:
                    cnt[inv[v]] = cnt.get(inv[v], 0) + 1
            bks.append(tuple(sorted(cnt.items())))
        key = (tuple(living[perm[i]] for i in range(R)), tuple(sorted(bks)))
        if best is None or key < best:
            best = key
    return best


def births(P):
    """All canonical wirings through P payments: dict canon -> (living, links, payments)."""
    seen = {}
    frontier = {canon_graph([8], []): ([8], [])}
    seen.update({k: (v[0], v[1], 0) for k, v in frontier.items()})
    for p in range(1, P + 1):
        nxt = {}
        for living, links in frontier.values():
            R = len(living)
            for a in range(R):
                for b in range(a, R):
                    if (a == b and living[a] < 2) or living[a] < 1 or living[b] < 1:
                        continue
                    L = list(living); L[a] -= 1; L[b] -= 1; L.append(6)
                    E = list(links) + [(a, R), (b, R)]
                    c = canon_graph(L, E)
                    if c not in seen and c not in nxt:
                        nxt[c] = (L, E)
        for c, (L, E) in nxt.items():
            seen[c] = (L, E, p)
        frontier = nxt
        print('payments', p, 'new wirings', len(nxt), file=sys.stderr, flush=True)
    return seen


def D_of(living, links):
    R = len(living)
    D = {tuple([0] * R)}
    for a, b in links:
        new = set()
        for d in D:
            new.add(d)
            e = list(d); e[a] += 1; e[b] += 1
            new.add(tuple(e))
        D = new
    return sorted(D)


def missing_nd(living, D, W):
    R = len(living)
    shape = tuple(l + 1 for l in living)
    A = np.zeros(shape, dtype=bool)
    vecs = {}
    pats = set()
    for d in D:
        pats.add(tuple(d))
    for d in pats:
        parts = []
        for v in range(R):
            key = (v, d[v])
            if key not in vecs:
                vecs[key] = np.array([(c + d[v]) in W for c in range(living[v] + 1)], dtype=bool)
            parts.append(vecs[key])
        if not all(p.any() for p in parts):
            continue
        P = parts[0]
        for p in parts[1:]:
            P = np.multiply.outer(P, p)
        A |= P
    return ~A


def invariants(living, M):
    R = len(living)
    wts = None
    for v in range(R):
        w = np.array([comb(living[v], c) for c in range(living[v] + 1)], dtype=np.float64)
        shp = [1] * R; shp[v] = living[v] + 1
        w = w.reshape(shp)
        wts = w if wts is None else wts * w
    W = wts * M
    total = int(round(W.sum()))
    prof = []
    for v in range(R):
        axes = tuple(u for u in range(R) if u != v)
        prof.append((living[v], tuple(int(round(x)) for x in W.sum(axis=axes))))
    return total, tuple(sorted(prof))


def main(P, cap=None, seed=20261218, only=None):
    t0 = time.time()
    allw = births(P)
    groups = {}
    for c, (L, E, p) in allw.items():
        if p < 3:
            continue
        groups.setdefault((p, reduced_key(L, E)), []).append(c)
    multi = {k: v for k, v in groups.items() if len(v) > 1}
    if only is not None:
        multi = {k: v for k, v in multi.items() if k[0] == only}
    if cap is not None and len(multi) > cap:
        import random
        keys = sorted(multi, key=lambda k: (k[0], str(k[1])))
        keep = random.Random(seed).sample(keys, cap)
        print('sampled', cap, 'of', len(multi), 'groups with seed', seed, file=sys.stderr, flush=True)
        multi = {k: multi[k] for k in keep}
    print('wirings', len(allw), 'groups with more than one wiring', len(multi),
          'by payments', {p: sum(1 for k in multi if k[0] == p) for p in range(3, P + 1)},
          '%.0f s' % (time.time() - t0), file=sys.stderr, flush=True)
    rules = [('mixed', W) for W in MIXED] + [('parity', W) for W in PARITY]
    for gi, ((p, key), members) in enumerate(sorted(multi.items(), key=lambda kv: (kv[0][0], str(kv[0][1])))):
        data = {c: allw[c] for c in members}
        Ds = {c: D_of(data[c][0], data[c][1]) for c in members}
        res = {}
        for kind, W in rules:
            invs = {}
            nonempty = {}
            for c in members:
                M = missing_nd(data[c][0], Ds[c], W)
                invs[c] = invariants(data[c][0], M)
                nonempty[c] = bool(M.any())
            sep = len(set(invs.values())) > 1
            res['%s:%s' % (kind, ''.join(map(str, sorted(W))))] = dict(separates=sep, all_nonempty=all(nonempty.values()))
        rec = dict(group=gi, payments=p, wirings=len(members),
                   example=[dict(living=data[c][0], links=data[c][1]) for c in members[:2]],
                   separating_mixed=[k for k, v in res.items() if k.startswith('mixed') and v['separates']],
                   separating_mixed_nonempty=[k for k, v in res.items() if k.startswith('mixed') and v['separates'] and v['all_nonempty']],
                   separating_parity=[k for k, v in res.items() if k.startswith('parity') and v['separates']],
                   seconds=round(time.time() - t0))
        print(json.dumps(rec), flush=True)


if __name__ == '__main__':
    P = int(sys.argv[1])
    cap = int(sys.argv[2]) if len(sys.argv) > 2 else None
    only = int(sys.argv[3]) if len(sys.argv) > 3 else None
    main(P, cap=cap, only=only)
