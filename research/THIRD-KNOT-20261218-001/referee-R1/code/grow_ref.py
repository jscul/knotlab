"""Referee's replay of (c): blind tapes and the variant's named draw, with the menu certified by the referee's own
checks (two full knots; checks on rich knots of dimension >= 2) and, where neither holds, by the exact menu of eng.py.
Also re-derives the author's tapes' pairs and the short / linked shares."""
import sys, json, random
from collections import deque, defaultdict
import numpy as np
from eng import System

class Hist:
    def __init__(self, cap):
        self.cap = cap
        self.knots = [list(range(1, 9))]
        self.hold = {n: [0] for n in range(1, 9)}
    def live(self):
        return sorted(n for n, h in self.hold.items() if len(h) < self.cap)
    def birth(self, x, y):
        k = len(self.knots)
        first = 9 + 6 * (k - 1)
        self.knots.append([x, y] + list(range(first, first + 6)))
        for n in (x, y):
            assert len(self.hold[n]) < self.cap
            self.hold[n].append(k)
        for f in range(first, first + 6):
            self.hold[f] = [k]
    def system(self):
        spent = {n for n, h in self.hold.items() if len(h) >= self.cap}
        return System(self.knots, spent)
    def full_count(self):
        return sum(all(len(self.hold[n]) < self.cap for n in kn) for kn in self.knots)
    def rich_dim(self):
        own = defaultdict(int)
        for n, h in self.hold.items():
            if len(h) == 1:
                own[h[0]] += 1
        rich = [v for v in range(len(self.knots)) if own[v] >= 5]
        rows = []
        for n, h in self.hold.items():
            if len(h) >= self.cap:
                r = 0
                for v in h:
                    if v in rich:
                        r ^= 1 << v
                rows.append(r)
        return len(rich) - System.rank(rows)
    def all_checks_dim(self):
        rows = []
        for n, h in self.hold.items():
            if len(h) >= self.cap:
                r = 0
                for v in h:
                    r ^= 1 << v
                rows.append(r)
        return len(self.knots) - System.rank(rows)
    def dist(self, x, y):
        R = len(self.knots)
        adj = [set() for _ in range(R)]
        for n, h in self.hold.items():
            if len(h) >= 2:
                for a in h:
                    for b in h:
                        if a != b:
                            adj[a].add(b)
        A, B = set(self.hold[x]), set(self.hold[y])
        if A & B:
            return 0
        d = {v: 0 for v in A}
        q = deque(A)
        while q:
            u = q.popleft()
            for w in adj[u]:
                if w not in d:
                    d[w] = d[u] + 1
                    if w in B:
                        return d[w]
                    q.append(w)
        return -1

def exact_menu(h):
    s = h.system()
    menu, ill, tot = s.menu()
    cl = s.classes()
    cls_of = {n: A for A, ns in cl.items() for n in ns}
    def ok(x, y):
        A, B = sorted([cls_of[x], cls_of[y]])
        return menu[(A, B)]
    return ok, ill, tot

def run(seed, mode, cap, births=100, exact_cut=6):
    rng = random.Random(seed)
    h = Hist(cap)
    out = []
    for k in range(1, births + 1):
        live = h.live()
        R = len(h.knots)
        fc = h.full_count()
        certA = fc >= 2 or R == 1
        rd = h.rich_dim()
        cert = certA or rd >= 2
        rec = dict(birth=k, K=R, L=len(live), full=fc, rich_dim=rd, c=h.all_checks_dim(), cert=cert)
        if mode == 'blind' or cert:
            if not cert and R <= exact_cut:
                okf, ill, tot = exact_menu(h)
                rec['exact_illegal'] = ill
            x = rng.choice(live)
            y = rng.choice([v for v in live if v != x])
        else:
            if R > exact_cut:
                rec['stop'] = 'uncertified beyond exact range'
                out.append(rec); break
            okf, ill, tot = exact_menu(h)
            rec['exact_illegal'] = ill
            partners = {v: [w for w in live if w != v and okf(v, w)] for v in live}
            elig = [v for v in live if partners[v]]
            # chances of a linked / short birth under the named draw and the blind draw
            n = len(elig)
            pl = ps = bl = bs = 0.0
            for i, u in enumerate(live):
                for w in live[i + 1:]:
                    d = h.dist(u, w)
                    pb = 2 / (len(live) * (len(live) - 1))
                    bl += pb * (d == 1); bs += pb * (d in (1, 2))
                    if okf(u, w):
                        pn = (1 / len(partners[u]) + 1 / len(partners[w])) / n
                        pl += pn * (d == 1); ps += pn * (d in (1, 2))
            rec.update(named_linked=round(pl, 4), blind_linked=round(bl, 4), named_short=round(ps, 4), blind_short=round(bs, 4))
            x = rng.choice(elig)
            y = rng.choice(partners[x])
        d = h.dist(x, y)
        rec.update(pair=[x, y], d=d)
        h.birth(x, y)
        out.append(rec)
    return out

if __name__ == '__main__':
    cap = int(sys.argv[1])
    res = {}
    for seed in range(1, 17):
        for mode in ('blind', 'menu'):
            tape = run(seed, mode, cap)
            res[(seed, mode)] = tape
    summ = []
    for seed in range(1, 17):
        b, m = res[(seed, 'blind')], res[(seed, 'menu')]
        same = [r['pair'] for r in b] == [r['pair'] for r in m]
        first_diff = next((i + 1 for i, (u, v) in enumerate(zip(b, m)) if u['pair'] != v['pair']), None)
        def share(t, f):
            return sum(f(r['d']) for r in t) / len(t)
        row = dict(seed=seed, identical=same, first_diff=first_diff, births=(len(b), len(m)),
                   uncert_blind=[r['birth'] for r in b if not r['cert']], uncert_menu=[r['birth'] for r in m if not r['cert']],
                   exact_illegal_blind=[(r['birth'], r['exact_illegal']) for r in b if 'exact_illegal' in r],
                   exact_illegal_menu=[(r['birth'], r['exact_illegal']) for r in m if 'exact_illegal' in r],
                   short=(round(share(m, lambda d: d in (1, 2)), 3), round(share(b, lambda d: d in (1, 2)), 3)),
                   linked=(round(share(m, lambda d: d == 1), 3), round(share(b, lambda d: d == 1), 3)),
                   certA=sum(r['full'] >= 2 or r['K'] == 1 for r in m), certB_only=sum((not (r['full'] >= 2 or r['K'] == 1)) and r['rich_dim'] >= 2 for r in m),
                   named_vs_blind=[(r['birth'], r.get('named_linked'), r.get('blind_linked'), r.get('named_short'), r.get('blind_short')) for r in m if 'named_linked' in r])
        summ.append(row)
        print(json.dumps(row), flush=True)
    with open(f'../out/grow_ref_cap{cap}_pairs.json', 'w') as f:
        json.dump({f'{s}_{md}': [r['pair'] for r in t] for (s, md), t in res.items()}, f)
