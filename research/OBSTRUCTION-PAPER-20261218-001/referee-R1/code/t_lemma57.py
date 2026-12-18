"""Lemma 5.7 against exact allowed shares on random systems that are not histories.

Wider than the draft's own test: knots of 3 to 8 places; knots in R with any rule that allows only odd rows and
constant rows (row rules, not only count rules: W0-like, O, one constant only, random subsets of odd rows); knots
outside R with arbitrary random row rules (K2 or not); names with one to four holders; any spent set (one-holder
names included).  The bound is minimised over every subset R of the eligible knots (o_v >= 2).
"""
import math
import random
import sys
from itertools import combinations

from eng import System, rank2

rng = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
COUNT = int(sys.argv[2]) if len(sys.argv) > 2 else 1500


def odd_const_rows(n):
    return [r for r in range(1 << n) if bin(r).count('1') % 2 == 1], [0, (1 << n) - 1]


def r_rule(n):
    odd, const = odd_const_rows(n)
    kind = rng.random()
    if kind < 0.45:
        return frozenset(odd + const)
    if kind < 0.6:
        return frozenset(odd)
    if kind < 0.75:
        return frozenset(odd + [rng.choice(const)])
    keep = [r for r in odd if rng.random() < 0.8]
    return frozenset(keep + [c for c in const if rng.random() < 0.7])


def any_rule(n):
    if rng.random() < 0.5:
        W = {m for m in range(n + 1) if rng.random() < 0.6}
        return frozenset(r for r in range(1 << n) if bin(r).count('1') in W)
    return frozenset(r for r in range(1 << n) if rng.random() < 0.6)


def eligible_rule(rule, n):
    return all(bin(r).count('1') % 2 == 1 or r in (0, (1 << n) - 1) for r in rule)


def random_system():
    K = rng.randint(1, 6)
    size = [rng.randint(3, 8) for _ in range(K)]
    knots = [[] for _ in range(K)]
    nxt = 0
    for _ in range(rng.randint(0, 12)):
        h = rng.randint(2, min(4, K)) if K >= 2 else 1
        hs = rng.sample(range(K), h)
        if all(len(knots[v]) < size[v] for v in hs):
            for v in hs:
                knots[v].append(nxt)
            nxt += 1
    for v in range(K):
        while len(knots[v]) < size[v]:
            knots[v].append(nxt)
            nxt += 1
    for k in knots:
        rng.shuffle(k)
    rules = [r_rule(size[v]) if rng.random() < 0.75 else any_rule(size[v]) for v in range(K)]
    names = list(range(nxt))
    spent = set(rng.sample(names, rng.randint(0, min(12, len(names)))))
    return knots, rules, spent, size


def bound(st, knots, rules, size):
    K = len(knots)
    own = [0] * K
    for n in st.avail:
        h = st.holders(n)
        if len(h) == 1:
            own[h[0]] += 1
    cand = [v for v in range(K) if own[v] >= 2 and eligible_rule(rules[v], size[v])]
    cols = [sum(1 << v for v in st.holders(n)) for n in st.spent]
    best, bestR = 0.0, ()
    for r in range(1, len(cand) + 1):
        for R in combinations(cand, r):
            m = sum(1 << v for v in R)
            chk = len(R) - rank2([c & m for c in cols])
            val = -chk + sum(math.log2(1 + 2.0 ** (2 - own[v])) for v in R)
            if val < best:
                best, bestR = val, R
    return best, bestR, own


done = worst = 0
worst_ratio = -1e9
tight = 0
nontrivial = 0
while done < COUNT:
    knots, rules, spent, size = random_system()
    st = System(knots, rules, spent)
    if st.L > 20 or st.S > 12:
        continue
    a = float(st.share())
    lb, R, own = bound(st, knots, rules, size)
    if lb < 0:
        nontrivial += 1
    if a > 0:
        ratio = math.log2(a) - lb
        if ratio > worst_ratio:
            worst_ratio = ratio
        if abs(ratio) < 1e-9 and lb < 0:
            tight += 1
    assert a <= 2 ** lb * (1 + 1e-9), ('COUNTEREXAMPLE', knots, [sorted(r) for r in rules], spent, a, lb, R)
    done += 1
print(f"Lemma 5.7: {done} random systems (seed {sys.argv[1] if len(sys.argv) > 1 else 1}), bound below 1 at "
      f"{nontrivial}; no counterexample; max log2(a) - log2(bound) = {worst_ratio:.4f}; tight (nontrivial) at {tight}.")
