"""Claims 5 and 6 rebuilt from the seed by literal forward payments on missing words
(own decision diagram, bdd.py), with exact rational prices.  Nothing from the authors' code.

The law (records: brief, words.py convention checked by reading only): seed on names 1..8 misses
the words with two, four or six ones; a payment of two living names issues six fresh names
(first..first+5, increasing), joins by the rule that allows every odd word and both constant words
on the 2+6 names, and forgets the payers.  Legal exactly when something stays missing.
Draw: uniform eligible first name, then uniform legal partner."""
import sys, json, time
from fractions import Fraction as Q
from itertools import combinations
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from bdd import DD
from core import original_rule, parity

R6 = original_rule(6)
BSETS = [frozenset(p for p in range(4) if R6[p, y]) for y in range(64)]
DISTINCT = sorted(set(BSETS), key=sorted)


class World:
    def __init__(self):
        self.dd = DD()

    def seed(self):
        names = list(range(1, 9))
        words = [tuple((w >> i) & 1 for i in range(8)) for w in range(256)
                 if bin(w).count('1') in (2, 4, 6)]
        return self.dd.from_words(names, words), names

    def local_start(self, v):
        """The six names 1..6 alone, missing exactly the mixed words of parity v."""
        names = list(range(1, 7))
        words = [tuple((w >> i) & 1 for i in range(6)) for w in range(1, 63)
                 if bin(w).count('1') % 2 == v]
        return self.dd.from_words(names, words), names

    def cofactors(self, h, a, b):
        dd = self.dd
        ra = [dd.restrict(h, a, 0), dd.restrict(h, a, 1)]
        return [dd.restrict(ra[p & 1], b, p >> 1 & 1) for p in range(4)]

    def joined(self, cof):
        out = {}
        for B in DISTINCT:
            t = 1
            for p in B:
                t = self.dd.AND(t, cof[p])
                if t == 0:
                    break
            out[B] = t
        return out

    def legal(self, h, a, b):
        return any(self.joined(self.cofactors(h, a, b)).values())

    def pay(self, h, names, a, b, first):
        assert a in names and b in names and a != b
        L = self.joined(self.cofactors(h, a, b))
        if not any(L.values()):
            return 0, None
        dd = self.dd

        def build(j, y):
            if j < 0:
                return L[BSETS[y]]
            return dd.mk(first + j, build(j - 1, y), build(j - 1, y | (1 << j)))
        new = [x for x in names if x not in (a, b)] + list(range(first, first + 6))
        return build(5, 0), new

    def menu(self, h, names):
        adj = {x: set() for x in names}
        for a, b in combinations(sorted(names), 2):
            if self.legal(h, a, b):
                adj[a].add(b)
                adj[b].add(a)
        return adj

    @staticmethod
    def price(adj, a, b):
        if b not in adj[a]:
            return Q(0)
        e = sum(1 for x in adj if adj[x])
        return (Q(1, len(adj[a])) + Q(1, len(adj[b]))) / e

    @staticmethod
    def parts(adj):
        """Components of the legal-pair relation and whether each is complete."""
        seen, comps = set(), []
        for x in sorted(adj):
            if x in seen or not adj[x]:
                continue
            comp, st = set(), [x]
            while st:
                y = st.pop()
                if y in comp:
                    continue
                comp.add(y)
                st += list(adj[y])
            seen |= comp
            complete = all(adj[y] == comp - {y} for y in comp)
            comps.append((sorted(comp), complete))
        return comps


OPEN = [(1, 2)]
MID = {'clear': [(9, 10), (11, 12), (13, 14), (15, 16), (17, 21), (18, 33), (19, 20)],
       'copy': [(9, 10), (11, 12), (13, 14), (15, 16), (21, 27), (18, 33), (19, 20)]}
BEFORE = [(51, 52), (53, 54), (55, 56), (57, 63)]
SUFFIX = [(59, 65), (60, 61), (93, 94), (95, 96), (97, 99), (98, 105)]
SIXTH, SEVENTH = {59, 65}, {60, 61}
INTERNAL = set(range(58, 63)) | set(range(64, 69)) | set(range(69, 75)) | set(range(75, 81))


def group(x):
    return 'A' if 58 <= x <= 62 else 'B' if 64 <= x <= 68 else 'C' if 69 <= x <= 74 else 'D' if 75 <= x <= 80 else 'O'


def prepare(w, branch, with_prices=True):
    h, names = w.seed()
    steps = []
    seq = OPEN + MID[branch] + BEFORE
    first = 9
    prob = Q(1)
    for k, (a, b) in enumerate(seq):
        if with_prices:
            adj = w.menu(h, names)
            pr = w.price(adj, a, b)
            prob *= pr
        h, names = w.pay(h, names, a, b, first + 6 * k)
        assert h, (branch, k, (a, b))
        steps.append(dict(pair=(a, b), price=str(pr) if with_prices else None,
                          nodes=w.dd.size(h)))
        w.dd.clear_memos()
    return h, names, steps, prob


def suffix_outcome(w, h, names, p, suffix=SUFFIX, sixth=SIXTH, seventh=SEVENTH):
    """Literal run of fifth pair p then the fixed suffix.  Spent names are classified first,
    then refusals on living pairs are found by actually paying."""
    h1, n1 = w.pay(h, names, p[0], p[1], 81)
    if not h1:
        return 'absent', None
    if set(p) & sixth:
        return 'spent6', None
    hh, nn = h1, n1
    sixth_ok = None
    for k, (a, b) in enumerate(suffix, 6):
        if a not in nn or b not in nn:
            assert k == 7 and set(p) & seventh
            return 'spent7', sixth_ok
        hh, nn = w.pay(hh, nn, a, b, 51 + 6 * k)
        if k == 6:
            sixth_ok = bool(hh)
        if not hh:
            return 'refused%d' % k, sixth_ok
    return 'yes', sixth_ok


def run(pilot=False):
    t0 = time.time()
    out = {}
    w = World()
    # --- the internal table from the two pure missing classes on one six (local numbering)
    local = {}
    for v in (0, 1):
        h, names = w.local_start(v)
        for k, (a, b) in enumerate([(1, 2), (3, 4), (5, 6), (7, 13)], 1):
            h, names = w.pay(h, names, a, b, 6 * k + 1)
            assert h
        local[v] = (h, names)
    assert local[0][1] == local[1][1]
    lnames = local[0][1]
    pairs = list(combinations(sorted(lnames), 2))
    if pilot:
        pairs = [(14, 19), (8, 14)] + pairs[:6]
    ltail = [(9, 15), (10, 11), (43, 44), (45, 46), (47, 49), (48, 55)]
    rows = {}
    for p in pairs:
        res = []
        for v in (0, 1):
            h, names = local[v]
            h1, n1 = w.pay(h, names, p[0], p[1], 31)
            if not h1:
                res.append('absent'); continue
            if set(p) & {9, 15}:
                res.append('spent6'); continue
            hh, nn, r = h1, n1, 'yes'
            for k, (a, b) in enumerate(ltail, 6):
                if a not in nn or b not in nn:
                    r = 'spent7'; break
                hh, nn = w.pay(hh, nn, a, b, 6 * k + 1)
                if not hh:
                    r = 'refused%d' % k; break
            res.append(r)
        rows[p] = tuple(res)
        w.dd.clear_memos()
    from collections import Counter
    cnt = Counter(rows.values())
    out['local'] = dict(pairs=len(rows), counts={f'{a}|{b}': c for (a, b), c in sorted(cnt.items())},
                        groups={f'{a}|{b}': c for (a, b), c in sorted(Counter(
                            (''.join(sorted('ABCD'[(x - 7) // 6] for x in p)), r) for p, r in rows.items()
                            for _ in [0] if True).items(), key=str)[:0]})
    out['local_rows'] = {f'{p[0]},{p[1]}': r for p, r in rows.items()}
    out['t_local'] = round(time.time() - t0, 1)
    # --- the two actual openings from the seed
    res = {}
    for branch in ('clear', 'copy'):
        w = World()
        h, names, steps, prob = prepare(w, branch, with_prices=not pilot)
        assert len(names) == 56
        adj = w.menu(h, names)
        e = sum(1 for x in adj if adj[x])
        offers = sum(len(s) for s in adj.values()) // 2
        comps = w.parts(adj)
        # every legal fifth pair, literal suffix
        legal_pairs = sorted((a, b) for a in adj for b in adj[a] if a < b)
        if pilot:
            legal_pairs = [p for p in legal_pairs if p in [(64, 69), (58, 64), (69, 70), (1, 3)]] + legal_pairs[:4]
        outcome = {}
        for p in legal_pairs:
            outcome[p] = suffix_outcome(w, h, names, p)
            w.dd.clear_memos()
        res[branch] = dict(h=h, names=names, adj=adj, e=e, offers=offers, comps=comps,
                           outcome=outcome, steps=steps, prob=prob, w=w)
        out[branch] = dict(prefix_price=str(prob), steps=steps, eligible=e, offers=offers,
                           parts=[(len(c), comp) for c, comp in comps],
                           part_names=[c for c, _ in comps],
                           t=round(time.time() - t0, 1))
        print(branch, out[branch]['parts'], offers, round(time.time() - t0, 1), file=sys.stderr, flush=True)
    # --- prices and scores
    for branch in ('clear', 'copy'):
        r = res[branch]
        adj, outcome = r['adj'], r['outcome']
        P = {p: World.price(adj, *p) for p in outcome}
        assert sum(P.values()) == 1 or pilot
        tot = Counter()
        mass = {}
        def add(tag, p):
            tot[tag] += 1
            mass[tag] = mass.get(tag, Q(0)) + P[p]
        for p, (o, s6) in outcome.items():
            add('all', p)
            add('all ' + o, p)
            internal = p[0] in INTERNAL and p[1] in INTERNAL
            lp = (p[0] - 50, p[1] - 50)
            if internal:
                add('internal', p)
                add('internal ' + o, p)
                lr = rows.get(lp)
                if lr is not None:
                    # outcome at the actual opening must match the local entrance table
                    want = lr[0] if branch == 'clear' else lr[1]
                    add('local agrees' if want == o else 'local disagrees', p)
                    if lr[1] == 'yes':
                        add('mark_odd', p)
                    if lr[0] == 'yes':
                        add('mark_both', p)
                    if lr[0] == 'absent':
                        add('new internal', p)
                        if lr[1] == 'yes':
                            add('new mark', p)
            if o.startswith('spent7'):
                add('spent7 sixth legal' if s6 else 'spent7 sixth refused', p)
        out[branch]['counts'] = dict(tot)
        out[branch]['mass'] = {k: str(v) for k, v in mass.items()}
        internal_mass = mass.get('internal', Q(0))
        if internal_mass:
            out[branch]['mark_odd_given_internal'] = str(mass.get('mark_odd', Q(0)) / internal_mass)
        # six-name explanation
        six = {58, 59, 60, 61, 62, 65}
        pred_ok = all((o == 'yes') == ((not set(p) & six) or set(p) == {58, 62})
                      for p, (o, _) in outcome.items())
        out[branch]['six_name_rule_holds'] = pred_ok
    # --- shared offers under the match 27 <-> 17
    if not pilot:
        mp = lambda x: 17 if x == 27 else x
        cl, co = res['clear']['outcome'], res['copy']['outcome']
        shared = [p for p in cl if tuple(sorted(map(mp, p))) in co]
        agree = sum(cl[p][0] == co[tuple(sorted(map(mp, p)))][0] for p in shared)
        lost = [p for p in cl if tuple(sorted(map(mp, p))) not in co]
        out['shared'] = dict(shared=len(shared), agree=agree, clear_offers_not_on_copy=len(lost),
                             new_on_copy=len(co) - len(shared))
    out['seconds'] = round(time.time() - t0, 1)
    return out, res


if __name__ == '__main__':
    pilot = '--pilot' in sys.argv
    out, res = run(pilot)
    print(json.dumps(out, indent=1, default=str))
