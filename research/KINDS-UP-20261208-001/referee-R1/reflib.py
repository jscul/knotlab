"""Referee's own reading of stages, allowed words and kinds. Imports nothing from the authors' modules.

A stage is a list of not-all-equal knots (a, b, c): clauses [a+1, b+1, c+1] and [-(a+1), -(b+1), -(c+1)].
Allowed words on a set of names are enumerated by all-SAT with blocking clauses guarded by a fresh activation
literal (a different algorithm from 2^n assumption calls), on Glucose4 (the authors use CaDiCaL).
"""
from itertools import product, combinations
from pathlib import Path
import gzip
import json

from pysat.solvers import Glucose4

ROOT = Path(__file__).resolve().parents[3]


# ---------- stages, read straight from the stored files ----------

def load_tape(rel, birth):
    t = json.loads((ROOT / rel).read_text())
    assert t.get('base'), 'tape without a stored base'
    base = [tuple(k) for k in t['base']]
    upper = [tuple(k) for k, _ in t['accepted']]
    assert len(upper) >= birth
    return t['lower'], base, base + upper[:birth], upper[:birth]


def load_history(rel, W=100, N=300):
    h = json.loads(gzip.decompress((ROOT / rel).read_bytes()))
    knots = [tuple(sorted(k)) for k in h['start']] + [tuple(k) for k in h['accepted']]
    first = min(i for i, k in enumerate(knots) if max(k) >= W)
    last = min(i for i, k in enumerate(knots) if max(k) >= N)
    return W, knots[:first], knots[:last], knots[first:last]


def stage_specs():
    """The 40 registered stages, written from the instrument's table."""
    out = []
    for s in range(9, 17):
        out.append(('closed 94', f'l94_closed_s{s}', ('tape', f'research/MISSING-CELLS-20261208-001/tapes/l94_closed_s{s}.json', 300)))
        out.append(('open 94', f'l94_open_s{s}', ('tape', f'research/MISSING-CELLS-20261208-001/tapes/l94_open_s{s}.json', 300)))
    for s in range(1, 9):
        out.append(('open 94 at 1/2', f'l94_openc05_s{s}', ('tape', f'research/SPARE-BITS-20261208-001/tapes/l94_openc05_s{s}.json', 400)))
    for s in (0, 2, 6, 8, 9, 10, 15, 16):
        out.append(('one law 9/10', f'A_c0.9_s{s}', ('hist', f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz', None)))
    for s in range(8):
        out.append(('one law 1/2', f'A_c0.5_s{s}', ('hist', f'research/ONE-LAW-CHANCE-20261208-001/histories/A_c0.5_s{s}_b1200.json.gz', None)))
    return out


def load_spec(spec):
    kind, rel, birth = spec
    return load_tape(rel, birth) if kind == 'tape' else load_history(rel)


# ---------- SAT ----------

def nae_clauses(knots):
    cls = []
    for k in knots:
        cls.append([v + 1 for v in k])
        cls.append([-(v + 1) for v in k])
    return cls


class Board:
    def __init__(self, knots):
        self.knots = [tuple(k) for k in knots]
        # activation literals start above every name the stages use (< 1000), so a name the board lacks is free
        self.top = max(max(v for k in self.knots for v in k) + 1, 1000)
        self.s = Glucose4(bootstrap_with=nae_clauses(self.knots))
        self.calls = 0

    def fresh(self):
        self.top += 1
        return self.top

    def sat(self, word):
        """word: dict name -> 0/1."""
        self.calls += 1
        return self.s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in word.items()])

    def allowed(self, names):
        """All words on names (in the given order) that have a state, by blocking-clause all-SAT."""
        act = self.fresh()   # activation literal for this enumeration's blocking clauses
        got = set()
        while self.s.solve(assumptions=[act + 1]):
            self.calls += 1
            m = self.s.get_model()
            val = {abs(x) - 1: int(x > 0) for x in m}
            w = ''.join(str(val[v]) for v in names)
            got.add(w)
            # block this projected word
            self.s.add_clause([-(act + 1)] + [-(v + 1) if val[v] else (v + 1) for v in names])
        self.s.add_clause([-(act + 1)])   # retire the blocking clauses
        return got

    def missing(self, names):
        a = self.allowed(names)
        return sorted(w for w in (''.join(b) for b in product('01', repeat=len(names))) if w not in a)

    def close(self):
        self.s.delete()


# ---------- kinds, from the missed words alone ----------

def is_implied_knot(miss):
    """K1: something missed; K2: no two missed words differ in exactly one name."""
    if not miss:
        return False
    ws = [int(w, 2) for w in miss]
    return not any(bin(a ^ b).count('1') == 1 for a, b in combinations(ws, 2))


def rref(vectors, n):
    """Reduced row echelon basis over GF(2) of n-bit integer vectors (bit n-1-i is name i)."""
    rows = []
    pivots = []
    for v in vectors:
        for r, p in zip(rows, pivots):
            if (v >> p) & 1:
                v ^= r
        if v:
            p = v.bit_length() - 1
            # eliminate p from existing rows
            rows = [r ^ v if (r >> p) & 1 else r for r in rows]
            rows.append(v); pivots.append(p)
    return rows, pivots


def in_span(v, rows, pivots):
    for r, p in zip(rows, pivots):
        if (v >> p) & 1:
            v ^= r
    return v == 0


def classify(miss, n):
    ws = [int(w, 2) for w in miss]
    bit = lambda w, i: (w >> (n - 1 - i)) & 1
    # groups: union of names whose xor is constant on the missed words
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for i, j in combinations(range(n), 2):
        if len({bit(w, i) ^ bit(w, j) for w in ws}) == 1:
            parent[find(i)] = find(j)
    gmap = {}
    for i in range(n):
        gmap.setdefault(find(i), []).append(i)
    groups = sorted(gmap.values(), key=lambda g: (len(g), g))
    sizes = [len(g) for g in groups]
    # affine: the missed set is a coset of a subspace
    w0 = ws[0]
    diffs = {w ^ w0 for w in ws}
    rows, piv = rref(list(diffs), n)
    affine = len(ws) == (1 << len(rows))
    orientations = 1 << len(groups)
    if len(ws) == orientations:
        # every word constant-xor within groups has at most 2^groups values; equality = every orientation
        return {'kind': 'choice', 'groups': sizes, 'check_weight': None, 'affine': affine}
    if not affine:
        return {'kind': 'other', 'groups': sizes, 'check_weight': None, 'affine': False}
    # dual space: c with parity(c & d) = 0 for every d in the difference space; brute force over c (n <= 10)
    eq_rows, eq_piv = rref([(1 << (n - 1 - g[0])) | (1 << (n - 1 - j)) for g in groups for j in g[1:]], n)
    best = None
    for c in range(1, 1 << n):
        if any(bin(c & d).count('1') & 1 for d in rows):
            continue
        if in_span(c, eq_rows, eq_piv):
            continue
        wt = bin(c).count('1')
        best = wt if best is None else min(best, wt)
    return {'kind': 'check', 'groups': sizes, 'check_weight': best, 'affine': True}


def read_set(board, S):
    S = sorted(S)
    miss = board.missing(S)
    if not is_implied_knot(miss):
        return None
    return {'size': len(S), 'pairs': len(miss) // 2, 'missing': miss, **classify(miss, len(S))}
