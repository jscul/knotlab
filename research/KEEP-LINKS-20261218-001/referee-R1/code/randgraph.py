"""Beyond the law's wirings: random connected multigraphs of knots with eight places each (living = 8 - links), and
degree-preserving switches of two links.  For pairs with the same labeled reduced data (blocks, and each knot's number of
links in each block), compare the labeled tables of every knot rule (and W0).  Seeded; usage: randgraph.py SEED TRIALS"""
import sys, os, json, random, itertools, time
from collections import Counter, defaultdict
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from eng import St, wmask, is_knot, FULL, wset, general_canon, knot_canon

W0 = wmask([0, 1, 3, 5, 7, 8])
KNOT = [w for w in range(1, FULL) if is_knot(w)]


def blocks(R, links):
    """Biconnected components (as lists of link indices); parallel links are distinct links."""
    adj = [[] for _ in range(R)]
    for e, (a, b) in enumerate(links):
        adj[a].append((b, e)); adj[b].append((a, e))
    disc = [-1] * R; low = [0] * R; out = []; stack = []; t = [0]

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
    if any(d < 0 for d in disc):
        return None
    return out


def reduced(R, links, parity=False):
    bl = blocks(R, links)
    if bl is None:
        return None
    res = []
    for comp in bl:
        cnt = Counter()
        for e in comp:
            a, b = links[e]; cnt[a] += 1; cnt[b] += 1
        res.append(tuple(sorted((v, c % 2 if parity else c) for v, c in cnt.items())))
    return tuple(sorted(res))


def random_graph(rng, R, m):
    for _ in range(1000):
        links = []
        deg = [0] * R
        order = list(range(R)); rng.shuffle(order)
        ok = True
        for i in range(1, R):           # spanning tree first
            a = order[i]; b = order[rng.randrange(i)]
            links.append((a, b)); deg[a] += 1; deg[b] += 1
        while len(links) < m:
            a, b = rng.sample(range(R), 2)
            if deg[a] >= 8 or deg[b] >= 8:
                if all(d >= 7 for d in deg):
                    ok = False; break
                continue
            links.append((a, b)); deg[a] += 1; deg[b] += 1
        if ok and max(deg) <= 8:
            return [tuple(sorted(l)) for l in links]
    return None


def switch(rng, links):
    L = list(links)
    for _ in range(100):
        i, j = rng.sample(range(len(L)), 2)
        (a, b), (c, d) = L[i], L[j]
        if rng.random() < 0.5:
            c, d = d, c
        if a == c or b == d:
            continue
        new = list(L); new[i] = tuple(sorted((a, c))); new[j] = tuple(sorted((b, d)))
        return new
    return None


def tables(R, links):
    deg = [0] * R
    for a, b in links:
        deg[a] += 1; deg[b] += 1
    st = St([8 - x for x in deg], links)
    return st, ~st.allowed_all()


def main():
    seed = int(sys.argv[1]); trials = int(sys.argv[2])
    rng = random.Random(seed)
    t0 = time.time()
    stats = Counter(); found = defaultdict(list)
    for tr in range(trials):
        R = rng.choice([3, 4, 4, 5, 5])
        m = rng.randint(R, min(4 * R - 2, 12 if R == 5 else 10))
        g = random_graph(rng, R, m)
        if g is None:
            continue
        rd = reduced(R, g)
        if rd is None:
            continue
        # walk by switches; keep those with the same labeled reduced data and a different multiset of links
        cur = g
        partners = []
        for _ in range(30):
            nxt = switch(rng, cur)
            if nxt is None:
                break
            if reduced(R, nxt) is None:
                continue
            cur = nxt
            if reduced(R, cur) == rd and sorted(cur) != sorted(g):
                partners.append(cur)
        seen = {tuple(sorted(g))}
        partners = [p for p in partners if not (tuple(sorted(p)) in seen or seen.add(tuple(sorted(p))))][:3]
        if not partners:
            stats['no_partner'] += 1
            continue
        st0, M0 = tables(R, g)
        for p in partners:
            st1, M1 = tables(R, p)
            stats['pairs'] += 1
            stats[f'pairs_R{R}'] += 1
            w0eq = np.array_equal(M0[W0], M1[W0])
            stats['w0_equal_labeled'] += w0eq
            sepk = [w for w in KNOT if not np.array_equal(M0[w], M1[w])]
            if sepk:
                stats['pairs_some_knot_rule_separates_labeled'] += 1
                gen = [w for w in sepk if general_canon(M0[w], st0.l) != general_canon(M1[w], st1.l)]
                if gen:
                    stats['pairs_some_knot_rule_separates_any_renaming'] += 1
                if len(found['ex']) < 12:
                    found['ex'].append(dict(R=R, living=st0.l, g=g, p=p, w0_equal=bool(w0eq),
                                            knot_rules_labeled=[wset(w) for w in sepk][:12], n_labeled=len(sepk),
                                            knot_rules_any_renaming=[wset(w) for w in gen][:12], n_any=len(gen)))
                for w in sepk:
                    found['rule_count_labeled'].append(str(wset(w)))
                for w in gen:
                    found['rule_count_any'].append(str(wset(w)))
        if tr % 50 == 0:
            print(tr, dict(stats), round(time.time() - t0, 1), flush=True)
    out = dict(seed=seed, trials=trials, stats=dict(stats),
               rules_labeled=Counter(found['rule_count_labeled']).most_common(30),
               rules_any=Counter(found['rule_count_any']).most_common(30), examples=found['ex'])
    print(json.dumps(out, default=str))


if __name__ == '__main__':
    main()
