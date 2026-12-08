"""Regrade the census's demoted writes (nominal depth two, credited at depth one) with a wider support book.

Replay one tape with the frozen reader's code at a larger cap (supports kept per literal), probe each
listed write just before it is written, and check every depth-two reading found with an independent
solver on the literal stage: the panel full before, exactly the word and its complement lost after, and
2^d lower knots (2^(d-1) a side) whose omission alone returns the word. Also the archived join through the
same probe (after-ten tape, before birth 10), as a positive control. Run from the repository root:
  prlimit --as=4294967296 -- .venv/bin/python -B research/OWN-OUTPUT-JOINS-20261208-001/regrade.py TAPE.json --births 978 1270 --cap 48 OUT.json
"""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys
import time

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/RUNNING-CLOSINGS-20261207-001/reader'))
sys.path.insert(0, str(ROOT / 'research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution'))
from closings import Census   # noqa: E402


def nae(knots):
    out = []
    for a, b, c in knots:
        out += [[a + 1, b + 1, c + 1], [-(a + 1), -(b + 1), -(c + 1)]]
    return out


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def independent(before, write, axes, word, causes):
    after = before + [tuple(write)]
    names = list(axes)
    target = tuple(c == '1' for c in word)
    comp = tuple(not t for t in target)
    with Solver(name='m22', bootstrap_with=nae(before)) as pre, Solver(name='m22', bootstrap_with=nae(after)) as post:
        for m in range(1 << len(names)):
            bits = tuple(bool(m >> i & 1) for i in range(len(names)))
            w = [lit(v, b) for v, b in zip(names, bits)]
            if not pre.solve(assumptions=w):
                return {'passes': False, 'failed': 'not_full_before'}
            if (not post.solve(assumptions=w)) != (bits == target or bits == comp):
                return {'passes': False, 'failed': 'table'}
    w = [lit(v, c == '1') for v, c in zip(names, word)]
    ret = []
    for k in causes:
        with Solver(name='m22', bootstrap_with=nae([kn for i, kn in enumerate(after) if i != k])) as s:
            if s.solve(assumptions=w):
                ret.append(k)
    return {'passes': len(ret) == len(causes), 'returning': ret}


def main():
    p = ArgumentParser()
    p.add_argument('tape'); p.add_argument('out')
    p.add_argument('--births', type=int, nargs='+', required=True)
    p.add_argument('--cap', type=int, default=48)
    a = p.parse_args()
    t0 = time.time()
    d = json.loads(Path(a.tape).read_text())
    from sim import lower
    V = d['lower']
    base = [tuple(sorted(k)) for k in (d.get('base') or lower(V))]
    acc = [(tuple(t), k == 'fresh') for t, k in d['accepted']]
    C = Census(base, V, cap=a.cap)
    want = set(a.births)
    rows = []
    for i, (knot, fresh) in enumerate(acc[:max(want)], 1):
        if i in want:
            r = C.probe(knot)
            row = {'birth': i, 'names': C.n, 'knot': list(knot), 'credited': r['credited'], 'depth': r.get('depth'),
                   'nominal_depth': r.get('nominal_depth'), 'axes': r.get('axes'), 'word': r.get('word'),
                   'causes': r.get('causes'), 'fails': r.get('fails'), 'seconds': round(time.time() - t0, 1)}
            if r['credited']:
                row['independent'] = independent(base + list(C.upper), knot, r['axes'], r['word'], r['causes'])
            rows.append(row)
            print(json.dumps({k: row[k] for k in ('birth', 'credited', 'depth', 'nominal_depth', 'seconds')}),
                  row.get('independent', {}).get('passes'), flush=True)
        C.write(knot, fresh)
    Path(a.out).write_text(json.dumps({'tape': a.tape, 'cap': a.cap, 'rows': rows, 'seconds': round(time.time() - t0, 1)}, indent=1) + '\n')


if __name__ == '__main__':
    main()
