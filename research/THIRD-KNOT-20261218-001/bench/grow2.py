"""(c) Growth of the variant law against the blind draw, 100 births, with the menu certified by Lemma A.  (preregistration)

usage: python -B grow2.py <births> <seed> menu|blind [CAP] [EXACT_MAX]
menu:  the named draw on the L1 menu.  At each state: if two knots have every place available (Lemma A, strong form), or
       the checks on rich knots have dimension at least two (Lemma B; LEMMA_B=0 turns it off), every pair may meet (both
       proved in the finding) and the draw is made from the complete menu; while births <=
       EXACT_MAX the exact diagram's menu is also computed and must agree (asserted).  If the condition fails, the exact
       menu is used while births <= EXACT_MAX; beyond that the tape stops ('not run').
blind: a name uniformly among all available names, a partner uniformly among the others; same random calls.
"""
import sys, os, json, random, time
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.setrecursionlimit(100000)
import variant as vt
from grow import Shape, knot_graph, all_dist, set_dist, hank_shares


class Shape2(Shape):
    def __init__(self, cap=3):
        super().__init__(cap)
        self.knot_names = {0: list(range(1, 9))}

    def birth(self, x, y):
        k = self.births + 1
        first = 9 + 6 * (k - 1)
        self.knot_names[k] = [x, y] + list(range(first, first + 6))
        super().birth(x, y)

    def full(self):
        return [v for v, nms in self.knot_names.items() if all(n in self.live for n in nms)]

    def rich_checks(self):
        """Lemma B: the dimension of the checks supported on rich knots (knots with at least five available names held
        by them alone): sets of rich knots that meet every spent name's holders an even number of times."""
        priv = defaultdict(int)
        for v in self.live:
            if len(self.holders[v]) == 1:
                priv[self.holders[v][0]] += 1
        rich = [v for v in self.knot_names if priv[v] >= 5]
        rmask = sum(1 << v for v in rich)
        basis = []
        for nm, hs in self.holders.items():
            if nm in self.live:
                continue
            c = sum(1 << v for v in hs) & rmask
            for p, m in basis:
                if c >> p & 1:
                    c ^= m
            if c:
                p = c.bit_length() - 1
                basis = [(q, (m ^ c) if m >> p & 1 else m) for q, m in basis]
                basis.append((p, c))
        return len(rich) - len(basis)


USE_B = os.environ.get('LEMMA_B', '1') == '1'


def main(P, seed, mode, cap=3, exact_max=12):
    rng = random.Random(seed)
    s = Shape2(cap)
    ex = vt.State(cap=cap) if (mode == 'menu' and exact_max > 0) else None
    t0 = time.time()
    tally = defaultdict(int)
    stop = None
    m_ch = []
    for k in range(1, P + 1):
        live = sorted(s.live)
        L = len(live)
        R = s.births + 1
        dist = all_dist(knot_graph(s.holders, R))
        fk = s.full()
        certA = len(fk) >= 2 or R == 1
        rc = s.rich_checks() if USE_B else 0
        cert = certA or rc >= 2
        rec = dict(birth=k, names=L, full_knots=len(fk), rich_checks=rc, certified=cert,
                   certified_by='A' if certA else ('B' if cert else None))
        # blind chances at this state, by holder classes
        cls = defaultdict(list)
        for v in live:
            cls[frozenset(s.holders[v])].append(v)
        cl = list(cls.items())
        pt = L * (L - 1) / 2
        b_short = b_link = 0.0
        pair_d = []
        for i in range(len(cl)):
            for j in range(i, len(cl)):
                A, na = cl[i]; B, nb = cl[j]
                if i == j:
                    if len(na) < 2:
                        continue
                    cnt = len(na) * (len(na) - 1) / 2; u, w = na[0], na[1]
                else:
                    cnt = len(na) * len(nb); u, w = na[0], nb[0]
                dd = set_dist(dist, A, B)
                pair_d.append((u, w, cnt, dd))
                b_short += cnt * (dd in (1, 2)); b_link += cnt * (dd == 1)
        if mode == 'menu':
            adj = None
            if ex is not None and s.births <= exact_max:
                adj, single = ex.menu()
                complete = all(bin(adj[v]).count('1') == L - 1 for v in live)
                rec['exact_complete'] = complete
                if cert:
                    assert complete, ('Lemma A or B refuted', seed, k)
            if cert:
                elig = live
                x = rng.choice(elig)
                y = rng.choice([v for v in live if v != x])
                m_short, m_link = b_short / pt, b_link / pt
                rec['menu_from'] = 'lemma ' + rec['certified_by']
            elif adj is not None:
                deg = {v: bin(adj[v]).count('1') for v in live}
                elig = [v for v in live if deg[v]]
                if not elig:
                    stop = 'menu empty'; break
                x = rng.choice(elig)
                y = rng.choice(sorted(vt.positions(adj[x])))
                n = len(elig)
                m_short = m_link = 0.0
                for u, w, cnt, dd in pair_d:
                    if adj[u] >> w & 1:
                        p = (1 / deg[u] + 1 / deg[w]) / n * cnt
                        m_short += p * (dd in (1, 2)); m_link += p * (dd == 1)
                rec['menu_from'] = 'exact'
                rec['illegal_pairs'] = int(pt - sum(cnt for u, w, cnt, dd in pair_d if adj[u] >> w & 1))
            else:
                stop = 'not run: Lemmas A and B fail beyond the exact range'; break
            m_ch.append((m_short, m_link, b_short / pt, b_link / pt))
            rec.update(chance_short=round(m_short, 6), chance_linked=round(m_link, 6))
        else:
            x = rng.choice(live)
            y = rng.choice([v for v in live if v != x])
        rec.update(blind_short=round(b_short / pt, 6), blind_linked=round(b_link / pt, 6))
        d = set_dist(dist, s.holders[x], s.holders[y])
        spends = sum(len(s.holders[v]) + 1 >= cap for v in (x, y))
        rec.update(pair=[x, y], holders=[list(s.holders[x]), list(s.holders[y])], d=d, spends=spends)
        tally['births'] += 1
        tally['short'] += d in (1, 2)
        tally['linked'] += d == 1
        tally['d0'] += d == 0
        tally['spent'] += spends
        tally['takes_two_holder'] += sum(len(s.holders[v]) == 2 for v in (x, y))
        tally['certified'] += cert
        s.birth(x, y)
        if ex is not None:
            if s.births <= exact_max:
                ex.birth(x, y)
            else:
                ex = None
        rec['seconds'] = round(time.time() - t0, 2)
        print(json.dumps(rec), flush=True)
    R = s.births + 1
    summ = dict(summary=True, mode=mode, cap=cap, seed=seed, births=tally['births'], stop=stop,
                short_share=tally['short'] / max(1, tally['births']), linked_share=tally['linked'] / max(1, tally['births']),
                d0_share=tally['d0'] / max(1, tally['births']), spent_names=tally['spent'],
                takes_two_holder=tally['takes_two_holder'], certified_states=tally['certified'],
                full_knots_at_end=len(s.full()), largest_hank_share=round(hank_shares(s.holders, s.live, R), 4),
                live_names=len(s.live), pairs=[list(p) for p in []], seconds=round(time.time() - t0, 1))
    if m_ch:
        m = len(m_ch)
        summ.update(mean_chance_short=sum(c[0] for c in m_ch) / m, mean_chance_linked=sum(c[1] for c in m_ch) / m,
                    mean_blind_short=sum(c[2] for c in m_ch) / m, mean_blind_linked=sum(c[3] for c in m_ch) / m)
    print(json.dumps(summ), flush=True)


if __name__ == '__main__':
    cap = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    em = int(sys.argv[5]) if len(sys.argv) > 5 else 12
    main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], cap, em)
