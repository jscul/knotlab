"""Referee R2, own code (no import of the study's modules). Readers for the order-free study's Parts 4 and 6 and the
partners check.

Only the archived gate (growth.ModelBank.check) is imported, as the brief allows.
"""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import log2
from pathlib import Path
import gzip
import json
import random
import sys

import numpy as np
from pysat.solvers import Solver

ROOT = Path(__file__).resolve().parents[3]
STORED = ROOT / 'research/LATE-KINDS-20261209-001/histories'
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth  # noqa: E402


# ---------------------------------------------------------------- stored stages

def load(name):
    h = json.loads(gzip.decompress((STORED / f'{name}.json.gz').read_bytes()))
    return [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]


def prefix_names(order, n):
    """Longest prefix of `order` with at most n names."""
    out, seen = [], set()
    for k in order:
        s2 = seen | set(k)
        if len(s2) > n:
            break
        seen = s2
        out.append(k)
    return out


def names_of(knots):
    return {v for k in knots for v in k}


def pairs3(k):
    a, b, c = k
    return ((a, b), (a, c), (b, c))


def birth_rank(order):
    """Each name's place of first appearance (names inside one knot in increasing order)."""
    r = {}
    for k in order:
        for v in sorted(k):
            if v not in r:
                r[v] = len(r)
    return r


def pair_joined(knots):
    if len(knots) <= 1:
        return True
    by = defaultdict(list)
    for i, k in enumerate(knots):
        for p in pairs3(k):
            by[p].append(i)
    seen = {0}
    st = [0]
    while st:
        i = st.pop()
        for p in pairs3(knots[i]):
            for j in by[p]:
                if j not in seen:
                    seen.add(j)
                    st.append(j)
    return len(seen) == len(knots)


# ---------------------------------------------------------------- SAT helpers

def L(v, b):
    return v + 1 if b else -(v + 1)


def add_knot(s, k):
    a, b, c = k
    s.add_clause([a + 1, b + 1, c + 1])
    s.add_clause([-(a + 1), -(b + 1), -(c + 1)])


def solver_for(knots, name='cadical153'):
    s = Solver(name=name)
    for k in knots:
        add_knot(s, k)
    return s


def words_small(knots_or_solver, S, present=None):
    """Exact set of words on a small set S (tuples), one SAT call per word; names absent from the stage are free."""
    own = not hasattr(knots_or_solver, 'solve')
    s = solver_for(knots_or_solver) if own else knots_or_solver
    if present is None:
        present = names_of(knots_or_solver) if own else None
    out = set()
    for w in product((0, 1), repeat=len(S)):
        ass = [L(v, b) for v, b in zip(S, w) if present is None or v in present]
        if s.solve(assumptions=ass):
            out.add(w)
    if own:
        s.delete()
    return out


class SelStage:
    """A stage with one selector per knot, so knots can be switched off (redundancy and peeling)."""

    def __init__(self, knots):
        self.K = [tuple(k) for k in knots]
        n = max(names_of(self.K)) + 1
        self.sel = {k: n + 1 + i for i, k in enumerate(self.K)}
        self.s = Solver(name='cadical153')
        for k, x in self.sel.items():
            a, b, c = k
            self.s.add_clause([a + 1, b + 1, c + 1, x])
            self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), x])
        self.off = set()

    def implied(self, k, alive):
        """Is knot k implied by the other knots in `alive` (a set)?"""
        a, b, c = k
        ass = [(x if (kk not in alive or kk == k) else -x) for kk, x in self.sel.items()]
        # one-colour words on k: by the global flip, all-false suffices
        return not self.s.solve(assumptions=ass + [-(a + 1), -(b + 1), -(c + 1)])

    def delete(self):
        self.s.delete()


def redundant(knots):
    st = SelStage(knots)
    alive = set(st.K)
    out = [k for k in st.K if st.implied(k, alive)]
    st.delete()
    return out


# ---------------------------------------------------------------- the archived gate on every prefix

def gate_every_prefix(order, seed=11):
    """Relabel names by first appearance and run growth.ModelBank.check on every prefix; also test that every knot
    after the first holds a pair held before it. Returns (failed prefix lengths, unheld positions)."""
    lab = {}
    K = []
    for k in order:
        for v in sorted(k):
            if v not in lab:
                lab[v] = len(lab)
        K.append(tuple(sorted(lab[v] for v in k)))
    held = set()
    unheld = []
    for i, k in enumerate(K):
        if i and not any(p in held for p in pairs3(k)):
            unheld.append(i)
        held.update(pairs3(k))
    bank = growth.ModelBank(seed)
    fails = []
    n = 0
    for i in range(1, len(K) + 1):
        n = max(n, max(K[i - 1]) + 1)
        ok, st = bank.check(K[:i], n, Counter())
        if ok:
            bank.states, bank.prefix = st, i
        else:
            fails.append(i)
    return fails, unheld


# ---------------------------------------------------------------- orders of one stage

def peel_order(knots, rng):
    """Reverse of a uniform peeling: at each step remove a knot chosen uniformly among those whose removal keeps the
    rest pair-joined and which the rest does not imply (implied knots retested exactly at every step; a knot the rest
    does not imply stays so as knots are removed). Returns None if stuck."""
    st = SelStage(knots)
    alive = set(st.K)
    R = list(st.K)
    implied = {k for k in R if st.implied(k, alive)}
    peeled = []
    while len(R) > 1:
        by = defaultdict(set)
        for k in R:
            for p in pairs3(k):
                by[p].add(k)
        cand = [k for k in R if k not in implied]
        rng.shuffle(cand)
        pick = None
        for k in cand:
            if _joined_without(R, k, by):
                pick = k
                break
        if pick is None:
            st.delete()
            return None
        R.remove(pick)
        alive.discard(pick)
        peeled.append(pick)
        if implied:
            implied = {k for k in implied if st.implied(k, alive)}
    peeled.append(R[0])
    st.delete()
    return peeled[::-1]


def _joined_without(R, k, by):
    rest = len(R) - 1
    if rest <= 1:
        return True
    start = R[0] if R[0] != k else R[1]
    seen = {start}
    stack = [start]
    while stack:
        a = stack.pop()
        for p in pairs3(a):
            for b in by[p]:
                if b != k and b not in seen:
                    seen.add(b)
                    stack.append(b)
    return len(seen) == rest


def pair_order(knots, rng, max_fail=4000):
    """Forward pair rule on the stage's own knots: start at a uniform knot; draw a uniform held pair, then a uniform
    unwritten knot of the stage on that pair; write it when the written knots with it imply no unwritten knot of the
    stage (Lemma 2: only the stage's redundant knots can be implied); else draw again. None on a dead end."""
    T = list(knots)
    red = set(redundant(T))
    on = defaultdict(list)
    for k in T:
        for p in pairs3(k):
            on[p].append(k)
    st = SelStage(T)
    first = T[rng.randrange(len(T))]
    order = [first]
    written = {first}
    held = list(pairs3(first))
    heldset = set(held)
    fails = 0

    def ok_to_write(k):
        w2 = written | {k}
        nm = names_of(w2)
        for r in red:
            if r not in w2 and set(r) <= nm and st.implied(r, w2 | {r}):
                return False
        return True

    while len(order) < len(T):
        p = held[rng.randrange(len(held))]
        c = [k for k in on[p] if k not in written]
        if c:
            k = c[rng.randrange(len(c))]
            if ok_to_write(k):
                order.append(k)
                written.add(k)
                for q in pairs3(k):
                    if q not in heldset:
                        heldset.add(q)
                        held.append(q)
                fails = 0
                continue
        fails += 1
        if fails >= max_fail:
            # exact dead-end test
            if not any(ok_to_write(k) for q in held for k in on[q] if k not in written):
                st.delete()
                return None
            fails = 0
    st.delete()
    return order


# ---------------------------------------------------------------- the five-name kind, read exactly

def grade_kind(ws):
    """ws: allowed words on 5 names (tuples). The kind: 24 words, every 4-name part free, missing words an affine
    subspace of size 8 (two independent parity conditions)."""
    if len(ws) != 24:
        return False
    for j in range(5):
        if len({w[:j] + w[j + 1:] for w in ws}) != 16:
            return False
    miss = [sum(b << i for i, b in enumerate(w)) for w in product((0, 1), repeat=5) if w not in ws]
    base = miss[0]
    D = {m ^ base for m in miss}
    return all((x ^ y) in D for x in D for y in D)


def sample_states(s, n, names, rng, count):
    rows = []
    tries = 0
    while len(rows) < count and tries < 3 * count:
        tries += 1
        ass = [L(v, rng.random() < 0.5) for v in rng.sample(names, min(7, len(names)))]
        if s.solve(assumptions=ass):
            m = s.get_model()
            rows.append([1 if m[v] > 0 else 0 for v in range(n)])
    return np.array(rows, dtype=np.uint8)


def kinds_exact(knots, seed=0, samples=2000, min_rows=48):
    """Every five-name set of the stage holding the kind. Exact: a kind S with pin pair (u, v) forces, among the states
    with x_u = 0 and x_v = r (the global flip lets x_u = 0), the parity of the other three names {a, b, c}; so every
    kind is among the triples whose parity is constant on any set of such states. Candidates come from sampled states
    (completed by SAT); a name constant on the rows is either confirmed forced by the pin (SAT; a kind never holds one)
    or given a witness row that breaks it; every candidate's 32 words are read by SAT.
    Returns (sorted kind sets, number of candidates graded)."""
    rng = random.Random(seed)
    names = sorted(names_of(knots))
    n = max(names) + 1
    s = solver_for(knots)
    X = sample_states(s, n, names, rng, samples)
    found = set()
    graded = {}

    def model_row():
        m = s.get_model()
        return [1 if m[x] > 0 else 0 for x in range(n)]

    for u in names:
        Xu = X ^ X[:, [u]]
        for v in names:
            if v <= u:
                continue
            for r in (0, 1):
                R = Xu[Xu[:, v] == r]
                if len(R) < min_rows:
                    extra = []
                    for _ in range(3 * min_rows):
                        ass = [L(u, 0), L(v, r)] + [L(w, rng.random() < 0.5) for w in rng.sample(names, 6)
                                                    if w not in (u, v)]
                        if s.solve(assumptions=ass):
                            extra.append(model_row())
                        if len(R) + len(extra) >= min_rows:
                            break
                    if not extra and not len(R):
                        if not s.solve(assumptions=[L(u, 0), L(v, r)]):
                            continue      # the pin is impossible (a tie)
                        extra.append(model_row())
                    if extra:
                        E = np.array(extra, dtype=np.uint8)
                        R = np.vstack([R, E]) if len(R) else E
                others = np.array([w for w in names if w not in (u, v)])
                forced = set()
                while True:
                    cmask = (R[:, others] == R[0, others]).all(axis=0)
                    newrows = []
                    for w in others[cmask]:
                        w = int(w)
                        if w in forced:
                            continue
                        if s.solve(assumptions=[L(u, 0), L(v, r), L(w, 1 - int(R[0, w]))]):
                            newrows.append(model_row())
                        else:
                            forced.add(w)
                    if not newrows:
                        break
                    R = np.vstack([R, np.array(newrows, dtype=np.uint8)])
                cols = [int(w) for w in others if int(w) not in forced]
                if len(cols) < 3:
                    continue
                C = R[:, cols] ^ R[0, cols]           # row 0 all zero; no column all zero (forced ones removed)
                P = np.packbits(C[:64], axis=0)
                h64 = np.zeros(len(cols), dtype=np.uint64)
                for bi in range(P.shape[0]):
                    h64 |= P[bi].astype(np.uint64) << np.uint64(8 * bi)
                I, J = np.triu_indices(len(cols), 1)
                xr = h64[I] ^ h64[J]
                ordh = np.argsort(h64, kind='stable')
                hs = h64[ordh]
                pos = np.minimum(np.searchsorted(hs, xr), len(hs) - 1)
                for t in np.flatnonzero(hs[pos] == xr):
                    a, b = int(I[t]), int(J[t])
                    p = int(pos[t])
                    while p < len(hs) and hs[p] == xr[t]:
                        c = int(ordh[p])
                        p += 1
                        if c <= b:
                            continue
                        if not np.array_equal(C[:, a] ^ C[:, b], C[:, c]):
                            continue
                        S = tuple(sorted((u, v, cols[a], cols[b], cols[c])))
                        if S in graded:
                            continue
                        ws = {tuple(row) for row in X[:, list(S)]}
                        ok = True
                        for w in product((0, 1), repeat=5):
                            if w in ws:
                                continue
                            if s.solve(assumptions=[L(x, bb) for x, bb in zip(S, w)]):
                                ws.add(w)
                                if len(ws) > 24:
                                    ok = False
                                    break
                        graded[S] = ok and grade_kind(ws)
                        if graded[S]:
                            found.add(S)
    s.delete()
    return sorted(found), len(graded)


def missing_words(knots, S):
    present = names_of(knots)
    ws = words_small(knots, S, present)
    return set(product((0, 1), repeat=len(S))) - ws


def first_forcing(order, S, missing):
    """Least prefix length at which every word in `missing` is missing on S (binary search; missing words only grow)."""
    def forced(Lp):
        P = order[:Lp]
        pres = names_of(P)
        s = solver_for(P)
        ok = True
        for w in missing:
            if s.solve(assumptions=[L(v, b) for v, b in zip(S, w) if v in pres]):
                ok = False
                break
        s.delete()
        return ok
    lo, hi = 1, len(order)
    while lo < hi:
        mid = (lo + hi) // 2
        if forced(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


# ---------------------------------------------------------------- bits a set of names hides

def prune(knots, W):
    """Lemma 4, repeated: drop a knot holding a name outside W that no other knot holds."""
    Ws = set(W)
    K = [tuple(k) for k in knots]
    deg = Counter(v for k in K for v in k)
    inc = defaultdict(list)
    for i, k in enumerate(K):
        for v in k:
            inc[v].append(i)
    alive = [True] * len(K)
    stack = [v for v, d in deg.items() if d == 1 and v not in Ws]
    while stack:
        v = stack.pop()
        if deg[v] != 1:
            continue
        i = next(j for j in inc[v] if alive[j])
        alive[i] = False
        for x in K[i]:
            deg[x] -= 1
            if deg[x] == 1 and x not in Ws:
                stack.append(x)
    return [k for k, a in zip(K, alive) if a]


def words_dfs(knots, W):
    """All words W takes (ints, W[j] at bit j) by a depth-first walk over W's names under SAT assumptions, after
    pruning; a name of W in no kept knot is free."""
    K = prune(knots, W)
    pres = names_of(K)
    if not K:
        return np.arange(1 << len(W), dtype=np.int64)
    s = solver_for(K)
    idx = [j for j, v in enumerate(W) if v in pres]
    free = [j for j, v in enumerate(W) if v not in pres]
    out = []
    # global flip: fix the first present name of W to 0 and double
    j0 = idx[0]
    stack = [(1, [L(W[j0], 0)], 0)]
    while stack:
        i, ass, val = stack.pop()
        if not s.solve(assumptions=ass):
            continue
        if i == len(idx):
            out.append(val)
            continue
        j = idx[i]
        stack.append((i + 1, ass + [L(W[j], 1)], val | (1 << j)))
        stack.append((i + 1, ass + [L(W[j], 0)], val))
    s.delete()
    full = (1 << len(W)) - 1
    flipmask = sum(1 << j for j in idx)
    R = np.array(out + [x ^ flipmask for x in out], dtype=np.int64)
    for j in free:
        R = np.concatenate([R, R | (1 << j)])
    return np.unique(R)


def words_brute(knots, W):
    """Reference reader for the fast one: every one of the 2^|W| words tested by its own SAT call (words seen in a
    model are marked first), on the whole stage with no pruning."""
    s = solver_for(knots)
    pres = names_of(knots)
    m = len(W)
    allowed = np.zeros(1 << m, dtype=bool)
    for code in range(1 << m):
        if allowed[code]:
            continue
        ass = [L(v, (code >> j) & 1) for j, v in enumerate(W) if v in pres]
        if s.solve(assumptions=ass):
            mdl = s.get_model()
            val = 0
            for j, v in enumerate(W):
                if v in pres:
                    val |= (1 if mdl[v] > 0 else 0) << j
            # names of W absent from the stage are free: every completion is allowed
            absent = [j for j, v in enumerate(W) if v not in pres]
            base = val
            for sub in range(1 << len(absent)):
                x = base
                for t, j in enumerate(absent):
                    if (sub >> t) & 1:
                        x |= 1 << j
                allowed[x] = True
            allowed[code] = True
    s.delete()
    return np.flatnonzero(allowed).astype(np.int64)


def bits(knots, W, reader=words_dfs):
    R = reader(knots, W)
    return len(W) - log2(len(R))


def split_terms(R, m):
    """|C_k| for k = 2..5 (words agreeing with every k-name part of R), computed my own way: for each part, the set of
    its patterns in R, and a word survives when each of its parts' patterns is in that set."""
    R = np.asarray(R, dtype=np.int64)
    allw = np.arange(1 << m, dtype=np.int64)
    keep = np.ones(1 << m, dtype=bool)
    sizes = {}
    for k in (2, 3, 4, 5):
        for T in combinations(range(m), k):
            mask = sum(1 << t for t in T)
            pats = np.unique(R & mask)
            keep &= np.isin(allw & mask, pats)
        sizes[k] = int(keep.sum())
    lr = log2(len(R))
    c = sizes
    return {'total': m - lr, 'seen_by_pairs': m - log2(c[2]), 'three': log2(c[2]) - log2(c[3]),
            'four': log2(c[3]) - log2(c[4]), 'five': log2(c[4]) - log2(c[5]), 'wider': log2(c[5]) - lr}


def without_names(knots, drop):
    d = set(drop)
    return [k for k in knots if not (set(k) & d)]


def peel_order_lazy(knots, rng):
    """The same law as peel_order (uniform among knots whose removal keeps the rest pair-joined and which the rest does
    not imply), drawn lazily for large stages: shuffle the alive knots and take the first valid one; a knot marked
    implied is retested exactly only when the shuffle reaches it (a knot found not implied stays so)."""
    st = SelStage(knots)
    alive = set(st.K)
    implied = {k for k in st.K if st.implied(k, alive)}
    by = defaultdict(set)
    for k in st.K:
        for p in pairs3(k):
            by[p].add(k)
    R = list(st.K)
    peeled = []
    while len(R) > 1:
        idx = list(range(len(R)))
        rng.shuffle(idx)
        pick = None
        for i in idx:
            k = R[i]
            if k in implied:
                if st.implied(k, alive):
                    continue
                implied.discard(k)
            if _joined_without_set(R, k, by):
                pick = i
                break
        if pick is None:
            st.delete()
            return None
        k = R[pick]
        R[pick] = R[-1]
        R.pop()
        alive.discard(k)
        for p in pairs3(k):
            by[p].discard(k)
        peeled.append(k)
    peeled.append(R[0])
    st.delete()
    return peeled[::-1]


def _joined_without_set(R, k, by):
    rest = len(R) - 1
    if rest <= 1:
        return True
    start = R[0] if R[0] != k else R[1]
    seen = {start}
    stack = [start]
    while stack:
        a = stack.pop()
        for p in pairs3(a):
            for b in by[p]:
                if b != k and b not in seen:
                    seen.add(b)
                    stack.append(b)
    return len(seen) == rest
