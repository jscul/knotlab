"""Referee R1: the law words.py against literal tables, written from the definition in FOUR-RECEIVERS
turnover.md ("Proof of prediction 8"):  (s, z) is missing after a payment of x, y exactly when z is
mixed and (s, p) was missing for both fillings p of (x, y) with parity 1 + parity(z).  The seed
misses the words on 1..8 with two, four or six ones.  A payment is legal when something is missing
after it.  Words are integers, bit k = the k-th living name in increasing order (fresh names are
larger than every living name, so they take the top bits).

Compared on every state: the whole word set; the legality of every pair by "two missing words
differ exactly at x and y" (equivalent to a nonempty literal update, since mixed sixes of both
parities exist) against the law's menu; degrees and the eligible count; weights() of each intact
issued six.  The full literal update is compared with pay() on every legal pair at states of at most
12 names and on 12 drawn legal pairs (random.Random(1)) at 16 names; not at 20 names.
States: the seed; every pair paid at the seed (28); the seed's four-doubles route and the opening's
route, three payments each; five random legal routes of three payments (random.Random(7)).
"""
from itertools import combinations
import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402

law = core.law
OUT = Path(__file__).resolve().parent.parent / 'out'
T0 = time.time()
MIXED6 = [z for z in range(64) if 0 < bin(z).count('1') < 6]


def lit_seed():
    return tuple(range(1, 9)), frozenset(w for w in range(256) if bin(w).count('1') in (2, 4, 6))


def lit_pay(names, W, x, y, first):
    ix, iy = names.index(x), names.index(y)
    keep = [k for k in range(len(names)) if k not in (ix, iy)]
    by = {}
    for w in W:
        s = 0
        for j, k in enumerate(keep):
            s |= ((w >> k) & 1) << j
        by.setdefault(s, set()).add(((w >> ix) & 1, (w >> iy) & 1))
    P = {0: {(0, 1), (1, 0)}, 1: {(0, 0), (1, 1)}}      # P(v): the two fillings of parity 1 + v
    r = len(keep)
    W2 = set()
    for s, f in by.items():
        for z in MIXED6:
            if P[bin(z).count('1') % 2] <= f:
                W2.add(s | (z << r))
    return tuple(n for n in names if n not in (x, y)) + tuple(range(first, first + 6)), frozenset(W2)


def bdd_words(h):
    names = tuple(sorted(law.labels(h)))
    pos = {n: k for k, n in enumerate(names)}
    out = set()
    st = [(h, 0)]
    while st:
        n, acc = st.pop()
        if n == 0:
            continue
        if n == 1:
            out.add(acc)
            continue
        i, a, b = law.nodes[n]
        st.append((a, acc))
        st.append((b, acc | (1 << pos[i])))
    return names, frozenset(out)


def compare(h, names, W, first, tag, rows, rng):
    bn, bw = bdd_words(h)
    same_words = (bn == names and bw == W)
    adj, d, e, _ = law.menu(h)
    legal = {}
    for i, j in combinations(range(len(names)), 2):
        m = (1 << i) | (1 << j)
        legal[(names[i], names[j])] = any((w ^ m) in W for w in W)
    same_menu = all(bool(adj[x] >> y & 1) == v for (x, y), v in legal.items())
    deg = {n: sum(v for p, v in legal.items() if n in p) for n in names}
    same_deg = all(d[n] == deg[n] for n in names) and e == sum(v > 0 for v in deg.values())
    pairs = list(legal)
    if len(names) > 16:
        pairs = []          # 20 names: words, menu, degrees and weights only (the update would make 24-name sets)
    elif len(names) > 12:
        pairs = rng.sample(pairs, min(12, len(pairs)))
    same_pay = True
    for x, y in pairs:
        n2, W2 = lit_pay(names, W, x, y, first)
        hb = law.pay(h, x, y, first)
        same_pay &= (bool(W2) == legal[(x, y)]) and (bdd_words(hb) == (n2, W2) if W2 else hb == 0)
    same_w = True
    for k in range(1, (first - 9) // 6 + 1):
        S6 = core.six(k)
        if set(S6) <= set(names):
            idx = [names.index(x) for x in S6]
            lw = sorted({sum((w >> i) & 1 for i in idx) for w in W})
            same_w &= (lw == law.weights(h, S6[0]))
    rows.append(dict(state=tag, names=len(names), words=len(W), legal_pairs=sum(legal.values()),
                     pay_pairs_checked=len(pairs), words_equal=same_words, menu_equal=same_menu,
                     degrees_equal=same_deg, pay_equal=same_pay, weights_equal=same_w))
    return same_words and same_menu and same_deg and same_pay and same_w


def main():
    rows, ok = [], True
    rng = random.Random(1)
    h = law.seed()
    names, W = lit_seed()
    ok &= compare(h, names, W, 9, 'seed', rows, rng)
    for x, y in combinations(range(1, 9), 2):
        n1, W1 = lit_pay(names, W, x, y, 9)
        ok &= compare(law.pay(h, x, y, 9), n1, W1, 15, 'seed+(%d,%d)' % (x, y), rows, rng)
    routes = [('doubles', [(1, 2), (3, 4), (5, 6)]), ('opening', [(1, 2), (3, 9), (4, 10)])]
    r7 = random.Random(7)
    for r in range(5):
        hh, nn, WW, route = h, names, W, []
        for k in range(3):
            f = 9 + 6 * k
            legal = [p for p in combinations(nn, 2) if lit_pay(nn, WW, p[0], p[1], f)[1]] if k < 2 else None
            if k == 2:
                legal = [(nn[i], nn[j]) for i, j in combinations(range(len(nn)), 2)
                         if any((w ^ ((1 << i) | (1 << j))) in WW for w in WW)]
            p = r7.choice(legal)
            route.append(p)
            hh = law.pay(hh, p[0], p[1], f)
            nn, WW = lit_pay(nn, WW, p[0], p[1], f)
        routes.append(('random%d' % r, route))
    for tag, route in routes:
        hh, nn, WW = h, names, W
        for k, (x, y) in enumerate(route):
            f = 9 + 6 * k
            hh = law.pay(hh, x, y, f)
            nn, WW = lit_pay(nn, WW, x, y, f)
            ok &= compare(hh, nn, WW, f + 6, '%s[%d] (%d,%d)' % (tag, k + 1, x, y), rows, rng)
        print(tag, round(time.time() - T0), flush=True)
    out = dict(all_agree=bool(ok), states=len(rows), rows=rows, seconds=round(time.time() - T0, 1),
               largest_words=max(r['words'] for r in rows))
    (OUT / 'lawcheck.json').write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != 'rows'}))


if __name__ == '__main__':
    main()
