"""Referee R1's own tools for FIVE-LEAST-20261209-001 (written without the authors' modules).

- The three signed classes, from the instrument's definitions, as sets of 5-bit words in the order (a, b, x, y, z).
- classify(words, S): every (class, a, b) whose template, placed on S with a, b at those names, gives exactly the words.
- Brute-force solution sets and faithfulness (numpy, every state).
- A pair-rule order search and an attachability search (the PARITY-ATTACH docstring's definition), both written here,
  with my own brute-force faithfulness as the gate; found orders can be cross-checked with the archived growth.faithful.
"""
from itertools import combinations, product, permutations
import numpy as np

WORDS5 = list(product((0, 1), repeat=5))


def missing(cls, w):
    a, b, x, y, z = w
    p = x ^ y ^ z
    if cls == 'eq_same':
        return a == b and p != a
    if cls == 'eq_opp':
        return a == b and p == a
    if cls == 'neq':
        return a != b and p != a
    raise ValueError(cls)


TEMPLATE = {c: frozenset(w for w in WORDS5 if not missing(c, w)) for c in ('eq_same', 'eq_opp', 'neq')}


def classify(words, S):
    """words: set of 5-tuples in the order of S. Returns [(cls, a, b)] (eq classes once, with a < b)."""
    words = frozenset(tuple(w) for w in words)
    out = []
    for i, j in permutations(range(5), 2):
        rest = [k for k in range(5) if k not in (i, j)]
        order = [i, j] + rest
        re = frozenset(tuple(w[p] for p in order) for w in words)
        for c, t in TEMPLATE.items():
            if re == t and (c == 'neq' or S[i] < S[j]):
                out.append((c, S[i], S[j]))
    return out


def solutions(n, knots):
    """All states of n names (rows) on which no knot is all-equal."""
    idx = np.arange(1 << n, dtype=np.int64)
    X = ((idx[:, None] >> np.arange(n)) & 1).astype(np.uint8)
    keep = np.ones(len(X), dtype=bool)
    for a, b, c in knots:
        keep &= ~((X[:, a] == X[:, b]) & (X[:, a] == X[:, c]))
    return X[keep]


def words_on(X, S):
    return {tuple(int(v) for v in row) for row in np.unique(X[:, list(S)], axis=0)}


def faithful_states(X, names, knots):
    """Faithful on the given names: every triple has its 8 words, or its 6 if written."""
    if len(X) == 0:
        return False
    held = {tuple(sorted(k)) for k in knots}
    for t in combinations(sorted(names), 3):
        code = X[:, t[0]].astype(np.int64) * 4 + X[:, t[1]] * 2 + X[:, t[2]]
        have = np.bincount(code, minlength=8) > 0
        want = np.ones(8, dtype=bool)
        if t in held:
            want[0] = want[7] = False
        if not np.array_equal(have, want):
            return False
    return True


def faithful(knots):
    """Faithfulness of a knot set on the names it uses (compact relabelling), by brute force."""
    names = sorted({v for k in knots for v in k})
    m = {v: i for i, v in enumerate(names)}
    kk = [tuple(sorted(m[v] for v in k)) for k in knots]
    X = solutions(len(names), kk)
    return faithful_states(X, range(len(names)), kk)


def pairs_of(k):
    return [frozenset(p) for p in combinations(k, 2)]


def pair_rule_order(knots, gate=faithful):
    """An order from one start knot, each later knot holding a pair held before (hence at most one fresh name), every
    prefix passing the gate. Complete depth-first search with dead knot sets remembered. Returns an order or None."""
    knots = [tuple(sorted(k)) for k in knots]
    full = frozenset(knots)
    dead = set()
    cache = {}

    def ok(s):
        if s not in cache:
            cache[s] = gate(sorted(s))
        return cache[s]

    def dfs(prefix, used, held):
        if used == full:
            return list(prefix)
        if used in dead:
            return None
        for k in sorted(full - used):
            if not any(p in held for p in pairs_of(k)):
                continue
            nu = used | {k}
            if not ok(nu):
                continue
            r = dfs(prefix + [k], nu, held | set(pairs_of(k)))
            if r:
                return r
        dead.add(used)
        return None

    for k0 in sorted(knots):
        s0 = frozenset([k0])
        if not ok(s0):
            continue
        r = dfs([k0], s0, set(pairs_of(k0)))
        if r:
            return r
    return None


def incidence_ok(knots, y, z):
    have = {tuple(sorted(k)) for k in knots}
    others = sorted({v for k in have for v in k} - {y, z})
    for i, j in combinations(others, 2):
        if tuple(sorted((i, j, y))) in have and tuple(sorted((i, j, z))) in have:
            return False
    return True


def attach_order(knots, y, z, gate=faithful):
    """The PARITY-ATTACH definition: (i) every prefix faithful; (ii) incidence; (iii) each write pays a held pair (or
    (y, z)) and has a fresh third or an old third routed from a name of its paying pair through present names; every
    name other than y, z born fresh, at most one per write. Returns an order or None."""
    knots = [tuple(sorted(k)) for k in knots]
    if not incidence_ok(knots, y, z):
        return None
    full = frozenset(knots)
    dead = set(); cache = {}
    entrance = frozenset((y, z))

    def ok(s):
        if s not in cache:
            cache[s] = gate(sorted(s))
        return cache[s]

    def route(prefix, pair, third, present):
        adj = {}
        for k in prefix:
            for u in k:
                adj.setdefault(u, set()).update(w for w in k if w != u)
        frontier = [v for v in pair if v in present]
        seen = set(frontier)
        while frontier:
            v = frontier.pop()
            for w in adj.get(v, ()):
                if w == third:
                    return True
                if w in present and w not in seen:
                    seen.add(w); frontier.append(w)
        return False

    def dfs(prefix, used, present, held):
        if used == full:
            return list(prefix)
        if used in dead:
            return None
        for k in sorted(full - used):
            new = [v for v in k if v not in present]
            if len(new) > 1:
                continue
            paying = [p for p in pairs_of(k) if (p in held or p == entrance) and not (p & set(new))]
            if not paying:
                continue
            if not new:
                if not any(route(prefix, tuple(p), next(v for v in k if v not in p), present) for p in paying):
                    continue
            nu = used | {k}
            if not ok(nu):
                continue
            r = dfs(prefix + [k], nu, present | set(k), held | set(pairs_of(k)))
            if r:
                return r
        dead.add(used)
        return None

    return dfs([], frozenset(), frozenset((y, z)), set())
