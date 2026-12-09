"""Part 1: B394's example test with no plant, on every native (0, 2) row.

The copy study showed (the referee's derivation) that the planted copy only copies the row's reading, so two of the
example's four conditions hold for every row with a legal copy, and the other two are statements about the native stage.
For a row (a, b, c, d) made at the write (a, b, t), and each knot (x, y, t) on the write's third other than the write:
  - Q = (a, b, x, y) is a one-pair implied knot on the stage just after the write;
  - S1: on that stage without the carrier (x, y, t), the row's four missing words all have states;
  - S2: on the stage without the write and without the carrier, with Q's missing words forbidden, the row's four words have
    no state.
A row passes when some knot gives all three. The six-name relation "a = b and c = d force x = y = 1 - a" is also read on the
stage just before the write, with and without the carrier.
Run from the repository root:
  .venv/bin/python -B research/ROW-SOURCES-20261209-001/rowmark.py STAGE OUT
"""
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


def solver(knots, extra=()):
    s = Cadical195()
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    for c in extra:
        s.add_clause(c)
    return s


def missing(s, S):
    return [''.join(map(str, w)) for w in product((0, 1), repeat=len(S)) if not s.solve(assumptions=[lit(v, b) for v, b in zip(S, w)])]


def has(s, S, w):
    return s.solve(assumptions=[lit(v, int(b)) for v, b in zip(S, w)])


def forbid(S, words):
    return [[-lit(v, int(b)) for v, b in zip(S, w)] for w in words]


def relation(knots, a, b, c, d, x, y):
    """Does the stage imply 'a = b and c = d force x = y = 1 - a', for both signs and both values?"""
    s = solver(knots); ok = True
    for al, v in product((0, 1), repeat=2):
        ass = [lit(a, al), lit(b, al), lit(c, v), lit(d, v)]
        if not s.solve(assumptions=ass):
            continue
        if s.solve(assumptions=ass + [lit(x, al)]) or s.solve(assumptions=ass + [lit(y, al)]):
            ok = False; break
    s.delete()
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('stage'); ap.add_argument('out')
    a_ = ap.parse_args()
    t0 = time.time()
    name = Path(a_.out).name
    ex = json.loads((ROOT / 'research/SIXTEEN-TWELVE-20261208-001/exactness' / name).read_text())
    base, upper = load_stage(a_.stage)
    out = []
    for row in ex['rows']:
        if not (row['pairs_before'] == 0 and row['pairs_after'] == 2):
            continue
        if signed(row['missing_after']) != (0, 2):
            continue
        i = row['birth']; write = tuple(sorted(row['write']))
        P = [tuple(sorted(k)) for k in base + upper[:i]]
        a, b = row['pair']; t = row['third']
        c, d = [v for v in row['set'] if v not in (a, b)]
        S = row['set']; rowmiss = row['missing_after']
        held = any(c in k and d in k for k in P)
        rec = {'birth': i, 'write': list(write), 'set': S, 'pair': [a, b], 'third': t, 'held': held, 'candidates': []}
        sw = solver(P + [write])
        for k in P:
            if t not in k:
                continue
            x, y = [v for v in k if v != t]
            if {x, y} & {a, b}:
                continue
            Q = sorted((a, b, x, y))
            qm = missing(sw, Q)
            qfree = all(not missing(sw, [v for v in Q if v != u]) for u in Q)
            one_pair = len(qm) == 2 and qfree
            r = {'carrier': list(k), 'Q': Q, 'Q_missing': qm, 'Q_one_pair': one_pair}
            if one_pair:
                s1 = solver([kk for kk in P if kk != k] + [write])
                r['S1'] = all(has(s1, S, w) for w in rowmiss); s1.delete()
                s2 = solver([kk for kk in P if kk != k], forbid(Q, qm))
                r['S2'] = not any(has(s2, S, w) for w in rowmiss); s2.delete()
                r['relation_before_write'] = relation(P, a, b, c, d, x, y)
                r['relation_without_carrier'] = relation([kk for kk in P if kk != k], a, b, c, d, x, y)
                r['passes'] = r['S1'] and r['S2']
            rec['candidates'].append(r)
        sw.delete()
        rec['passes'] = any(r.get('passes') for r in rec['candidates'])
        out.append(rec)
    res = {'stage': a_.stage, 'rows': len(out), 'passing': sum(r['passes'] for r in out),
           'passing_unheld': sum(r['passes'] and not r['held'] for r in out), 'passing_held': sum(r['passes'] and r['held'] for r in out),
           'seconds': round(time.time() - t0, 1), 'results': out}
    Path(a_.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a_.out).write_text(json.dumps(res) + '\n')
    print(a_.stage, {k: v for k, v in res.items() if k not in ('results', 'stage')})


if __name__ == '__main__':
    main()
