"""Grow the variant law (holder cap 3, legality L1 = the law's menu, the named draw) or the blind draw, on one tape.

usage: python -B grow.py <births> <seed> menu|blind [--quiet-measures]
menu:  a name uniformly among names with a legal partner, then a partner uniformly among its legal partners (the named
       chance (1/a + 1/b)/n of words.py's step); stops if the menu is empty.
blind: a name uniformly among all available names, then a partner uniformly among the other available names; the table
       is never computed or read; never stops.
One JSON line per birth and a summary line.  Measures (frozen in ../preregistration.md):
  d          least distance in the knot graph (knots adjacent when they share a name with at least two holders) between
             a holder of x and a holder of y, before the birth; the birth closes a cycle of d + 2 knots (d = 0: a doubled
             link; -1: no path)
  short      d in {1, 2};  linked: d == 1
  menu tapes also: n (names with a partner), legal name pairs, one-letter names, and the exact chance of a short /
             linked birth under the named draw and under the blind draw at the same state (secondary measure).
"""
import sys, os, json, random, time
from collections import defaultdict, deque
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.setrecursionlimit(100000)
import variant as vt
from systems import blocks


class Shape:
    """The holders of every name, without the table (enough for the blind draw and every structural measure)."""

    def __init__(self, cap=3):
        self.cap = cap
        self.live = set(range(1, 9))
        self.holders = {v: [0] for v in range(1, 9)}
        self.births = 0

    def birth(self, x, y):
        k = self.births + 1
        first = 9 + 6 * (k - 1)
        for v in (x, y):
            self.holders[v].append(k)
            if len(self.holders[v]) >= self.cap:
                self.live.discard(v)
        for f in range(first, first + 6):
            self.live.add(f); self.holders[f] = [k]
        self.births = k


def knot_graph(holders, R):
    adj = [set() for _ in range(R)]
    for nm, hs in holders.items():
        if len(hs) >= 2:
            for a in hs:
                for b in hs:
                    if a != b:
                        adj[a].add(b)
    return adj


def all_dist(adj):
    R = len(adj)
    out = []
    for s in range(R):
        d = [-1] * R
        d[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            for w in adj[u]:
                if d[w] < 0:
                    d[w] = d[u] + 1; q.append(w)
        out.append(d)
    return out


def set_dist(dist, A, B):
    best = -1
    for u in A:
        for v in B:
            t = dist[u][v]
            if t >= 0 and (best < 0 or t < best):
                best = t
    return best


def hank_shares(holders, live, R):
    """Largest block (incidence graph of knots and spent names) by number of knots, as a share of all knots."""
    edges = []
    for nm, hs in holders.items():
        if nm not in live:
            for v in hs:
                edges.append((('k', v), ('s', nm)))
    if not edges:
        return 0.0
    verts = sorted({a for e in edges for a in e})
    bl = blocks(verts, edges)
    best = max(len({edges[e][0] for e in comp}) for comp in bl)
    return best / R


def main(P, seed, mode):
    rng = random.Random(seed)
    s = vt.State(cap=3) if mode == 'menu' else Shape(cap=3)
    t0 = time.time()
    tally = defaultdict(int)
    stop = None
    chances = []
    for k in range(1, P + 1):
        live = sorted(s.live)
        R = s.births + 1
        dist = all_dist(knot_graph(s.holders, R))
        rec = dict(birth=k, names=len(live))
        if mode == 'menu':
            adj, single = s.menu()
            deg = {v: bin(adj[v]).count('1') for v in live}
            elig = [v for v in live if deg[v]]
            if not elig:
                stop = 'menu empty'; break
            x = rng.choice(elig)
            y = rng.choice(sorted(vt.positions(adj[x])))
            n = len(elig)
            # exact chances at this state, by holder classes (names with equal holder sets are exchangeable)
            cls = defaultdict(list)
            for v in live:
                cls[frozenset(s.holders[v])].append(v)
            cl = list(cls.items())
            m_short = m_link = b_short = b_link = 0.0
            pairs_total = len(live) * (len(live) - 1) / 2
            legal_pairs = 0
            for i in range(len(cl)):
                for j in range(i, len(cl)):
                    A, na = cl[i]; B, nb = cl[j]
                    if i == j:
                        if len(na) < 2:
                            continue
                        cnt = len(na) * (len(na) - 1) / 2
                        u, w = na[0], na[1]
                    else:
                        cnt = len(na) * len(nb)
                        u, w = na[0], nb[0]
                    dd = set_dist(dist, A, B)
                    sh = dd in (1, 2)
                    li = dd == 1
                    b_short += cnt * sh; b_link += cnt * li
                    if adj[u] >> w & 1:
                        legal_pairs += cnt
                        p = (1 / deg[u] + 1 / deg[w]) / n * cnt
                        m_short += p * sh; m_link += p * li
            rec.update(eligible=n, legal_pairs=int(legal_pairs), pairs=int(pairs_total),
                       one_letter_names=bin(single).count('1'),
                       chance_short=round(m_short, 6), chance_linked=round(m_link, 6),
                       blind_short=round(b_short / pairs_total, 6), blind_linked=round(b_link / pairs_total, 6))
            chances.append((m_short, m_link, b_short / pairs_total, b_link / pairs_total))
        else:
            x = rng.choice(live)
            y = rng.choice([v for v in live if v != x])
        d = set_dist(dist, s.holders[x], s.holders[y])
        spent_now = sum(len(s.holders[v]) + 1 >= 3 for v in (x, y))
        rec.update(pair=[x, y], holders=[list(s.holders[x]), list(s.holders[y])], d=d, spends=spent_now)
        tally['births'] += 1
        tally['short'] += d in (1, 2)
        tally['linked'] += d == 1
        tally['d0'] += d == 0
        tally['spent_names'] += spent_now
        tally['takes_two_holder'] += sum(len(s.holders[v]) == 2 for v in (x, y))
        s.birth(x, y)
        rec['seconds'] = round(time.time() - t0, 2)
        print(json.dumps(rec), flush=True)
    R = s.births + 1
    summ = dict(summary=True, mode=mode, seed=seed, births=tally['births'], stop=stop,
                short_share=tally['short'] / max(1, tally['births']),
                linked_share=tally['linked'] / max(1, tally['births']),
                d0_share=tally['d0'] / max(1, tally['births']),
                spent_names=tally['spent_names'], takes_two_holder=tally['takes_two_holder'],
                largest_hank_share=round(hank_shares(s.holders, s.live, R), 4),
                live_names=len(s.live), seconds=round(time.time() - t0, 1))
    if chances:
        m = len(chances)
        summ.update(mean_chance_short=sum(c[0] for c in chances) / m, mean_chance_linked=sum(c[1] for c in chances) / m,
                    mean_blind_short=sum(c[2] for c in chances) / m, mean_blind_linked=sum(c[3] for c in chances) / m)
    print(json.dumps(summ), flush=True)


if __name__ == '__main__':
    main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
