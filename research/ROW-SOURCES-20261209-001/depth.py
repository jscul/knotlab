"""Part 2: how deep the sources of a native (0, 2) reading go, read from the states with no reader (the advisor's recursion).

For a row (a, b, c, d) made at the write (a, b, t), on the stage P before the write, and each value v of c = d, pin
a = b = 0 and c = d = v (the global flip covers a = b = 1).
  - A fact Phi(z): the pins force z. Its fall: the least prefix of P on which they force it (monotone once z is born).
  - Joint: Phi(z) holds but neither pin set with c unpinned, nor with d unpinned, forces z; it reads the distinction (c, d).
  - A carrier of Phi(z): a knot (p, q, z) whose p and q the pins force, both opposite to z.
  - The recursion starts at t (joint on every row, asserted). For a joint fact it takes each carrier whose p and q lie
    closer to the pinned names (in knot steps) than z, and recurses into the parents that are joint. A carrier with no joint
    parent is a joining knot: one parent reads c (with a = b) and the other d; the two four-name facts there are recorded
    (their words, whether every part is free, their falls). A joint fact with no such carrier is open: its depth is a floor.
    A fall inside a supplied start (the 94 lower) stops the branch there.
  - The depth rho_v of a carrier choice is 1 plus the largest depth of its joint parents; of a fact, the least over its
    carriers (the greatest is reported too). rho_v of the row is the depth of t.
A carrier must be present when the fact first holds, and its parents' facts must hold no later (a cycle is cut by the
recursion stack). Knots from the pins are reported two ways: rounds of one-knot propagation (none when the pins force a
name only by case analysis) and steps in the knot graph.
Run from the repository root:
  .venv/bin/python -B research/ROW-SOURCES-20261209-001/depth.py STAGE OUT
"""
from collections import deque
from itertools import product
from pathlib import Path
import argparse
import json
import sys
import time

from pysat.solvers import Cadical195

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/COPY-UP-20261208-001'))
from copyup import load_stage, signed   # noqa: E402


def lit(v, b):
    return (v + 1) if b else -(v + 1)


class Stage:
    def __init__(self, knots):
        self.knots = knots
        self.s = Cadical195()
        for k in knots:
            self.s.add_clause([v + 1 for v in k]); self.s.add_clause([-(v + 1) for v in k])

    def forced(self, ass, z):
        z0 = self.s.solve(assumptions=ass + [lit(z, 0)]); z1 = self.s.solve(assumptions=ass + [lit(z, 1)])
        if z0 and z1:
            return None
        assert z0 or z1, 'pins have no state'
        return 0 if z0 else 1

    def words(self, S):
        return [''.join(map(str, w)) for w in product((0, 1), repeat=len(S)) if not self.s.solve(assumptions=[lit(v, b) for v, b in zip(S, w)])]

    def close(self):
        self.s.delete()


def rounds(knots, pins):
    """Knots from the pins: the round at which one-knot propagation forces each name (a knot with two names forced equal
    forces its third the other way). Names the pins force only by case analysis get no round."""
    val = dict(pins); rnd = {v: 0 for v in pins}
    r = 0
    while True:
        r += 1; new = {}
        for k in knots:
            known = [x for x in k if x in val]
            if len(known) == 2 and val[known[0]] == val[known[1]]:
                z = next(x for x in k if x not in val)
                if z in new and new[z] != 1 - val[known[0]]:
                    raise AssertionError('propagation conflict')
                new[z] = 1 - val[known[0]]
        if not new:
            return rnd
        for z, b in new.items():
            val[z] = b; rnd[z] = r


def graph_distances(knots, sources):
    nb = {}
    for k in knots:
        for v in k:
            nb.setdefault(v, set()).update(u for u in k if u != v)
    dist = {v: 0 for v in sources}
    dq = deque(sources)
    while dq:
        v = dq.popleft()
        for u in nb.get(v, ()):
            if u not in dist:
                dist[u] = dist[v] + 1; dq.append(u)
    return dist


def fall(knots, ass, z, born):
    """Least prefix length (from z's birth) on which the pins force z."""
    lo, hi = born + 1, len(knots)
    while lo < hi:
        mid = (lo + hi) // 2
        st = Stage(knots[:mid]); f = st.forced(ass, z) is not None; st.close()
        if f:
            hi = mid
        else:
            lo = mid + 1
    st = Stage(knots[:lo]); assert st.forced(ass, z) is not None; st.close()
    if lo - 1 > born:
        st = Stage(knots[:lo - 1]); assert st.forced(ass, z) is None; st.close()
    return lo


def four_name(st, S):
    m = st.words(S)
    free = all(not st.words([v for v in S if v != u]) for u in S)
    return {'set': S, 'missing': m, 'parts_free': free}


def depth_of(row, P, nbase, v):
    a, b = row['pair']; t = row['third']
    c, d = [x for x in row['set'] if x not in (a, b)]
    A = [lit(a, 0), lit(b, 0), lit(c, v), lit(d, v)]
    Ac = [lit(a, 0), lit(b, 0), lit(d, v)]; Ad = [lit(a, 0), lit(b, 0), lit(c, v)]
    st = Stage(P)
    born = {}
    for i, k in enumerate(P):
        for x in k:
            born.setdefault(x, i)
    dist = rounds(P, {a: 0, b: 0, c: v, d: v})
    gdist = graph_distances(P, [a, b, c, d])
    memo = {}; facts = {}

    def info(z):
        if z in facts:
            return facts[z]
        val = st.forced(A, z)
        joint = val is not None and st.forced(Ac, z) is None and st.forced(Ad, z) is None
        facts[z] = {'z': z, 'value': val, 'joint': joint, 'dist': dist.get(z), 'graph_dist': gdist.get(z)}
        return facts[z]

    def rec(z, stack):
        if z in memo:
            return memo[z]
        f = info(z)
        f['fall'] = fall(P, A, z, born[z])
        if f['fall'] <= nbase:
            memo[z] = {'depth': 1, 'status': 'lower'}
            return memo[z]
        carriers = []
        for k in P:
            if z not in k:
                continue
            p, q = [x for x in k if x != z]
            fp, fq = info(p), info(q)
            if fp['value'] is None or fq['value'] is None or fp['value'] == f['value'] or fq['value'] == f['value']:
                continue
            if P.index(k) >= f['fall']:
                continue   # the carrier must be present when the fact first holds
            for x in (p, q):
                if 'fall' not in facts[x]:
                    facts[x]['fall'] = fall(P, A, x, born[x])
            if facts[p]['fall'] > f['fall'] or facts[q]['fall'] > f['fall']:
                continue   # its parents must hold no later than the fact
            carriers.append((k, p, q))
        f['carriers'] = [list(k) for k, _, _ in carriers]
        f['fall_is_carrier'] = any(P.index(k) == f['fall'] - 1 for k, _, _ in carriers)
        options = []
        for k, p, q in carriers:
            kids = [x for x in (p, q) if info(x)['joint']]
            if not kids:
                fx = {x: four_name(st, sorted({a, b, c if st.forced(Ad, x) is not None else d, x})) for x in (p, q)}
                options.append({'carrier': list(k), 'depth': 1, 'status': 'joined', 'joining': fx,
                                'parent_falls': {x: fall(P, Ad if st.forced(Ad, x) is not None else Ac, x, born[x]) for x in (p, q)}})
                continue
            if any(x in stack for x in kids):
                continue
            subs = [rec(x, stack | {z}) for x in kids]
            options.append({'carrier': list(k), 'depth': 1 + max(s_['depth'] for s_ in subs),
                            'status': 'open' if any(s_['status'] == 'open' for s_ in subs) else ('lower' if any(s_['status'] == 'lower' for s_ in subs) else 'joined')})
        if not options:
            memo[z] = {'depth': 1, 'status': 'open'}
        else:
            best = min(options, key=lambda o: (o['status'] != 'joined', o['depth']))
            memo[z] = {'depth': best['depth'], 'max_depth': max(o['depth'] for o in options), 'status': best['status'],
                       'carriers': len(options), 'best': best}
        return memo[z]

    ft = info(t)
    assert ft['joint'], f'third {t} not joint for v={v}'
    out = rec(t, frozenset())
    out['facts'] = {str(z): {k_: f[k_] for k_ in ('value', 'joint', 'dist', 'graph_dist', 'fall', 'fall_is_carrier') if k_ in f} for z, f in facts.items() if 'fall' in f}
    out['dist_t'] = dist.get(t); out['graph_dist_t'] = gdist.get(t)
    st.close()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('stage'); ap.add_argument('out')
    a_ = ap.parse_args()
    t0 = time.time()
    name = Path(a_.out).name
    ex = json.loads((ROOT / 'research/SIXTEEN-TWELVE-20261208-001/exactness' / name).read_text())
    base, upper = load_stage(a_.stage)
    nbase = len(base) if not a_.stage.endswith('.json.gz') else 0
    res = []
    for row in ex['rows']:
        if not (row['pairs_before'] == 0 and row['pairs_after'] == 2) or signed(row['missing_after']) != (0, 2):
            continue
        i = row['birth']
        P = [tuple(sorted(k)) for k in base + upper[:i]]
        rec = {'birth': i, 'write': row['write'], 'set': row['set'], 'pair': row['pair'], 'third': row['third'], 'by_value': {}}
        for v in (0, 1):
            rec['by_value'][str(v)] = depth_of(row, P, nbase, v)
        res.append(rec)
    out = {'stage': a_.stage, 'rows': len(res), 'seconds': round(time.time() - t0, 1), 'results': res}
    Path(a_.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a_.out).write_text(json.dumps(out) + '\n')
    from collections import Counter
    print(a_.stage, len(res), Counter((r['by_value']['0']['depth'], r['by_value']['1']['depth']) for r in res).most_common(6), out['seconds'], 's')


if __name__ == '__main__':
    main()
