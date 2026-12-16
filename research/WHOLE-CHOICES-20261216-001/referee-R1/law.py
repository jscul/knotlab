"""Independent referee implementation of the law, written from the stated definitions.

A table is a boolean array of length 2**n: entry x is True when the word x is
MISSING. Bit i of x is the letter on position i. A payment on positions a, b with
q fresh names forgets a and b, keeps the other positions in their order and appends
the q fresh names at the end.

Rule at a payment: (s, y) is missing afterwards exactly when y is mixed and (s, p) was
missing for both payer fillings p whose parity is 1 + parity(y).
"""
from fractions import Fraction as Fr
from itertools import combinations
import numpy as np

_PC = {}


def popcount(n):
    """Array of popcounts of 0..2**n-1 (cached)."""
    if n not in _PC:
        x = np.arange(1 << n, dtype=np.uint32)
        c = np.zeros(1 << n, dtype=np.uint8)
        while True:
            nz = x != 0
            if not nz.any():
                break
            c += (x & 1).astype(np.uint8)
            x >>= 1
        _PC[n] = c
    return _PC[n]


def seed(m, k):
    pc = popcount(m).astype(int)
    return (pc >= k) & (pc <= m - k) & ((pc - k) % 2 == 0)


def pair_parts(T, n, a, b):
    """E0[s]: (s,00) and (s,11) missing; E1[s]: (s,01) and (s,10) missing.
    s indexes the other positions in their order."""
    arr = T.reshape([2] * n)
    arr2 = np.moveaxis(arr, [n - 1 - a, n - 1 - b], [n - 2, n - 1])
    E0 = (arr2[..., 0, 0] & arr2[..., 1, 1]).reshape(-1)
    E1 = (arr2[..., 0, 1] & arr2[..., 1, 0]).reshape(-1)
    return E0, E1


def pay(T, n, a, b, q):
    assert q >= 4 and q % 2 == 0 and a != b
    E0, E1 = pair_parts(T, n, a, b)
    pc = popcount(q).astype(int)
    y = np.arange(1 << q)
    mixed = (y != 0) & (y != (1 << q) - 1)
    me = mixed & (pc % 2 == 0)
    mo = mixed & (pc % 2 == 1)
    out = np.outer(me, E1) | np.outer(mo, E0)
    return out.reshape(-1), n - 2 + q


def legal(T, n, a, b):
    t = (1 << a) | (1 << b)
    idx = np.arange(1 << n)
    return bool((T & T[idx ^ t]).any())


def offers_gather(T, n):
    idx = np.arange(1 << n)
    out = []
    for a, b in combinations(range(n), 2):
        t = (1 << a) | (1 << b)
        if (T & T[idx ^ t]).any():
            out.append((a, b))
    return out


def offers(T, n):
    """Pairs (a, b) on which two missing words differ alone."""
    out = []
    for a, b in combinations(range(n), 2):
        E0, E1 = pair_parts(T, n, a, b)
        if E0.any() or E1.any():
            out.append((a, b))
    return out


def partner_counts(off, n):
    d = [0] * n
    for a, b in off:
        d[a] += 1
        d[b] += 1
    return d


def pair_prob(off, n, a, b):
    """Exact chance of the unordered pair under: uniform eligible first name,
    then uniform legal partner."""
    a, b = min(a, b), max(a, b)
    if (a, b) not in set(off):
        return Fr(0)
    d = partner_counts(off, n)
    e = sum(1 for x in d if x)
    return (Fr(1, d[a]) + Fr(1, d[b])) / e


def one_letter_erasure(T, n):
    idx = np.arange(1 << n)
    for i in range(n):
        if (T & T[idx ^ (1 << i)]).any():
            return False
    return True


def complement_invariant(T, n):
    return bool((T == T[::-1]).all())


def min_weight(T, n):
    pc = popcount(n)
    if not T.any():
        return None
    return int(pc[T].min())


def classes_of_mask(mask, n):
    return [i for i in range(n) if mask >> i & 1]


def decoder(T, n, h, count_only=False):
    """The stated decoder: from the weight-h missing words alone, try every partition of
    the positions into h nonempty even classes whose one-representative words are all
    missing; return the union of the words odd in every class.

    Pruning uses two conditions that every retained partition must satisfy (so the
    enumeration still covers every retained partition): two members of one class are
    partners among weight-h words (the two one-representative words choosing them differ
    on that pair alone), and two names in different classes are both ones in some
    weight-h missing word (a one-representative word choosing both)."""
    pc = popcount(n)
    Mmask = T & (pc == h)
    M = np.nonzero(Mmask)[0]
    idx = np.arange(1 << n)
    partner = [[False] * n for _ in range(n)]
    co = [[False] * n for _ in range(n)]
    for a, b in combinations(range(n), 2):
        t = (1 << a) | (1 << b)
        partner[a][b] = partner[b][a] = bool((Mmask & Mmask[idx ^ t]).any())
        co[a][b] = co[b][a] = bool(((M & t) == t).any())
    U = np.zeros(1 << n, dtype=bool)
    stats = dict(candidates=0, retained=0)
    retained = []

    def ok_with(cls_members, chosen):
        for c in chosen:
            for a in c:
                for b in cls_members:
                    if not co[a][b]:
                        return False
        return True

    def passes(Mcur, Xmask, prod, Smask, size):
        # Necessary condition, closed under taking subsets of the class: every choice of
        # one representative in each chosen class and in this class is the restriction
        # of a weight-h missing word with exactly one one in each of these classes.
        sel = pc[Mcur & Smask] == 1
        return len(np.unique(Mcur[sel] & (Xmask | Smask))) == prod * size

    def gen_classes(v, rest, Mcur, Xmask, prod, maxsize):
        cand = [u for u in rest if partner[v][u]]
        out = []

        def ext(cur, Smask, start):
            if len(cur) % 2 == 0:
                out.append((list(cur), Smask))
            if len(cur) >= maxsize:
                return
            for i in range(start, len(cand)):
                u = cand[i]
                if all(partner[u][w] for w in cur):
                    m2 = Smask | (1 << u)
                    if passes(Mcur, Xmask, prod, m2, len(cur) + 1):
                        cur.append(u)
                        ext(cur, m2, i + 1)
                        cur.pop()
        if passes(Mcur, Xmask, prod, 1 << v, 1):
            ext([v], 1 << v, 0)
        return out

    def rec(rest, left, chosen, Mcur, Xmask, prod_sizes):
        if not rest:
            if left == 0:
                stats['candidates'] += 1
                test(chosen)
            return
        if left == 0 or len(rest) < 2 * left:
            return
        v = rest[0]
        maxsize = len(rest) - 2 * (left - 1)
        for S, Smask in gen_classes(v, rest[1:], Mcur, Xmask, prod_sizes, maxsize):
            if left - 1 == 0 and len(S) != len(rest):
                continue
            sel = pc[Mcur & Smask] == 1
            Sset = set(S)
            rec([u for u in rest if u not in Sset], left - 1, chosen + [S], Mcur[sel],
                Xmask | Smask, prod_sizes * len(S))

    def test(chosen):
        D = np.array([0], dtype=np.int64)
        for c in chosen:
            bits = np.array([1 << u for u in c], dtype=np.int64)
            D = (D[:, None] + bits[None, :]).reshape(-1)
        if not Mmask[D].all():
            return
        stats['retained'] += 1
        retained.append([list(c) for c in chosen])
        if count_only:
            return
        # F: every word with odd sum in each class, generated class by class
        W = np.array([0], dtype=np.int64)
        for c in chosen:
            odd = []
            for sub in range(1, 1 << len(c)):
                if bin(sub).count('1') % 2:
                    odd.append(sum(1 << c[j] for j in range(len(c)) if sub >> j & 1))
            W = (W[:, None] + np.array(odd, dtype=np.int64)[None, :]).reshape(-1)
        U[W] = True

    rec(list(range(n)), h, [], M.astype(np.int64), 0, 1)
    return U, stats, retained


def product_of_tables(parts, n):
    """parts: list of (positions, table on those positions in that order). Returns
    the table on n positions equal to the product (positions must partition range(n))."""
    out = np.ones(1 << n, dtype=bool)
    seen = []
    for pos, tab in parts:
        seen += list(pos)
        out &= tab[_local_index(tuple(pos), n)]
    assert sorted(seen) == list(range(n))
    return out


_LOC = {}


def _local_index(pos, n):
    k = (pos, n)
    if k not in _LOC:
        if len(_LOC) > 20000:
            _LOC.clear()
        idx = np.arange(1 << n)
        loc = np.zeros(1 << n, dtype=np.int64)
        for j, p in enumerate(pos):
            loc |= ((idx >> p) & 1) << j
        _LOC[k] = loc
    return _LOC[k]


def parity_class(u, t):
    pc = popcount(u)
    return (pc % 2) == t
