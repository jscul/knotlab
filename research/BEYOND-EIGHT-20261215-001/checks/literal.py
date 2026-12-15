"""Single-word joins and anonymous record checks, without incidence rules."""
import json
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb
import sys

O4 = 4, {2}
O6 = 6, {2, 4}
O8 = 8, {2, 4, 6}
F8 = 8, {0, 2, 6, 8}


def seed(law):
    n, f = law
    return tuple(range(1, n+1)), {x for x in range(1 << n) if x.bit_count() in f}


def marks(names):
    return {p: sum(1 << names.index(i) for i in p) for p in combinations(names, 2)}


def pay(state, p, law):
    names, H = state
    n, f = law
    i, j = sorted(names.index(a) for a in p)
    rest = tuple(a for a in names if a not in p)
    last = names[-1]
    out = rest + tuple(range(last+1, last+n-1))
    # For the histories below the last issued name is always present before a payment.
    def insert(x, k, bit):
        return (x & ((1 << k)-1)) + (bit << k) + ((x >> k) << (k+1))

    def permit(t, b):
        return t+b.bit_count() not in f

    rows = set()
    for x in range(1 << len(rest)):
        allowed_old = [b for b in range(4) if insert(insert(x, i, b & 1), j, b >> 1) not in H]
        if len(allowed_old) > 2:
            continue
        for u in range(1 << (n-2)):
            if not any(permit(u.bit_count(), b) for b in allowed_old):
                rows.add(x | (u << len(rest)))
    return out, rows


def reading(state):
    names, H = state
    m = marks(names)
    stable = {p: {x for x in H if x ^ mask in H} for p, mask in m.items()}
    S = {p for p in m if stable[p]}
    I = {(p, q) for p, q in combinations(m, 2)
         if any(x ^ m[p] ^ m[q] not in H for x in stable[p] & stable[q])}
    return S, I


def values(state, p):
    names, H = state
    m = marks(names)[p]
    unequal = [x for x in H if x & m not in (0, m)]
    return [str(Fraction(sum(x ^ m not in H for x in unequal), len(H))),
            (1 << (len(names)-1))-len(unequal)]


def prices(state, uniform_pair=False):
    # For a next rule with both full sections, offers are exactly S.
    names, H = state
    menu = [p for p, m in marks(names).items() if any(x ^ m in H for x in H)]
    deg = Counter(i for p in menu for i in p)
    if uniform_pair:
        return {p: Fraction(1, len(menu)) for p in menu}
    return {p: sum(Fraction(1, deg[i]*len(deg)) for i in p) for p in menu}


def odds(menu, pool):
    assert sum(menu.values()) == 1
    return sum(w for p, w in menu.items() if set(p) <= set(pool))


def sign():
    states, boundary, rows = [], [], []
    for h in (0, 1):
        start = seed((4, {h, h+2, 4} if not h else {1, 3}))
        f = pay(start, (1, 2), O4)
        boundary.append(reading(f))
        actual = [p for p in marks(f[0]) if pay(f, p, O4)[1]]
        assert actual == ([] if h else [(3, 4)])
        a = pay(pay(start, (1, 2), O6), (3, 5), O6)
        names, H = a
        assert names == (4, 6, 7, 8, 9, 10, 11, 12)
        assert H == {x for x in range(256) if (x & 14) not in (0, 14)
                     and x >> 4 not in (0, 15) and x.bit_count() % 2 == h}
        assert len(H) == 84 and len(prices(a)) == 28
        row = values(a, (4, 6))
        assert row == [['4/21', 88], ['1/7', 84]][h]
        states.append(a)
        rows.append(dict(h=h, d_C=row, O4_menu=actual))
    assert {x ^ 1 for x in states[0][1]} == states[1][1]
    assert reading(states[0]) == reading(states[1])
    assert boundary[0] == boundary[1] == ({(3, 4), (5, 6)}, set())
    assert len(reading(seed(O4))[0]) == 6
    assert not any(pay(seed(O4), p, O4)[1] for p in marks(seed(O4)[0]))
    return rows


def frozen():
    a = pay(pay(seed(F8), (1, 2), F8), (3, 9), F8)
    names, H = a
    assert len(H) == 28
    assert H == {x for x in range(1 << 16) if x & 31 in (0, 31) and x >> 5 & 31 in (0, 31)
                 and min((x >> 10).bit_count(), 6-(x >> 10).bit_count()) == ((x ^ x >> 5) & 1)}
    S, I = reading(a)
    assert S == set(combinations(names[-6:], 2))
    assert I == {(p, q) for p, q in combinations(sorted(S), 2) if set(p) & set(q)}
    assert values(a, (4, 5)) == ['0', 32768] and values(a, (4, 10)) == ['6/7', 32744]
    return dict(words=len(H), supports=len(S), interference=len(I), within=values(a, (4, 5)),
                across=values(a, (4, 10)))


def seed_record():
    out = []
    for law in (F8, O8):
        opening = seed(law)
        S, I = reading(opening)
        assert len(S) == 28 and len(I) == comb(28, 2)
        assert all(values(opening, p)[0] == '0' for p in S)
        # Seed symmetry and symmetry within the six old survivors.
        a = pay(opening, (1, 2), O8)
        b = pay(a, (3, 4), O8)
        p = odds(prices(a), range(3, 9))
        q = odds(prices(b), range(15, 21))
        if law == F8:
            assert b[1] == {x for x in range(1 << 16) if x & 15 in (0, 15)
                            and (x >> 4 & 63).bit_count() in (2, 4)
                            and (x >> 10).bit_count() in (2, 4)}
        assert (p, q) == (Fraction(15, 66), Fraction(1, 2 if law == F8 else 8))
        out.append(dict(seed=sorted(law[1]), C=values(opening, (1, 2))[1], first_words=len(a[1]),
                        second_words=len(b[1]), menus=[len(prices(v)) for v in (a, b)],
                        probability=str(p*q)))
    return out


def draw(pilot=False):
    a = seed(O6)
    for p in [(1, 2), (3, 7), (4, 5)]:
        a = pay(a, p, O6)
    x, y = prices(a), prices(a, True)
    assert len(x) == 34 and odds(x, a[0][-4:]) == Fraction(1, 3)
    assert odds(y, a[0][-4:]) == Fraction(3, 17)
    totals = [0, 0]
    terms = Counter()
    for p in x:
        b = pay(a, p, O6)
        for i, dist in enumerate((x, y)):
            d = odds(prices(b, bool(i)), b[0][-4:])
            totals[i] += d * dist[p]
            terms[str((i, str(dist[p]), str(d)))] += 1
        if pilot:
            break
    return dict(source_first=str(totals[0]), pair_uniform=str(totals[1]), terms=terms)


if __name__ == '__main__':
    if sys.argv[1:] == ['pilot']:
        print(sign(), draw(True))
    else:
        print(json.dumps(dict(sign=sign(), frozen=frozen(), seeds=seed_record(), draw=draw()),
                         indent=2, sort_keys=True))
