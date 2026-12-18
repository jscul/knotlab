# Referee R1: independent brute-force test of Theorem 4's conclusion on random connected systems with arbitrary K2 rules
# (not fixed by counts, places 3..6): re-pairing links inside blocks while keeping each place's block (and each knot's
# places' blocks) never changes the missing table; the two tests decide it.  Written without replay.py's code.
import random, itertools, sys
import networkx as nx
rng = random.Random(99)
def k2_missing(p):
    miss = set()
    for r in rng.sample(range(1 << p), 1 << p):
        if rng.random() < 0.97 and all((r ^ (1 << i)) not in miss for i in range(p)): miss.add(r)
    return miss or {0}
def blocks_of(K, links):
    # biconnected components of the multigraph: subdivide each link by a vertex
    G = nx.Graph()
    G.add_nodes_from(range(K))
    for e, ((a, _), (b, _)) in enumerate(links):
        G.add_edge(a, ('e', e)); G.add_edge(('e', e), b)
    comps = []
    for comp in nx.biconnected_components(G):
        es = sorted(x[1] for x in comp if isinstance(x, tuple))
        if es:
            knots = frozenset(v for x in comp if not isinstance(x, tuple) for v in [x])
            comps.append((knots, es))
    # merge components that are just a subdivided single link (they appear as {a, e} and {e, b})
    lab = {}
    uf = {}
    def find(x):
        while uf.get(x, x) != x: x = uf[x]
        return x
    for knots, es in comps:
        for e in es[1:]: uf[find(e)] = find(es[0])
    groups = {}
    for e in range(len(links)): groups.setdefault(find(e), []).append(e)
    return list(groups.values())
def missing_table(P, links, miss):
    K = len(P); used = {pl for l in links for pl in l}
    avail = [(v, i) for v in range(K) for i in range(P[v]) if (v, i) not in used]
    out = set()
    for x in range(1 << len(avail)):
        val = {pl: x >> k & 1 for k, pl in enumerate(avail)}
        ok = False
        for s in range(1 << len(links)):
            for e, (a, b) in enumerate(links): val[a] = val[b] = s >> e & 1
            if all(sum(val[(v, i)] << i for i in range(P[v])) not in miss[v] for v in range(K)):
                ok = True; break
        if not ok: out.add(x)
    return out
def label(links, groups):
    lab = {}
    for g in groups:
        knots = frozenset(v for e in g for v in (links[e][0][0], links[e][1][0]))
        for e in g:
            for pl in links[e]: lab[pl] = knots
    return lab
tested = changed = nonempty = ctl = ctl_changed = 0
sizes = []
for trial in range(30000):
    K = rng.randint(2, 4); P = [rng.randint(3, 6) for _ in range(K)]
    free = {v: list(range(P[v])) for v in range(K)}
    for v in free: rng.shuffle(free[v])
    links = []
    order = list(range(K)); rng.shuffle(order)
    okb = True
    for k in range(1, K):
        a, b = order[k], order[rng.randrange(k)]
        if not free[a] or not free[b]: okb = False; break
        links.append(((a, free[a].pop()), (b, free[b].pop())))
    for _ in range(rng.randint(1, 4)):
        a, b = rng.sample(range(K), 2)
        if free[a] and free[b]: links.append(((a, free[a].pop()), (b, free[b].pop())))
    if not okb or len(links) > 8 or sum(len(f) for f in free.values()) > 8: continue
    groups = blocks_of(K, links)
    lab = label(links, groups)
    # re-pair inside each block, keep every place's block
    new = []
    for g in groups:
        pls = [pl for e in g for pl in links[e]]
        for _ in range(100):
            rng.shuffle(pls)
            pr = [(pls[i], pls[i + 1]) for i in range(0, len(pls), 2)]
            if all(a[0] != b[0] for a, b in pr): break
        else: pr = None
        if pr is None: new = None; break
        new += pr
    if new is None or {frozenset(l) for l in new} == {frozenset(l) for l in links}: continue
    g2 = blocks_of(K, new)
    if label(new, g2) != lab: continue
    miss = [k2_missing(P[v]) for v in range(K)]
    H1 = missing_table(P, links, miss); H2 = missing_table(P, new, miss)
    tested += 1
    nonempty += bool(H1) and len(H1) < (1 << sum(len(f) for f in free.values()))
    sizes.append((len(links), sum(len(f) for f in free.values())))
    cm = [set(r for r in range(1 << P[v]) if rng.random() < 0.3) or {0} for v in range(K)]
    ctl += 1; ctl_changed += missing_table(P, links, cm) != missing_table(P, new, cm)
    if H1 != H2:
        changed += 1; print('COUNTEREXAMPLE', P, links, new, miss); break
print('mean links, mean names:', sum(a for a,b in sizes)/len(sizes), sum(b for a,b in sizes)/len(sizes), 'proper nonempty tables:', nonempty, 'control (rules may fail K2) changed:', ctl_changed, 'of', ctl)
print('random K2 systems re-paired inside blocks:', tested, 'table changed:', changed)
