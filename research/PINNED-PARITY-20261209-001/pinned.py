"""Parities a stage forces once one pair is pinned, of any width, read from the states with no reader.

For a stage and a pair (a, b), pin a = b = 0, then a = 0, b = 1 (the global flip covers the other signs). The pinned
stage's forced exclusive-ors form a space V: the vectors orthogonal to every difference of two pinned states. States are
drawn with the pin and a few random assumptions each; the differences are reduced over two values; every vector
orthogonal to their span is checked by SAT with an exclusive-or chain (a state giving it the other value is added), until
every remaining vector is proved forced. So V is exact.
W is the part of V made of single names and pairs: a name is forced when its unit vector lies in V; two names are tied when
their sum does. Modulo W, each tied group of names counts as one and the forced names drop out; V / W is then a small space
whose nonzero vectors are the genuinely wider parities. Every one is listed, with its least width: the number of groups it
holds, since one name per group is always a representative and adding W cannot use fewer groups.
A width-w parity under a pin is a fact on w + 2 names: "a = b (or a != b) forces the exclusive-or of these w names".
Run from the repository root:
  .venv/bin/python -B research/PINNED-PARITY-20261209-001/pinned.py HISTORY READ LO HI OUT [--seed 1]
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import argparse
import gzip
import json
import random
import time

from pysat.solvers import Cadical195

ROOT = Path(__file__).resolve().parents[2]


def stage_at(path, read):
    h = json.loads(gzip.decompress((ROOT / path).read_bytes()))
    kn = [tuple(sorted(k)) for k in h['start']] + [tuple(k) for k in h['accepted']]
    cut = next((i for i, k in enumerate(kn) if max(k) >= read), None)
    assert cut is not None
    return kn[:cut]


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def reduce(v, basis):
    while v:
        p = v.bit_length() - 1
        if p in basis:
            v ^= basis[p]
        else:
            return v
    return 0


def insert(v, basis):
    v = reduce(v, basis)
    if v:
        basis[v.bit_length() - 1] = v
        return True
    return False


def complement(basis, n):
    piv = {}
    for r in basis.values():
        for p, b in piv.items():
            if r >> p & 1:
                r ^= b
        if r:
            p = r.bit_length() - 1
            for q in list(piv):
                if piv[q] >> p & 1:
                    piv[q] ^= r
            piv[p] = r
    out = []
    for f in (i for i in range(n) if i not in piv):
        v = 1 << f
        for p, r in piv.items():
            if r >> f & 1:
                v |= 1 << p
        out.append(v)
    return out


class Pinned:
    def __init__(self, knots, rng):
        self.names = sorted({v for k in knots for v in k}); self.idx = {v: i for i, v in enumerate(self.names)}
        self.n = len(self.names); self.rng = rng
        self.s = Cadical195()
        for k in knots:
            self.s.add_clause([v + 1 for v in k]); self.s.add_clause([-(v + 1) for v in k])
        self.top = max(self.names) + 2

    def vec(self, m):
        x = 0
        for v in self.names:
            if m[v] > 0:
                x |= 1 << self.idx[v]
        return x

    def xor_witness(self, ass, T, value):
        """A state under ass whose exclusive-or over T equals value, or None (an activation literal guards the chain)."""
        act = self.top; self.top += 1
        prev = T[0] + 1
        for u in T[1:]:
            z = self.top; self.top += 1
            for cl in ([-z, prev, u + 1], [-z, -prev, -(u + 1)], [z, -prev, u + 1], [z, prev, -(u + 1)]):
                self.s.add_clause(cl)
            prev = z
        self.s.add_clause([-act, prev] if value else [-act, -prev])
        ok = self.s.solve(assumptions=ass + [act])
        m = self.s.get_model() if ok else None
        self.s.add_clause([-act])
        return m

    def forced_space(self, ass, stats):
        assert self.s.solve(assumptions=ass)
        first = self.vec(self.s.get_model())
        basis = {}; stall = 0; tries = 0
        while stall < 40 and len(basis) < self.n:
            tries += 1
            extra = [lit(v, self.rng.random() < 0.5) for v in self.rng.sample(self.names, min(6, self.n))]
            if not self.s.solve(assumptions=ass + extra):
                continue
            stall = 0 if insert(self.vec(self.s.get_model()) ^ first, basis) else stall + 1
        stats['sampled'] += tries
        forced = []
        while True:
            comp = [v for v in complement(basis, self.n) if reduce_forced(v, forced)]
            if not comp:
                break
            v = comp[0]
            T = [self.names[i] for i in range(self.n) if v >> i & 1]
            c = bin(v & first).count('1') % 2
            stats['xor_checks'] += 1
            m = self.xor_witness(ass, T, 1 - c)
            if m is None:
                forced.append(v)
            else:
                insert(self.vec(m) ^ first, basis)
        return forced

    def close(self):
        self.s.delete()


def reduce_forced(v, forced):
    """True when v is not in the span of the vectors already proved forced."""
    b = {}
    for f in forced:
        insert(f, b)
    return reduce(v, b) != 0


def analyse(V, n):
    """Forced names, tied groups, and the wider parities modulo W with their least widths (in groups)."""
    basis = {}
    for v in V:
        insert(v, basis)
    rep = [reduce(1 << i, basis) for i in range(n)]
    single = [i for i in range(n) if rep[i] == 0]
    groups = {}
    for i in range(n):
        if rep[i]:
            groups.setdefault(rep[i], []).append(i)
    gid = {}
    for g, (r, members) in enumerate(groups.items()):
        for i in members:
            gid[i] = g
    dimW = len(single) + sum(len(m) - 1 for m in groups.values())
    extra = len(basis) - dimW
    widths = []
    if extra:
        # the quotient: map each vector of V to the set of groups where it is odd; W maps to zero
        Wb = {}
        for i in single:
            insert(1 << i, Wb)
        for m in groups.values():
            for j in m[1:]:
                insert((1 << m[0]) | (1 << j), Wb)
        qb = {}
        for v in V:
            r = reduce(v, Wb)
            if r:
                q = 0
                for i in range(n):
                    if r >> i & 1:
                        q ^= 1 << gid[i]
                insert(q, qb)
        qv = list(qb.values())
        least = []
        if len(qv) <= 16:
            for mask in range(1, 1 << len(qv)):
                q = 0
                for j in range(len(qv)):
                    if mask >> j & 1:
                        q ^= qv[j]
                widths.append(bin(q).count('1')); least.append(q)
        else:
            widths = [bin(q).count('1') for q in qv]; least = list(qv)
        w0 = min(widths)
        reps = []
        glist = list(groups.values())
        for q, w in zip(least, widths):
            if w == w0 and len(reps) < 4:
                reps.append(sorted(glist[g][0] for g in range(len(glist)) if q >> g & 1))
    else:
        reps = []
    return {'dimV': len(basis), 'dimW': dimW, 'extra': extra, 'forced_names': len(single), 'forced': single,
            'tied_groups': sum(1 for m in groups.values() if len(m) > 1), 'least_width': min(widths) if widths else None,
            'widths': sorted(Counter(widths).items()), 'least_sets': reps}


def grade(P, pin_names, T):
    """Missing words on S = pin + T (from the whole stage), whether every part is free, and whether the join of its parts
    already gives its allowed words (implied by its parts)."""
    from itertools import product
    S = sorted(set(pin_names) | {P.names[i] for i in T})
    def allowed(names):
        return {w for w in product((0, 1), repeat=len(names)) if P.s.solve(assumptions=[lit(v, b) for v, b in zip(names, w)])}
    A = allowed(S)
    parts = {u: allowed([v for v in S if v != u]) for u in S}
    free = all(len(parts[u]) == 2 ** (len(S) - 1) for u in S)
    join = {w for w in product((0, 1), repeat=len(S))
            if all(tuple(b for v, b in zip(S, w) if v != u) in parts[u] for u in S)}
    return {'set': S, 'size': len(S), 'missing': len(S) and 2 ** len(S) - len(A), 'parts_free': free, 'implied_by_parts': join == A}


def reduced_extra(knots, pin, forced_vals, rng):
    """The negative control: keep only knots holding a forced name (they become two-name conditions); e must be 0."""
    keep = [k for k in knots if any(v in forced_vals for v in k)]
    if not keep:
        return 0
    Q = Pinned(keep, rng)
    V = Q.forced_space([l for l in pin if abs(l) - 1 in Q.idx], Counter())
    e = analyse(V, Q.n)['extra']
    Q.close()
    return e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('history'); ap.add_argument('read', type=int); ap.add_argument('lo', type=int); ap.add_argument('hi', type=int)
    ap.add_argument('out'); ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--pairs', type=int, default=0, help='a seeded sample of this many pairs (0: every pair)')
    ap.add_argument('--pins', default='', help='a JSON list of pairs to read instead')
    a = ap.parse_args()
    t0 = time.time()
    kn = stage_at(a.history, a.read)
    P = Pinned(kn, random.Random(a.seed))
    window = [v for v in P.names if a.lo <= v < a.hi]
    stats = Counter(); rows = []; summary = Counter()
    thirds = {}
    for k in kn:
        for i in range(3):
            thirds.setdefault(tuple(sorted((k[i], k[(i + 1) % 3]))), set()).add(k[(i + 2) % 3])
    pairs = list(combinations(window, 2))
    if a.pairs:
        pairs = random.Random(a.seed + 1).sample(pairs, min(a.pairs, len(pairs)))
    if a.pins:
        pairs = [tuple(p) for p in json.loads(Path(a.pins).read_text())]
    bad_forced = 0
    for x, y in pairs:
        for kind, pin in (('eq', [lit(x, 0), lit(y, 0)]), ('ne', [lit(x, 0), lit(y, 1)])):
            V = P.forced_space(pin, stats)
            r = analyse(V, P.n)
            forced_names = {P.names[i] for i in r.pop('forced')}
            want = {x, y} | (thirds.get((x, y), set()) if kind == 'eq' else set())
            if forced_names != want:
                bad_forced += 1
            summary[f"{kind} extra {r['extra']}"] += 1
            if r['extra']:
                r['graded'] = [grade(P, (x, y), T) for T in r['least_sets']]
                r['least_sets'] = [[P.names[i] for i in T] for T in r['least_sets']]
                fv = {v: None for v in forced_names}
                r['negative_control_extra'] = reduced_extra(kn, pin, fv, random.Random(7))
                rows.append({'pin': [x, y], 'kind': kind, **r})
    P.close()
    res = {'history': a.history, 'read': a.read, 'window': [a.lo, a.hi], 'names': P.n, 'knots': len(kn), 'stats': dict(stats),
           'pins_read': 2 * len(pairs), 'forced_name_mismatches': bad_forced,
           'summary': dict(summary), 'least_widths': dict(Counter(r['least_width'] for r in rows)),
           'seconds': round(time.time() - t0, 1), 'rows': rows}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res) + '\n')
    print(a.history, a.read, {k: v for k, v in res.items() if k in ('summary', 'least_widths', 'seconds', 'stats')})


if __name__ == '__main__':
    main()
