"""Independent law module for the foundations check (ticket F, entry B543).

Written from the definitions in principle.md and the law as stated in the
records (two-filling identity), importing nothing from the authors' code.

A state is a list of living names and a literal table T (numpy bool array of
length 2**N); bit i of a word index is the letter of names[i]; T[x] is True
when the word x is *missing*.

Two independent representations are provided:
  * forward literal tables (pay), and
  * a backward evaluator (missing_backward) that undoes the payments one by
    one through the two-filling identity, with no table at all.
"""
from fractions import Fraction
import itertools
import numpy as np

_POP = {}


def popcount_table(N):
    """uint8 array p with p[x] = number of ones of x, for x < 2**N."""
    if N in _POP:
        return _POP[N]
    p = np.zeros(1 << N, dtype=np.uint8)
    for i in range(N):
        p[1 << i: 1 << (i + 1)] = p[: 1 << i] + 1
    if N <= 22:
        _POP[N] = p
    return p


def mixed_tables(q):
    """(mixed even, mixed odd) indicators on q fresh names."""
    pc = popcount_table(q).astype(np.int64)
    full = (1 << q) - 1
    idx = np.arange(1 << q)
    mixed = (idx != 0) & (idx != full)
    return mixed & (pc % 2 == 0), mixed & (pc % 2 == 1)


def insert_bit(x, pos, bit):
    low = x & ((1 << pos) - 1)
    high = x >> pos
    return low | (bit << pos) | (high << (pos + 1))


class State:
    def __init__(self, names, T, history=None, next_name=None):
        self.names = list(names)
        self.T = T
        self.history = list(history or [])   # list of ((a, b), issue_names)
        self.next_name = next_name if next_name is not None else max(names) + 1

    @property
    def N(self):
        return len(self.names)

    def pos(self, name):
        return self.names.index(name)


def seed_state(m, missing_fn):
    """Seed on names 1..m with T[x] = missing_fn(x) (bit i = name i+1)."""
    T = np.array([bool(missing_fn(x)) for x in range(1 << m)], dtype=bool)
    return State(list(range(1, m + 1)), T, [], m + 1)


def pay(st, a, b, q):
    """Payment of living names a, b issuing q fresh names (forward literal)."""
    ia, ib = sorted((st.pos(a), st.pos(b)))
    N = st.N
    s = np.arange(1 << (N - 2), dtype=np.int64)
    base = insert_bit(insert_bit(s, ia, 0), ib, 0)
    ma, mb = 1 << ia, 1 << ib
    T = st.T
    a_odd = T[base | ma] & T[base | mb]          # both odd payer fillings missing
    a_even = T[base] & T[base | ma | mb]         # both even payer fillings missing
    me, mo = mixed_tables(q)
    newT = ((me[:, None] & a_odd[None, :]) | (mo[:, None] & a_even[None, :])).reshape(-1)
    survivors = [n for k, n in enumerate(st.names) if k not in (ia, ib)]
    fresh = list(range(st.next_name, st.next_name + q))
    hist = st.history + [((a, b), fresh)]
    return State(survivors + fresh, newT, hist, st.next_name + q)


def _view(T, N):
    return T.reshape((2,) * N)


def _slice(N, fixes):
    """Index tuple for a (2,)*N view; bit i <-> axis N-1-i."""
    idx = [slice(None)] * N
    for i, v in fixes.items():
        idx[N - 1 - i] = v
    return tuple(idx)


def legal_pairs(st):
    """All unordered pairs of living names (as positions) that can pay:
    two missing words differ exactly on that pair."""
    N = st.N
    V = _view(st.T, N)
    out = []
    for i in range(N):
        for j in range(i + 1, N):
            ok = np.any(V[_slice(N, {i: 0, j: 1})] & V[_slice(N, {i: 1, j: 0})])
            if not ok:
                ok = np.any(V[_slice(N, {i: 0, j: 0})] & V[_slice(N, {i: 1, j: 1})])
            if ok:
                out.append((i, j))
    return out


def pair_prices(st, pairs=None):
    """Exact chance of each legal unordered pair under the free draw:
    uniform eligible first name, then uniform legal partner."""
    if pairs is None:
        pairs = legal_pairs(st)
    deg = {}
    for i, j in pairs:
        deg[i] = deg.get(i, 0) + 1
        deg[j] = deg.get(j, 0) + 1
    e = len(deg)
    pr = {}
    for i, j in pairs:
        pr[(i, j)] = Fraction(1, e) * (Fraction(1, deg[i]) + Fraction(1, deg[j]))
    return pr, deg, e


def min_weight(st):
    if not st.T.any():
        return None
    pc = popcount_table(st.N)
    return int(pc[st.T].min())


def count_missing(st):
    return int(st.T.sum())


def twin_classes(st):
    """Classes of names whose transpositions are automorphisms of the table
    (checked literally)."""
    N = st.N
    V = _view(st.T, N)
    parent = list(range(N))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for i in range(N):
        for j in range(i + 1, N):
            if find(i) == find(j):
                continue
            W = np.swapaxes(V, N - 1 - i, N - 1 - j)
            if np.array_equal(W, V):
                parent[find(j)] = find(i)
    return [find(i) for i in range(N)]


# ---------------------------------------------------------------- backward

def missing_backward(seed_missing, seed_names, history, word):
    """Second representation: word is a dict name -> bit on the current
    living names. Undo the payments one by one: the issue word y must be
    mixed, and both payer fillings p with parity(p) = 1 + parity(y) must be
    missing one step earlier."""
    def rec(k, w):
        if k == 0:
            x = 0
            for i, n in enumerate(seed_names):
                if w[n]:
                    x |= 1 << i
            return seed_missing(x)
        (a, b), issue = history[k - 1]
        y = [w[n] for n in issue]
        if all(y) or not any(y):
            return False
        par = (1 + sum(y)) % 2
        rest = {n: v for n, v in w.items() if n not in issue}
        for pa in (0, 1):
            pb = (par + pa) % 2
            w2 = dict(rest)
            w2[a] = pa
            w2[b] = pb
            if not rec(k - 1, w2):
                return False
        return True
    return rec(len(history), word)


# ---------------------------------------------------------------- decoder

def decoder(st, h=None, max_partitions=None):
    """The minimum-word decoder: every partition into h even nonempty classes
    whose every one-representative word is a missing word of weight h; the
    union of the odd-per-class words. Returns (output bool table, list of
    retained partitions as tuples of position tuples)."""
    N = st.N
    T = st.T
    if h is None:
        h = min_weight(st)
    pc = popcount_table(N)
    Mw = np.nonzero(T & (pc == h))[0]
    parts = []
    for w in Mw.tolist():
        ones = [i for i in range(N) if (w >> i) & 1]
        zeros = [i for i in range(N) if not (w >> i) & 1]
        cand = {}
        ok = True
        for v in zeros:
            c = [k for k, o in enumerate(ones) if o < v and T[w ^ (1 << o) ^ (1 << v)]]
            if not c:
                ok = False
                break
            cand[v] = c
        if not ok:
            continue
        classes = [[o] for o in ones]
        # transversal words, kept as numpy array of all transversals
        _search(T, w, ones, zeros, 0, classes, cand, parts, N)
        if max_partitions and len(parts) > max_partitions:
            raise RuntimeError('too many partitions')
    out = np.zeros(1 << N, dtype=bool)
    for P in parts:
        out[odd_per_class_words(P)] = True
    return out, parts


def odd_per_class_words(P):
    """All words with odd sum on every class of the partition P (positions):
    one representative per class plus every sum of within-class pairs."""
    x0 = 0
    basis = []
    for C in P:
        x0 |= 1 << C[0]
        for c in C[1:]:
            basis.append((1 << C[0]) | (1 << c))
    arr = np.array([x0], dtype=np.int64)
    for b in basis:
        arr = np.concatenate([arr, arr ^ b])
    return arr


def _transversals(classes, skip):
    words = [0]
    for k, C in enumerate(classes):
        if k == skip:
            continue
        words = [x | (1 << c) for x in words for c in C]
    return words


def _search(T, w, ones, zeros, t, classes, cand, parts, N):
    if t == len(zeros):
        if all(len(C) % 2 == 0 for C in classes):
            parts.append(tuple(tuple(C) for C in classes))
        return
    v = zeros[t]
    remaining = len(zeros) - t - 1
    for k in cand[v]:
        others = _transversals(classes, k)
        bit = 1 << v
        if all(T[x | bit] for x in others):
            classes[k].append(v)
            odd = sum(1 for C in classes if len(C) % 2 == 1)
            if odd <= remaining and (remaining - odd) % 2 == 0:
                _search(T, w, ones, zeros, t + 1, classes, cand, parts, N)
            classes[k].pop()


def fr(x):
    return f"{x.numerator}/{x.denominator}" if isinstance(x, Fraction) else x
