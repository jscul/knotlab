"""Proposition 4.1, Lemma 5.3, Lemma 5.2's remark, Proposition 5.4, Proposition 3.5, Lemma 5.1 and Proposition 5.6,
each on systems of the referee's own making, most of them not histories."""
import math
import random
import sys
from itertools import combinations

import numpy as np

from eng import System, count_rule, rank2, in_span

W0 = frozenset({0, 1, 3, 5, 7, 8})
O = frozenset({1, 3, 5, 7})
R8 = count_rule(8, W0)
rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 7)


def rows_W0(n):
    return frozenset(r for r in range(1 << n) if bin(r).count('1') % 2 == 1 or r in (0, (1 << n) - 1))


# ---------------------------------------------------------------- Proposition 4.1 on random old systems (cap three)
def prop41(count):
    stats = {0: [0, 0, 0], 1: [0, 0, 0], 2: [0, 0, 0]}
    done = 0
    while done < count:
        K = rng.randint(1, 3)
        size = [rng.randint(3, 7) for _ in range(K)]
        knots = [[] for _ in range(K)]
        nxt = 0
        nh = {}
        for _ in range(rng.randint(0, 6)):
            hs = rng.sample(range(K), rng.randint(1, min(3, K)))
            if all(len(knots[v]) < size[v] for v in hs):
                for v in hs:
                    knots[v].append(nxt)
                nh[nxt] = len(hs)
                nxt += 1
        for v in range(K):
            while len(knots[v]) < size[v]:
                knots[v].append(nxt)
                nh[nxt] = 1
                nxt += 1
        rules = [rows_W0(size[v]) if rng.random() < 0.6 else
                 frozenset(r for r in range(1 << size[v]) if rng.random() < 0.7) for v in range(K)]
        # cap three: spent = names with three holders; also allow names with an extra holder outside (count only)
        extra = {n: rng.choice([0, 0, 1]) if nh[n] < 3 else 0 for n in nh}
        holders = {n: nh[n] + extra[n] for n in nh}
        spent = {n for n in nh if holders[n] >= 3}
        old = System(knots, rules, spent)
        if old.L < 2 or old.L > 13:
            continue
        x, y = rng.sample(old.avail, 2)
        fresh = list(range(nxt, nxt + 6))
        knots2 = knots + [[x, y] + fresh]
        spent2 = set(spent) | {z for z in (x, y) if holders[z] + 1 >= 3}
        new = System(knots2, rules + [R8], spent2)
        nsp = len(spent2) - len(spent)
        L1 = old.l1(x, y)
        L2 = bool(new.missing().any())
        nonempty = bool(old.missing().any())
        if nsp == 2:
            assert L1 == L2, ('4.1 both', knots, spent, x, y)
        elif nsp == 1:
            assert L2 == nonempty, ('4.1 one', knots, spent, x, y)
        else:
            assert L2, ('4.1 none', knots, spent, x, y)
        assert (not L1) or L2
        stats[nsp][0] += 1
        stats[nsp][1] += L1
        stats[nsp][2] += L2
        done += 1
    print(f"Prop 4.1 on {count} random cap-3 old systems (not histories; old knots of 3-7 places, W0-like or random "
          f"rules): spends two/one/none = {stats[2][0]}/{stats[1][0]}/{stats[0][0]}; every case as stated "
          f"(L1 holds {stats[2][1]}/{stats[1][1]}/{stats[0][1]}, L2 {stats[2][2]}/{stats[1][2]}/{stats[0][2]}).")


# ---------------------------------------------------------------- Lemma 5.3 on random systems, any holders
def lemma53(count):
    done = hit = 0
    while done < count:
        K = rng.randint(2, 4)
        size = [rng.randint(6, 8) for _ in range(K)]
        knots = [[] for _ in range(K)]
        nxt = 0
        for _ in range(rng.randint(0, 8)):
            hs = rng.sample(range(K), rng.randint(2, K))
            if all(len(knots[v]) < size[v] for v in hs):
                for v in hs:
                    knots[v].append(nxt)
                nxt += 1
        for v in range(K):
            while len(knots[v]) < size[v]:
                knots[v].append(nxt)
                nxt += 1
        names = list(range(nxt))
        multi = [n for n in names if sum(n in k for k in knots) >= 2]
        spent = set(rng.sample(multi, rng.randint(0, len(multi))))
        if rng.random() < 0.3:
            ones = [n for n in names if n not in multi]
            spent |= set(rng.sample(ones, rng.randint(0, min(3, len(ones)))))
        st = System(knots, [rows_W0(size[v]) for v in range(K)], spent)
        if st.L > 20 or st.L < 2:
            continue
        own = [0] * K
        for n in st.avail:
            h = st.holders(n)
            if len(h) == 1:
                own[h[0]] += 1
        rich = [v for v in range(K) if own[v] >= 5]
        m = sum(1 << v for v in rich)
        cols = [sum(1 << v for v in st.holders(n)) & m for n in st.spent]
        r = len(rich) - rank2(cols)
        done += 1
        if r >= 2:
            hit += 1
            av = st.avail
            for i, x in enumerate(av):
                for y in av[i + 1:]:
                    assert st.l1(x, y), ('Lemma 5.3 fails', knots, spent, x, y)
    print(f"Lemma 5.3 on {count} random systems (2-4 knots of 6-8 places, W0-like rows, names held by up to four "
          f"knots, any spent set): condition met at {hit}; menu complete at every one.")


# ---------------------------------------------------------------- Lemma 5.2's remark: two full knots sharing j names
def lemma52_remark(count):
    res = {}
    for j in range(0, 7):
        res[j] = [0, 0]
    done = 0
    while done < count:
        j = rng.randint(0, 6)
        k1 = list(range(8))
        k2 = list(range(8 - j, 16 - j))
        nxt = 16 - j
        knots = [k1, k2]
        spent = set()
        for _ in range(rng.randint(0, 2)):
            # another knot: a few available names from k1/k2 or fresh, the rest spent names shared with a fourth knot
            pass
        extra = rng.randint(0, 2)
        for e in range(extra):
            nsp = rng.randint(3, 7)
            nav = 8 - nsp
            avn = rng.sample(range(nxt + 8), nav)
            avn = [a if a < nxt else nxt + 100 + e * 10 + i for i, a in enumerate(avn)]
            spn = list(range(nxt + 200 + 20 * e, nxt + 200 + 20 * e + nsp))
            knots.append(list(dict.fromkeys(avn)) + spn)
            spent |= set(spn)
            # partner knot holding the same spent names and one fresh available name
            knots.append(spn + [nxt + 300 + e])
        knots = [k for k in knots]
        sizes = [len(k) for k in knots]
        st = System(knots, [rows_W0(s) for s in sizes], spent)
        if st.L > 20:
            continue
        # k1 and k2 must stay full: no name of theirs spent (none is)
        av = st.avail
        ok = all(st.l1(x, y) for i, x in enumerate(av) for y in av[i + 1:])
        res[j][0] += 1
        res[j][1] += ok
        if j <= 4:
            assert ok, ('Lemma 5.2 remark fails', j, knots, spent)
        done += 1
    print("Lemma 5.2's remark (two full W0 knots sharing j names, plus up to two more knot pairs, not histories): "
          + "; ".join(f"j={j}: complete at {res[j][1]} of {res[j][0]}" for j in res))


# ---------------------------------------------------------------- Proposition 5.4: full row rank on histories
def hist_random(cap, births):
    hold = {n: [0] for n in range(1, 9)}
    K = 1
    nxt = 9
    for b in range(births):
        av = [n for n, v in hold.items() if len(v) < cap]
        x, y = rng.sample(av, 2)
        hold[x].append(K)
        hold[y].append(K)
        for f in range(nxt, nxt + 6):
            hold[f] = [K]
        nxt += 6
        K += 1
    return hold, K


def prop54(count):
    n = 0
    for cap in range(2, 8):
        for t in range(count):
            hold, K = hist_random(cap, rng.randint(0, 60))
            av = [m for m, v in hold.items() if len(v) < cap]
            sp = [m for m, v in hold.items() if len(v) >= cap]
            cols_all = [sum(1 << v for v in hold[m]) for m in hold]
            cols_s = [sum(1 << v for v in hold[m]) for m in sp]
            assert rank2(cols_all) == K, ('full row rank fails', cap)
            c = K - rank2(cols_s)
            # codimension of the projection = rank([M_A|M_S]) - rank(M_S) = K - rank(M_S) = c
            n += 1
    # brute-force check of the L1 statement on small histories under O
    m = 0
    for t in range(150):
        cap = rng.randint(3, 5)
        hold, K = hist_random(cap, rng.randint(0, 2))
        knots = [[] for _ in range(K)]
        for nm, v in hold.items():
            for k in v:
                knots[k].append(nm)
        sp = {nm for nm, v in hold.items() if len(v) >= cap}
        st = System(knots, [count_rule(8, O)] * K, sp)
        if st.L > 20:
            continue
        miss = st.missing()
        A = int((~miss).sum())
        c = K - rank2([sum(1 << v for v in hold[x]) for x in sp])
        assert A == 2 ** (st.L - c), ('coset size', A, st.L, c)
        av = st.avail
        for i, x in enumerate(av):
            for y in av[i + 1:]:
                pred = True if c >= 2 else (len(hold[x]) % 2 == len(hold[y]) % 2)
                # with c = 1 the one check is all knots (K - rank = 1 ... computed directly below)
                if c == 1:
                    cols_s = [sum(1 << v for v in hold[z]) for z in sp]
                    lam = next(l for l in range(1, 1 << K) if all(bin(l & cc).count('1') % 2 == 0 for cc in cols_s))
                    hx = bin(lam & sum(1 << v for v in hold[x])).count('1') % 2
                    hy = bin(lam & sum(1 << v for v in hold[y])).count('1') % 2
                    pred = hx == hy
                assert st.l1(x, y) == pred, ('Prop 5.4 L1', hold, x, y)
        m += 1
    print(f"Prop 5.4: [M_A | M_S] has full row rank on {n} random histories at caps 2 to 7 (0 to 60 births, any births); "
          f"under O, allowed = 2^(L-c) and L1 = the stated rule on {m} small histories by brute force.")


# ---------------------------------------------------------------- Proposition 3.5 and Lemma 5.1
def prop35(count):
    n = 0
    for t in range(count):
        cap = rng.randint(2, 4)
        hold, K = hist_random(cap, rng.randint(0, 1))
        knots = [[] for _ in range(K)]
        for nm, v in hold.items():
            for k in v:
                knots[k].append(nm)
        names = sorted(hold)
        st = System(knots, [R8] * K, set(names))      # every name quantified: one allowed word iff joint states exist
        av = [nm for nm, v in hold.items() if len(v) < cap]
        x, y = rng.sample(av, 2)
        # count joint states by brute force over all names (names <= 14 before, 20 after)
        def joint(knots_):
            nm_ = sorted({a for k in knots_ for a in k})
            S0 = System(knots_, [R8] * len(knots_), set())
            return int(S0.allowed().sum()), nm_
        Z, nm0 = joint(knots)
        S0 = System(knots, [R8] * K, set())
        al = S0.allowed()
        idx = np.arange(1 << S0.L)
        xi, yi = S0.ai[x], S0.ai[y]
        Zeq = int((al & (((idx >> xi) & 1) == ((idx >> yi) & 1))).sum())
        fresh = list(range(1000, 1006))
        Z2, _ = joint(knots + [[x, y] + fresh])
        assert Z2 == 32 * Z + Zeq, (Z, Zeq, Z2)
        n += 1
    print(f"Prop 3.5: joint states after a birth = 32 Z + Z(x = y) on {n} random histories (caps 2-4, 0-1 births).")


def lemma51(count):
    for t in range(count):
        hold, K = hist_random(3, rng.randint(0, 80))
        T = sum(1 for v in hold.values() if len(v) == 2)
        S = sum(1 for v in hold.values() if len(v) >= 3)
        assert T + 2 * S == 2 * (K - 1)
        rho = rank2([sum(1 << v for v in hold[m]) for m in hold if len(hold[m]) >= 3])
        c = K - rho
        assert c == 1 + T // 2 + (S - rho) and T % 2 == 0
    print(f"Lemma 5.1: T + 2S = 2(K-1) and c = 1 + T/2 + (S - rho) on {count} random cap-3 histories (0-80 births).")


def prop56(count):
    for t in range(count):
        L = rng.randint(2, 12)
        allowed = np.array([rng.random() < rng.random() for _ in range(1 << L)])
        a = allowed.mean()
        x, y = rng.sample(range(L), 2)
        idx = np.arange(1 << L)
        miss = ~allowed
        pairs = int((miss & miss[idx ^ ((1 << x) | (1 << y))]).sum()) // 2
        A = int(allowed.sum())
        Ae = int((allowed & allowed[idx ^ ((1 << x) | (1 << y))]).sum())
        assert pairs * 2 == 2 ** L - 2 * A + Ae
        if a < 0.5:
            assert 2 ** (L - 1) * (1 - 2 * a) - 1e-9 <= pairs <= 2 ** (L - 1) * (1 - a) + 1e-9
    print(f"Prop 5.6: the identity and both bounds on {count} random tables.")


if __name__ == '__main__':
    what = sys.argv[1]
    {'41': lambda: prop41(600), '53': lambda: lemma53(500), '52': lambda: lemma52_remark(350),
     '54': lambda: prop54(150), '35': lambda: prop35(40), '51': lambda: lemma51(2000),
     '56': lambda: prop56(2000)}[what]()
