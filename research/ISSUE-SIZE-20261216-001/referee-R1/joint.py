"""Exact joint recursion: draw from table H, watch whether the same payment record stays
possible from table J. D_n = P_H(some prefix of length <= n is impossible under J).

State: independent factors (blocks of groups on which both tables factor), each with an
H table and a J table. A block whose two tables are identical and whose names are all
eligible is folded into a counter K of common mass (it is served with probability
K/e and then grows by q-2); FOLD=False keeps them explicit to test that shortcut.
"""
from fractions import Fraction as Q
from itertools import permutations, product as iproduct
import numpy as np
import wt

FOLD = True
STATS = {'partial_common': 0, 'nonproduct': 0}


def canon(sizes, TH, TJ):
    g = len(sizes)
    inv = []
    for a in range(g):
        inv.append((sizes[a], wt.proj(TH, (a,)).tobytes(), wt.proj(TJ, (a,)).tobytes()))
    order = sorted(range(g), key=lambda a: inv[a])
    # tie classes
    classes = []
    for a in order:
        if classes and inv[classes[-1][0]] == inv[a]:
            classes[-1].append(a)
        else:
            classes.append([a])
    best = None
    choices = [list(permutations(c)) for c in classes]
    n = 1
    for c in choices:
        n *= len(c)
    if n > 720:
        choices = [[tuple(c)] for c in classes]
    for combo in iproduct(*choices):
        perm = [a for c in combo for a in c]
        key = (TH.transpose(perm).tobytes(), TJ.transpose(perm).tobytes())
        if best is None or key < best[0]:
            best = (key, perm)
    perm = best[1]
    s2 = tuple(sizes[a] for a in perm)
    return (s2, TH.transpose(perm).copy(), TJ.transpose(perm).copy())


def key_of(f):
    s, TH, TJ = f
    return (s, TH.tobytes(), TJ.tobytes())


def split(sizes, TH, TJ):
    """factor a joint block; return (factors, dK) with common complete blocks folded"""
    LH, dH, eH = wt.menu(TH, sizes)
    LJ, dJ, eJ = wt.menu(TJ, sizes)
    g = len(sizes)
    blocks = wt.join(wt.components(LH, sizes), wt.components(LJ, sizes), g)
    if not (wt.is_product(TH, blocks) and wt.is_product(TJ, blocks)):
        STATS['nonproduct'] += 1
        blocks = [list(range(g))]
    out, dK = [], 0
    for bl in blocks:
        s = [sizes[a] for a in bl]
        th, tj = wt.proj(TH, bl), wt.proj(TJ, bl)
        # proj keeps original axis order of bl (bl sorted)
        if FOLD and np.array_equal(th, tj):
            elig = [dH[a] > 0 for a in bl]
            if all(elig):
                dK += sum(s)
                continue
            if not any(elig):
                continue          # inert: never served, never changes
            STATS['partial_common'] += 1
        out.append(canon(s, th, tj))
    return out, dK


class Rec:
    def __init__(self, q):
        self.q = q
        self.memo = {}

    def D(self, factors, K, n):
        if n == 0:
            return Q(0)
        key = (tuple(sorted(key_of(f) for f in factors)), K, n)
        if key in self.memo:
            return self.memo[key]
        menus = []
        eH = K
        anyJ = K > 0
        for f in factors:
            s, TH, TJ = f
            LH, dH, ef = wt.menu(TH, s)
            menus.append((LH, dH))
            eH += ef
            if not anyJ:
                LJ, dJ, eJ = wt.menu(TJ, s)
                anyJ = eJ > 0
        if eH == 0:
            res = Q(1) if anyJ else Q(0)   # a stop record is a distinction iff J could go on
            self.memo[key] = res
            return res
        res = Q(0)
        if K:
            res += Q(K, eH) * self.D(factors, K + self.q - 2, n - 1)
        for k, f in enumerate(factors):
            s, TH, TJ = f
            LH, dH = menus[k]
            rest = factors[:k] + factors[k + 1:]
            for a in range(len(s)):
                for b in range(a, len(s)):
                    if not LH[a, b]:
                        continue
                    p = wt.class_prob(LH, dH, eH, s, a, b)
                    if not wt.legal(TJ, s, a, b):
                        res += p
                        continue
                    nH, ns, _ = wt.pay(TH, s, a, b, self.q)
                    nJ, ns2, _ = wt.pay(TJ, s, a, b, self.q)
                    new, dK = split(ns, nH, nJ)
                    res += p * self.D(rest + new, K + dK, n - 1)
        self.memo[key] = res
        return res


def start_symmetric(m, bH, bJ, q):
    TH = wt.symmetric(m, {w for w in range(m + 1) if w % 2 == bH})
    TJ = wt.symmetric(m, {w for w in range(m + 1) if w % 2 == bJ})
    return split([m], TH, TJ)


def start_tables(TH, TJ, sizes):
    return split(list(sizes), TH, TJ)
