"""Referee R1 core for LIFT-KNOT-20261209-001. Written independently of the study's code.

From the archived module only growth.faithful (the gate) is imported. Everything else (loading, laying, pay and fresh
checks, missing words, incidence, affine hull of the solution set) is my own. SAT: pysat Glucose4 (the study used
CaDiCaL), so the solver differs too.
"""
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import random
import sys

ROOT = Path('/home/jscul/p-vs-np-contact-first')
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth   # noqa: E402  (archived gate; only growth.faithful is used)
from pysat.solvers import Solver   # noqa: E402

HIST = {'A_s0': 'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s0_b3000.json.gz',
        'A_s2': 'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s2_b3000.json.gz',
        'W_s1': 'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s1_b1600.json.gz',
        'W_s3': 'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s3_b1600.json.gz'}
STUDY = ROOT / 'research/LIFT-KNOT-20261209-001'
PA = ROOT / 'research/PARITY-ATTACH-20261209-001/out'


def history(tag):
    h = json.loads(gzip.decompress((ROOT / HIST[tag]).read_bytes()))
    return [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]


def stages():
    """The 16 parity stages and, for each, the stored attachable order per entrance pair (data, not code)."""
    st = {s['name']: [tuple(sorted(k)) for k in s['knots']] for s in json.loads((PA / 'stages.json').read_text())}
    od = {}
    for a in json.loads((PA / 'attach_all.json').read_text()):
        for e in a['entrance_pairs']:
            if e['order']:
                od[(a['name'], tuple(e['pair']))] = [tuple(k) for k in e['order']]
    return st, od


def sat(knots, extra=()):
    s = Solver(name='g4')
    for a, b, c in knots:
        s.add_clause([a + 1, b + 1, c + 1])
        s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
    for cl in extra:
        s.add_clause(cl)
    return s


def allowed(knots, S):
    """Set of allowed 0/1 words on names S (in order)."""
    s = sat(knots)
    out = {w for w in product((0, 1), repeat=len(S))
           if s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in zip(S, w)])}
    s.delete()
    return out


def incidence_fails(knots, y, z):
    """Pairs (i, j), neither y nor z, with (i, j, y) and (i, j, z) both knots."""
    def partners(x):
        return {tuple(sorted(set(k) - {x})) for k in knots if x in k}
    return sorted(p for p in partners(y) & partners(z) if y not in p and z not in p)


def held_pairs(knots):
    return {frozenset(p) for k in knots for p in combinations(k, 2)}


def lay(stage, order, entrance, onto, nxt, check_gate=True):
    """Lay one copy (order: the copy stage's knots in write order) with entrance pair -> onto.
    Returns (stage, nxt, far_map, None) or (None, nxt, map, (write index, reason, knot))."""
    stage = list(stage)
    have = set(stage)
    present = {v for k in stage for v in k}
    held = held_pairs(stage)
    m = {entrance[0]: onto[0], entrance[1]: onto[1]}
    for j, k in enumerate(order):
        for v in k:
            if v not in m:
                m[v] = nxt
                nxt += 1
        t = tuple(sorted(m[v] for v in k))
        fresh = [v for v in t if v not in present]
        old = [v for v in t if v in present]
        if len(fresh) > 1:
            return None, nxt, m, (j, 'two fresh', t)
        if not any(frozenset(p) in held for p in combinations(old, 2)):
            return None, nxt, m, (j, 'pays no held pair', t)
        if t in have:
            return None, nxt, m, (j, 'repeat', t)
        if check_gate and not growth.faithful(stage + [t]):
            return None, nxt, m, (j, 'gate', t)
        stage.append(t)
        have.add(t)
        present |= set(t)
        held |= {frozenset(p) for p in combinations(t, 2)}
    return stage, nxt, m, None


# ---------- affine hull of the solution set over GF(2) ----------

def _xor_clauses(lits_idx, value, top):
    """CNF for XOR of variables (1-based) == value, Tseitin chain. Returns clauses, new top."""
    cls = []
    cur = lits_idx[0]
    for x in lits_idx[1:]:
        top += 1
        t = top
        cls += [[-t, cur, x], [-t, -cur, -x], [t, -cur, x], [t, cur, -x]]
        cur = t
    cls.append([cur] if value else [-cur])
    return cls, top


def forced_space(knots, seed=7):
    """Basis (as sorted name lists, RREF) of all parities sum_{i in T} x_i that are constant on every solution."""
    names = sorted({v for k in knots for v in k})
    idx = {v: i for i, v in enumerate(names)}
    n = len(names)
    kk = [tuple(idx[v] for v in k) for k in knots]
    rng = random.Random(seed)

    def solve_with(vec, val):
        vars_ = [i + 1 for i in range(n) if vec >> i & 1]
        cls, _ = _xor_clauses(vars_, val, n)
        s = sat(kk, cls)
        ok = s.solve()
        mdl = s.get_model() if ok else None
        s.delete()
        if not ok:
            return None
        return sum(1 << i for i in range(n) if mdl[i] > 0)

    s = sat(kk)
    assert s.solve()
    mdl = s.get_model()
    s.delete()
    s0 = sum(1 << i for i in range(n) if mdl[i] > 0)
    rows = {}   # pivot -> row, fully reduced

    def add(d):
        for p, r in rows.items():
            if d >> p & 1:
                d ^= r
        if not d:
            return False
        p = d.bit_length() - 1
        for q in list(rows):
            if rows[q] >> p & 1:
                rows[q] ^= d
        rows[p] = d
        return True

    def null_basis():
        piv = set(rows)
        out = []
        for f in range(n):
            if f in piv:
                continue
            v = 1 << f
            for p, r in rows.items():
                if r >> f & 1:
                    v |= 1 << p
            out.append(v)
        return out

    def par(v, s_):
        return bin(v & s_).count('1') & 1

    # phase 1: random combinations (fast growth of the difference span)
    misses = 0
    while misses < 12:
        N = null_basis()
        if not N:
            break
        v = 0
        while not v:
            v = 0
            for b in N:
                if rng.random() < 0.5:
                    v ^= b
        s1 = solve_with(v, 1 - par(v, s0))
        if s1 is None:
            misses += 1
        else:
            add(s1 ^ s0)
            misses = 0
    # phase 2: certify each basis vector of the null space
    while True:
        changed = False
        for v in null_basis():
            s1 = solve_with(v, 1 - par(v, s0))
            if s1 is not None:
                add(s1 ^ s0)
                changed = True
                break
        if not changed:
            break
    N = null_basis()
    return [sorted(names[i] for i in range(n) if v >> i & 1) for v in N], names


def span_equal(A, B, names):
    """Do two lists of name sets span the same GF(2) space?"""
    idx = {v: i for i, v in enumerate(names)}

    def vec(S):
        return sum(1 << idx[v] for v in S)

    def rank(vs):
        rows = {}
        for d in vs:
            for p in sorted(rows, reverse=True):
                if d >> p & 1:
                    d ^= rows[p]
            if d:
                rows[d.bit_length() - 1] = d
        return len(rows)
    a = [vec(S) for S in A]
    b = [vec(S) for S in B]
    return rank(a) == rank(b) == rank(a + b)
