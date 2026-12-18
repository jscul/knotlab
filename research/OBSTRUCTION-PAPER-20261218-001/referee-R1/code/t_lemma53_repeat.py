"""Lemma 5.3 when a knot may hold a name at two places (outside the program's systems).  Checks count holdings with
multiplicity ("an even number of times"); rich = five or more distinct available names held by that knot alone."""
import random
import eng
from eng import rank2

class RSystem(eng.System):
    def __init__(self, knots, rules, spent):
        self.knots = [tuple(k) for k in knots]
        self.rules = list(rules)
        names = sorted({n for k in self.knots for n in k})
        self.spent = sorted(set(spent) & set(names))
        self.avail = [n for n in names if n not in set(self.spent)]
        self.L, self.S = len(self.avail), len(self.spent)
        self.ai = {n: i for i, n in enumerate(self.avail)}
        self.si = {n: i for i, n in enumerate(self.spent)}
        self._allowed = None

def rows_W0(n):
    return frozenset(r for r in range(1 << n) if bin(r).count('1') % 2 == 1 or r in (0, (1 << n) - 1))

rng = random.Random(53)
hit = done = fails = 0
ex = None
while done < 3000:
    K = rng.randint(1, 3)
    knots = []
    nxt = 0
    shared = list(range(100, 100 + rng.randint(0, 4)))
    for v in range(K):
        k = []
        for s in shared:
            if rng.random() < 0.6: k.append(s)
        while len(k) < 8:
            if rng.random() < 0.3 and k and len(k) <= 6:
                k.append(rng.choice(k))       # a name held twice by this knot
            else:
                k.append(nxt); nxt += 1
        knots.append(k[:8])
    names = sorted({n for k in knots for n in k})
    spent = set(n for n in names if rng.random() < 0.25)
    st = RSystem(knots, [rows_W0(8)] * K, spent)
    if st.L > 20 or st.L < 2:
        continue
    own = [0] * K
    for n in st.avail:
        hs = [v for v in range(K) if n in knots[v]]
        if len(hs) == 1:
            own[hs[0]] += 1
    rich = [v for v in range(K) if own[v] >= 5]
    # checks with multiplicity: lam . (count of n at v mod 2) = 0 for every spent n
    cols = [sum((knots[v].count(n) % 2) << v for v in rich) for n in st.spent]
    r = len(rich) - rank2(cols)
    done += 1
    if r >= 2:
        hit += 1
        av = st.avail
        bad = [(x, y) for i, x in enumerate(av) for y in av[i + 1:] if not st.l1(x, y)]
        if bad:
            fails += 1
            ex = ex or (knots, sorted(spent), bad[:3])
print(f"Lemma 5.3 with names held twice by one knot: {done} systems, condition met at {hit}, menu incomplete at {fails}"
      + (f"; first: knots {ex[0]}, spent {ex[1]}, illegal pairs {ex[2]}" if ex else ""))
