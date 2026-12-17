"""Independent referee code for BINARY-CHOICES-20261215-001.  Written from the definitions only.

Conventions.
* A rule is a boolean array R[p, y] of ALLOWED words, p in 0..3 the two payer letters
  (bit 0 = first payer slot, bit 1 = second payer slot), y in 0..2**q-1 the fresh word
  (bit j = fresh slot j).
* A batch of states on names (n0, ..., n_{k-1}) is a boolean array H of shape (B, 2**k):
  H[b, w] is True when word w is MISSING in start b; bit i of w is the letter of name i.
* forward() is the literal existential join: (s, y) is missing afterwards exactly when no
  payer filling p has (s, p) allowed before and (p, y) allowed by the rule.  It does not use
  the parity form (1) of the theorem.
* pull() is the theorem's backward step, written from binary.md: wholly old groups are
  carried, mixed groups and the payers merge into one old group W, conditions (2)-(3).
"""
from itertools import product, combinations
import numpy as np

FREE = 2


def parity(x):
    return bin(x).count('1') & 1


# ---------------------------------------------------------------- rules and profiles
def rule_from_missing(q, missing):
    """missing: set of (p, y) pairs.  Returns allowed array."""
    R = np.ones((4, 1 << q), dtype=bool)
    for p, y in missing:
        R[p, y] = False
    return R


def rule_k2(R):
    """Full one-letter erasures of the rule table: no two missing words differ in one letter."""
    q = R.shape[1].bit_length() - 1
    for p in range(4):
        for y in range(1 << q):
            if R[p, y]:
                continue
            for i in range(2):
                if not R[p ^ (1 << i), y]:
                    return False
            for j in range(q):
                if not R[p, y ^ (1 << j)]:
                    return False
    return True


def original_rule(q):
    """Allows every odd word and both constant words on 2+q letters."""
    R = np.zeros((4, 1 << q), dtype=bool)
    for p in range(4):
        for y in range(1 << q):
            w = p | (y << 2)
            if parity(w) == 1 or w == 0 or w == (1 << (q + 2)) - 1:
                R[p, y] = True
    return R


def pure_odd_rule(q):
    R = np.zeros((4, 1 << q), dtype=bool)
    for p in range(4):
        for y in range(1 << q):
            R[p, y] = parity(p) ^ parity(y) == 1
    return R


def profile(R):
    """f(y) = t exactly when the allowed payer set at y is the parity class C_t; else -1."""
    q = R.shape[1].bit_length() - 1
    out = []
    C = {0: {0, 3}, 1: {1, 2}}
    for y in range(1 << q):
        B = {p for p in range(4) if R[p, y]}
        out.append(0 if B == C[0] else 1 if B == C[1] else -1)
    return tuple(out)


def rule_from_profile(f, single_missing=None):
    """Realize a sign profile.  single_missing: optional dict y -> p, one missing payer word
    at an undefined fresh word (makes the raw table asymmetric in the payer slots)."""
    q = len(f).bit_length() - 1
    missing = set()
    for y, t in enumerate(f):
        if t >= 0:
            missing |= {(p, y) for p in range(4) if parity(p) != t}
        elif single_missing and y in single_missing:
            missing.add((single_missing[y], y))
    return rule_from_missing(q, missing)


def alternating_profiles(q):
    """All partial sign assignments toggling on every one-letter change inside their domain."""
    n = 1 << q
    res = []

    def rec(y, cur):
        if y == n:
            res.append(tuple(cur))
            return
        for v in (-1, 0, 1):
            ok = True
            if v >= 0:
                for j in range(q):
                    z = y ^ (1 << j)
                    if z < y and cur[z] >= 0 and cur[z] == v:
                        ok = False
                        break
            if ok:
                cur.append(v)
                rec(y + 1, cur)
                cur.pop()
    rec(0, [])
    return res


# ---------------------------------------------------------------- starts
def independent_sets(n):
    """All independent sets (as python ints over 2**n words) of the n-letter cube, recursively."""
    if n == 0:
        return [0, 1]
    prev = independent_sets(n - 1)
    half = 1 << (n - 1)
    out = []
    for a in prev:
        for b in prev:
            if a & b == 0:
                out.append(a | (b << half))
    return out


def starts(n):
    sets = [h for h in independent_sets(n) if h]
    H = np.zeros((len(sets), 1 << n), dtype=bool)
    for i, h in enumerate(sets):
        for w in range(1 << n):
            if h >> w & 1:
                H[i, w] = True
    return H


def k2_ok(H, k):
    """Batch check of full one-letter erasures."""
    idx = np.arange(1 << k)
    for i in range(k):
        if np.any(H & H[:, idx ^ (1 << i)]):
            return False
    return True


# ---------------------------------------------------------------- forward (literal)
def forward(H, names, a, b, R, fresh):
    """Literal payment (a, b): a takes the first payer slot, b the second."""
    k = len(names)
    q = R.shape[1].bit_length() - 1
    B = H.shape[0]
    ia, ib = names.index(a), names.index(b)
    surv = [i for i in range(k) if i not in (ia, ib)]
    T = H.reshape((B,) + (2,) * k)
    ax = lambda bit: 1 + (k - 1 - bit)
    order = [0] + [ax(i) for i in reversed(surv)] + [ax(ib), ax(ia)]
    A = np.transpose(T, order).reshape(B, 1 << (k - 2), 4)
    allowed = (~A).astype(np.uint8)
    J = (allowed.reshape(-1, 4) @ R.astype(np.uint8)).reshape(B, 1 << (k - 2), 1 << q) > 0
    Hn = (~J).transpose(0, 2, 1).reshape(B, 1 << (k - 2 + q))
    newnames = tuple(names[i] for i in surv) + tuple(fresh)
    return Hn, newnames


# ---------------------------------------------------------------- questions
def canon(Q):
    return None if Q is None else frozenset(Q)


def pull(Q, a, b, fresh, f):
    """Theorem's pullback of question Q (iterable of (frozenset names, sign)) through payment
    (a, b) issuing fresh (slot j -> fresh[j]) with profile f.  Returns a frozenset or None."""
    if Q is None:
        return None
    q = len(fresh)
    slot = {x: j for j, x in enumerate(fresh)}
    old, mixed, whole = [], [], []
    for g, s in Q:
        assert a not in g and b not in g
        fr = [x for x in g if x in slot]
        if not fr:
            old.append((g, s))
        elif len(fr) == len(g):
            whole.append((sum(1 << slot[x] for x in g), s))
        else:
            mixed.append((frozenset(x for x in g if x not in slot), sum(1 << slot[x] for x in fr), s))
    Dmask = 0
    for _, d, _ in mixed:
        Dmask |= d
    Emask = 0
    for e, _ in whole:
        Emask |= e
    U = [j for j in range(q) if not (Dmask | Emask) >> j & 1]
    Ubits = [1 << j for j in U]
    anyfree_mixed = any(s == FREE for _, _, s in mixed)
    hsum = sum(s for _, _, s in mixed if s != FREE) & 1
    possible = set()
    # all words y: classify by unused bits and wholly fresh parities
    sign_choices = [((0, 1) if s == FREE else (s,)) for _, s in whole]
    for ubits in product((0, 1), repeat=len(U)):
        u = sum(bb for bb, v in zip(Ubits, ubits) if v)
        for signs in product(*sign_choices):
            Y = [y for y in range(1 << q)
                 if (y & sum(Ubits)) == u
                 and all(parity(y & e) == sg for (e, _), sg in zip(whole, signs))]
            bvals = set()
            ok = True
            for y in Y:
                if f[y] < 0:
                    ok = False
                    break
                bvals.add(f[y] ^ (sum(parity(y & d) for _, d, _ in mixed) & 1))
                if len(bvals) > 1:
                    ok = False
                    break
            if not ok:
                continue
            bb = bvals.pop()
            if anyfree_mixed:
                possible |= {0, 1}
            else:
                possible.add(bb ^ hsum)
    if not possible:
        return None
    W = frozenset({a, b}).union(*[A for A, _, _ in mixed]) if mixed else frozenset({a, b})
    sign = FREE if len(possible) == 2 else possible.pop()
    return frozenset(old + [(W, sign)])


def evaluate(Q, H, names):
    """Literal containment: some exterior and sign choice whose whole product is missing."""
    B = H.shape[0]
    if Q is None:
        return np.zeros(B, dtype=bool)
    k = len(names)
    pos = {x: i for i, x in enumerate(names)}
    groups = [(sum(1 << pos[x] for x in g), s) for g, s in Q]
    gm = 0
    for m, _ in groups:
        gm |= m
    words = np.arange(1 << k)
    ext = words & ~gm
    order = np.argsort(ext, kind='stable')
    ext_sorted = ext[order]
    starts_idx = np.flatnonzero(np.r_[True, ext_sorted[1:] != ext_sorted[:-1]])
    res = np.zeros(B, dtype=bool)
    choices = [((0, 1) if s == FREE else (s,)) for _, s in groups]
    par = np.array([parity(w) for w in range(1 << k)])
    for signs in product(*choices):
        inclass = np.ones(1 << k, dtype=bool)
        for (m, _), sg in zip(groups, signs):
            pm = np.array([parity(w & m) for w in range(1 << k)]) if m else np.zeros(1 << k, int)
            inclass &= (pm == sg)
        M = H | ~inclass[None, :]
        Ms = M[:, order]
        red = np.logical_and.reduceat(Ms, starts_idx, axis=1)
        res |= red.any(axis=1)
    return res


def all_questions(names):
    """Every family of disjoint groups of size >= 2 with signs 0, 1, free (the empty one included)."""
    names = tuple(sorted(names))
    out = []

    def rec(rest, cur):
        if not rest:
            out.append(frozenset(cur))
            return
        first, others = rest[0], rest[1:]
        rec(others, cur)                      # first name stays ungrouped
        for r in range(1, len(others) + 1):
            for comb in combinations(others, r):
                g = frozenset((first,) + comb)
                left = tuple(x for x in others if x not in comb)
                for s in (0, 1, FREE):
                    rec(left, cur + [(g, s)])
    rec(names, [])
    assert len(out) == len(set(out))
    return out
