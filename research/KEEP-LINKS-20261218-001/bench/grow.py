"""Grow a knot rule from its own seed under the law's draw (the frozen growth branch of KEEP-LINKS).

usage: KEEP_W=0,1,3,5,7 python -B grow.py <payments> <seed> [control]
The draw: a name uniformly among those with a legal partner, then a partner uniformly among its legal partners (the named
chance (1/a + 1/b)/n).  'control' draws from all living names instead (the menu is ignored) and stops when a payment empties
the table.  One JSON line per payment, and a summary line.
"""
import os, sys, json, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import words_w as ww

sys.setrecursionlimit(100000)


def blocks_and_cuts(R, links):
    adj = [[] for _ in range(R)]
    for e, (a, b) in enumerate(links):
        adj[a].append((b, e)); adj[b].append((a, e))
    disc, low, out, stack, t = [-1] * R, [0] * R, [], [], [0]
    cut = set()

    def dfs(u, pe, root):
        disc[u] = low[u] = t[0]; t[0] += 1
        children = 0
        for w, e in adj[u]:
            if e == pe:
                continue
            if disc[w] == -1:
                children += 1
                stack.append(e); dfs(w, e, root); low[u] = min(low[u], low[w])
                if low[w] >= disc[u]:
                    comp = []
                    while True:
                        f = stack.pop(); comp.append(f)
                        if f == e:
                            break
                    out.append(comp)
                    if u != root or children > 1:
                        cut.add(u)
            elif disc[w] < disc[u]:
                stack.append(e); low[u] = min(low[u], disc[w])
    dfs(0, -1, 0)
    blocks = [sorted({v for e in comp for v in links[e]}) for comp in out]
    return blocks, cut


def distance(R, links, a, b):
    if a == b:
        return 0
    adj = [set() for _ in range(R)]
    for x, y in links:
        adj[x].add(y); adj[y].add(x)
    seen, frontier, d = {a}, {a}, 0
    while frontier:
        d += 1
        nxt = set()
        for u in frontier:
            for w in adj[u]:
                if w == b:
                    return d
                if w not in seen:
                    seen.add(w); nxt.add(w)
        frontier = nxt
    return -1


def main(P, seed, control=False):
    rng = random.Random(seed)
    h = ww.seed()
    links = []                       # (issuer rule, payer rule) per spent name
    t0 = time.time()
    linked_payments = 0
    k = 0
    for k in range(1, P + 1):
        living = sorted(ww.labels(h))
        adj, deg, n, total = ww.menu(h)
        if control:
            if len(living) < 2:
                print(json.dumps(dict(stop='no names', payment=k)), flush=True); break
            x = rng.choice(living)
            y = rng.choice([z for z in living if z != x])
        else:
            elig = sorted(v for v in living if deg.get(v, 0))
            if not elig:
                print(json.dumps(dict(stop='menu empty', payment=k)), flush=True); break
            x = rng.choice(elig)
            y = rng.choice(sorted(ww.positions(adj[x])))
        R = k                         # rules before this payment: seed + k-1 payments
        a, b = ww.issue(x), ww.issue(y)
        dist = distance(R, links, a, b)
        linked_payments += (dist == 1)
        nxt = ww.pay(h, min(x, y), max(x, y), 9 + 6 * (k - 1)) if False else ww.pay(h, x, y, 9 + 6 * (k - 1))
        if not nxt:
            print(json.dumps(dict(stop='table emptied', payment=k, pair=[x, y])), flush=True); break
        h = nxt
        links += [(a, k), (b, k)]
        Rn = k + 1
        bl, cut = blocks_and_cuts(Rn, links)
        livingn = sorted(ww.labels(h))
        live_of = [0] * Rn
        for z in livingn:
            live_of[ww.issue(z)] += 1
        spent = [v for v in range(Rn) if live_of[v] == 0]
        nblocks = {v: sum(1 for B in bl if v in B) for v in range(Rn)}
        adj2, deg2, n2, total2 = ww.menu(h)
        rec = dict(payment=k, pair=[x, y], knots=[a, b], distance=dist, eligible_before=n, names=len(livingn),
                   no_partner=len(livingn) - n2, legal_name_pairs=total2, largest_block=max(len(B) for B in bl),
                   blocks=len(bl), cut_knots=len(cut), spent_knots=len(spent),
                   spent_not_cut=[v for v in spent if v not in cut], spent_block_counts=[nblocks[v] for v in spent],
                   seconds=round(time.time() - t0, 1))
        print(json.dumps(rec), flush=True)
    R = len(links) // 2 + 1
    bl, cut = blocks_and_cuts(R, links) if links else ([[0]], set())
    print(json.dumps(dict(summary=True, W=sorted(ww.W), seed=seed, control=control, payments=len(links) // 2,
                          largest_block_share=max(len(B) for B in bl) / R,
                          linked_share=linked_payments / max(1, len(links) // 2),
                          seconds=round(time.time() - t0, 1))), flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]), int(sys.argv[2]), len(sys.argv) > 3 and sys.argv[3] == 'control')
