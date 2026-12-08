"""Referee R1, own code: the race inequality m_T / m_end >= q on stored walk-law stages.

For each evaluated race and stage (the stage a raw draw sees while the race is open), with P held pairs:
  m_T   the raw chance that the draw is the race's target (fresh offer on the prescribed pair(s), or the old knot by
        every held pair of it and every walk),
  m_hi  the raw chance of every draw that touches D and is not refused for a trivial reason (third in the pair, or the
        knot already written): an upper bound on m_end that uses no gate at all,
  m_lo  the chance of the admitted fresh offers touching D plus m_T: a lower bound on m_end,
so lo = m_T/m_hi <= m_T/m_end <= m_T/m_lo = hi. On stages with at most SMALL names, m_end itself is computed exactly
with rational walk ends and an own gate (faithfulness by enumerating every solution of the stage with the offer).
The walk's end law from a start v is s Q (I - (1-s) Q)^(-1) (Q the uniform step to a partner, length >= 1, stopping
with chance s after each step); it is computed by an LU solve (float) or by Gauss-Jordan over fractions (small stages).
q is the race's bound from Lemma 2 of SELF-LAYER-LAW with the frozen degrees (asserted on every stage).
Run: OPENBLAS_NUM_THREADS=4 prlimit --as=8589934592 -- .venv/bin/python -B \
        research/PATTERN-RATE-20261208-001/referee-R1/r_ratio.py
"""
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import json
import sys
import time

import numpy as np
from scipy.linalg import lu_factor, lu_solve

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r_census as rc  # own code

S = 0.5
SMALL = 20


class Stage:
    def __init__(self, knots):
        self.knots = knots
        self.n = 1 + max(max(k) for k in knots)
        self.nb = [set() for _ in range(self.n)]
        for k in knots:
            for a in k:
                self.nb[a].update(v for v in k if v != a)
        self.pairs = sorted({(a, c) for k in knots for a, c in combinations(k, 2)})
        self.written = set(knots)
        self.by_name = defaultdict(list)
        for k in knots:
            for a in k:
                self.by_name[a].append(k)
        self._lu = None
        self._rows, self._cols = {}, {}

    def deg(self, x):
        return len(self.nb[x])

    def fan(self, p, q):
        """True when a fresh name on (p, q) is refused: two written knots (u, v, p), (u, v, q)."""
        for k in self.by_name[p]:
            if q in k:
                continue
            u, v = (w for w in k if w != p)
            if tuple(sorted((u, v, q))) in self.written:
                return True
        return False

    # float walk ends
    def _factor(self):
        if self._lu is None:
            n = self.n
            Q = np.zeros((n, n))
            for v in range(n):
                for w in self.nb[v]:
                    Q[v, w] = 1.0 / len(self.nb[v])
            self.Q = Q
            M = np.eye(n) - (1 - S) * Q
            self._lu = lu_factor(M)
        return self._lu

    def row(self, v):
        """End law of a walk started at v (float)."""
        if v not in self._rows:
            self._factor()
            e = np.zeros(self.n)
            e[v] = 1.0
            # G = s Q M^-1, row v: (s e_v Q) M^-1 -> solve M^T g = s Q^T e_v
            self._rows[v] = lu_solve(self._lu, S * self.Q[v], trans=1)
        return self._rows[v]

    def col(self, x):
        """Chance of ending at x from every start (float): s Q M^-1 e_x."""
        if x not in self._cols:
            self._factor()
            e = np.zeros(self.n)
            e[x] = 1.0
            self._cols[x] = S * self.Q @ lu_solve(self._lu, e)
        return self._cols[x]

    # exact walk ends
    def exact_G(self):
        n = self.n
        Q = [[Fraction(1, len(self.nb[v])) if w in self.nb[v] else Fraction(0) for w in range(n)] for v in range(n)]
        M = [[(Fraction(1) if v == w else Fraction(0)) - (1 - Fraction(S)) * Q[v][w] for w in range(n)] for v in range(n)]
        inv = [[Fraction(1) if v == w else Fraction(0) for w in range(n)] for v in range(n)]
        for c in range(n):
            piv = next(r for r in range(c, n) if M[r][c] != 0)
            M[c], M[piv] = M[piv], M[c]
            inv[c], inv[piv] = inv[piv], inv[c]
            f = M[c][c]
            M[c] = [x / f for x in M[c]]
            inv[c] = [x / f for x in inv[c]]
            for r in range(n):
                if r != c and M[r][c] != 0:
                    g = M[r][c]
                    M[r] = [x - g * y for x, y in zip(M[r], M[c])]
                    inv[r] = [x - g * y for x, y in zip(inv[r], inv[c])]
        G = [[Fraction(S) * sum(Q[v][k] * inv[k][w] for k in range(n) if Q[v][k]) for w in range(n)] for v in range(n)]
        return G


class Gate:
    """Own gate on small stages: faithfulness of the stage with the offer, by enumerating every solution."""

    def __init__(self, st):
        self.st = st
        n = st.n
        x = np.arange(1 << n, dtype=np.uint32)
        ok = np.ones(len(x), dtype=bool)
        for a, b, c in st.knots:
            xa, xb, xc = (x >> a) & 1, (x >> b) & 1, (x >> c) & 1
            ok &= ~((xa == xb) & (xb == xc))
        self.sols = x[ok]
        self.cache = {}

    @staticmethod
    def faithful(sols, n, written):
        tri = np.array(list(combinations(range(n), 3)), dtype=np.uint32)
        bits = [((sols[None, :] >> tri[:, i, None]) & 1).astype(np.uint8) for i in range(3)]
        code = (bits[0] << 2) | (bits[1] << 1) | bits[2]
        present = np.zeros((len(tri), 8), dtype=bool)
        for w in range(8):
            present[:, w] = (code == w).any(axis=1)
        need = np.ones((len(tri), 8), dtype=bool)
        wr = np.array([tuple(t) in written for t in tri.tolist()])
        need[wr, 0] = False
        need[wr, 7] = False
        return not (need & ~present).any()

    def admits(self, t):
        if t in self.cache:
            return self.cache[t]
        st = self.st
        n = st.n
        written = st.written | {t}
        if max(t) >= n:  # fresh name n on the pair
            p, q = t[0], t[1]
            s0 = self.sols
            pq_equal = ((s0 >> p) & 1) == ((s0 >> q) & 1)
            z0 = s0 | np.uint32(0)  # z = 0
            z1 = s0 | np.uint32(1 << n)  # z = 1
            # z must differ from p when p == q
            keep0 = ~pq_equal | (((s0 >> p) & 1) == 1)
            keep1 = ~pq_equal | (((s0 >> p) & 1) == 0)
            sols = np.concatenate((z0[keep0], z1[keep1]))
            res = self.faithful(sols, n + 1, written)
        else:
            a, b, c = t
            s0 = self.sols
            xa, xb, xc = (s0 >> a) & 1, (s0 >> b) & 1, (s0 >> c) & 1
            sols = s0[~((xa == xb) & (xb == xc))]
            res = len(sols) > 0 and self.faithful(sols, n, written)
        self.cache[t] = res
        return res


def masses(st, b, D, target, exact=None):
    """Return m_T, m_hi, m_lo and (if exact) m_end, in units of one raw draw. exact = (G, gate)."""
    P = len(st.pairs)
    one = Fraction(1) if exact else 1.0
    bb = Fraction(b).limit_denominator(1000) if exact else b
    mT = m_hi = m_fresh = 0 * one
    m_end = 0 * one
    old = defaultdict(lambda: 0 * one)
    for p, q in st.pairs:
        touch = p in D or q in D
        if touch:
            m_hi += (1 - bb) / P
            adm = not st.fan(p, q)
            if exact:
                adm2 = exact[1].admits((p, q, st.n))
                assert adm == adm2, ('fan rule against enumeration', p, q)
            if adm:
                m_fresh += (1 - bb) / P
                if target[0] == 'fresh' and (p, q) in target[1]:
                    mT += (1 - bb) / P
            xs = range(st.n)
        else:
            xs = D
        if exact:
            G = exact[0]
            rowp, rowq = G[p], G[q]
        elif touch:
            rowp, rowq = st.row(p), st.row(q)
        for x in xs:
            if x == p or x == q:
                continue
            t = tuple(sorted((p, q, x)))
            if t in st.written:
                continue
            if exact or touch:
                w = (rowp[x] + rowq[x]) / 2
            else:
                cx = st.col(x)
                w = (cx[p] + cx[q]) / 2
            mass = bb / P * w
            m_hi += mass
            old[t] += mass
            if target[0] == 'old' and t == target[1]:
                mT += mass
    m_lo = m_fresh + (mT if target[0] == 'old' else 0)
    if exact:
        m_end = m_fresh + sum(m for t, m in old.items() if exact[1].admits(t))
    return mT, m_hi, m_lo, (m_end if exact else None)


def q_bound(b, race):
    c = 1 + b / 2
    return {'launch': (1 - b) / c, 'race2': (1 - b) / (c * 5), 'race3': (1 - b) / (c * 9),
            'race4': b * 0.5 * S * (1 / 5) / (c * 13)}[race]


def races_of(ks, born, y):
    """The races of the attempt at y with D, target, frozen degrees, and the stage range [js, je] of draws seen."""
    rec, _ = rc.attempt(ks, born, y)
    out = []
    j0 = born[y]
    a, c = (v for v in ks[j0] if v != y)
    nk = len(ks)
    out.append(('launch', {y}, ('fresh', {tuple(sorted((a, y))), tuple(sorted((c, y)))}), {y: 2},
                j0 + 1, rec['ends'].get('launch', nk)))
    if rec.get('launch') != 'ok':
        return out, rec
    jl = rec['ends']['launch']
    z = next(v for v in ks[jl] if born[v] == jl)
    out.append(('race2', {y, z}, ('fresh', {tuple(sorted((y, z)))}), {y: 3, z: 2}, jl + 1, rec['ends'].get('race2', nk)))
    if rec.get('race2') != 'u':
        return out, rec
    j2 = rec['ends']['race2']
    u = next(v for v in ks[j2] if born[v] == j2)
    out.append(('race3', {y, z, u}, ('fresh', {tuple(sorted((y, z)))}), {y: 4, z: 3, u: 2}, j2 + 1,
                rec['ends'].get('race3', nk)))
    if rec.get('race3') != 'v_on_yz':
        return out, rec
    j3 = rec['ends']['race3']
    v = next(w for w in ks[j3] if born[w] == j3)
    out.append(('race4', {y, z, u, v}, ('old', tuple(sorted((y, u, v)))), {y: 5, z: 4, u: 2, v: 2}, j3 + 1,
                rec['ends'].get('race4', nk)))
    return out, rec


def points(js, je, k):
    if je - js + 1 <= k:
        return list(range(js, je + 1))
    return sorted({js + round(i * (je - js) / (k - 1)) for i in range(k)})


def run(arm, b, seeds_full, seeds_rare, launch_every, per_race):
    paths = {p.name: p for p in rc.ARMS[arm]}
    res = defaultdict(lambda: {'evals': 0, 'min_lo_over_q': float('inf'), 'max_hi': 0.0, 'min_lo': float('inf'),
                               'exact_evals': 0, 'min_exact_over_q': float('inf'), 'lo_le_exact_le_hi': True})
    race4_chance = []
    t0 = time.time()
    for p in rc.ARMS[arm]:
        ks = rc.load(p)
        if ks is None:
            continue
        seed = int(p.name.split('_s')[1].split('_')[0])
        if seed not in seeds_full and seed not in seeds_rare:
            continue
        born = rc.births(ks)
        cache = {}
        for y in range(4, max(born) + 1):
            races, rec = races_of(ks, born, y)
            for race, D, target, degs, js, je in races:
                if seed not in seeds_full and race in ('launch', 'race2'):
                    continue
                if race == 'launch' and y % launch_every and born[y] >= 40:
                    continue
                q = q_bound(b, race)
                vals = []
                for j in points(js, min(je, len(ks)), per_race):
                    if j not in cache:
                        cache.clear() if len(cache) > 64 else None
                        cache[j] = Stage(ks[:j])
                    st = cache[j]
                    for x, d in degs.items():
                        assert st.deg(x) == d, (arm, seed, y, race, j, x, st.deg(x), d)
                    mT, m_hi, m_lo, _ = masses(st, b, D, target)
                    lo, hi = mT / m_hi, mT / m_lo
                    r = res[race]
                    r['evals'] += 1
                    r['min_lo_over_q'] = min(r['min_lo_over_q'], lo / q)
                    r['min_lo'] = min(r['min_lo'], lo)
                    r['max_hi'] = max(r['max_hi'], hi)
                    vals.append((lo, hi))
                    if st.n <= SMALL:
                        key = ('exact', j)
                        if key not in cache:
                            cache[key] = (st.exact_G(), Gate(st))
                        mTe, m_hie, m_loe, m_ende = masses(st, b, D, target, exact=cache[key])
                        ex = mTe / m_ende
                        r['exact_evals'] += 1
                        r['min_exact_over_q'] = min(r['min_exact_over_q'], float(ex) / q)
                        if not (mTe / m_hie <= ex <= mTe / m_loe):
                            r['lo_le_exact_le_hi'] = False
                        if abs(float(mTe / m_hie) - lo) > 1e-9:
                            r['float_vs_exact_lo_mismatch'] = True
                if race == 'race4':
                    race4_chance.append({'seed': seed, 'y': y, 'outcome': rec.get('race4'),
                                         'lo_min': min(v[0] for v in vals), 'lo_max': max(v[0] for v in vals),
                                         'hi_min': min(v[1] for v in vals), 'hi_max': max(v[1] for v in vals)})
        print(arm, seed, round(time.time() - t0, 1), {k: {kk: (round(vv, 4) if isinstance(vv, float) else vv)
                                                          for kk, vv in v.items()} for k, v in res.items()}, flush=True)
    return {k: dict(v) for k, v in res.items()}, race4_chance


def main():
    arm = sys.argv[1]
    b = {'walk_c0.5': 0.5, 'walk_c0.9': 0.9}[arm]
    seeds = [int(p.name.split('_s')[1].split('_')[0]) for p in rc.ARMS[arm]]
    res, r4 = run(arm, b, seeds_full=set(seeds), seeds_rare=set(seeds), launch_every=2, per_race=5)
    out = {'arm': arm, 'q': {r: q_bound(b, r) for r in ('launch', 'race2', 'race3', 'race4')}, 'races': res, 'race4': r4}
    resolved = [x for x in r4 if x['outcome'] in ('old_inside', 'fresh_inside', 'other')]
    out['race4_expected_successes_range'] = [sum(x['lo_min'] for x in resolved), sum(x['hi_max'] for x in resolved),
                                             len(resolved)]
    (Path(__file__).resolve().parent / f'r_ratio_{arm}.json').write_text(json.dumps(out, indent=1, default=float) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'race4'}, indent=1, default=float))


if __name__ == '__main__':
    main()
