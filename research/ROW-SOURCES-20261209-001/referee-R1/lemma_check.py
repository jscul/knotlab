"""Referee R1: the advisor's lemma (e) on the 51 passing rows, read directly: for the passing knot (x, y, t), is x or y
joint (forced under the four pins, not with c or with d unpinned) for some value v, and is that knot admissible for t
(present when t first falls, x and y falling no later)?
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/ROW-SOURCES-20261209-001/referee-R1/lemma_check.py
"""
from collections import Counter
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import HERE, load, rows02   # noqa: E402
from depthcheck import Prefix   # noqa: E402  (own code)


def main():
    C = Counter(); out = []
    cache = {}
    for f in sorted((HERE / 'p1').glob('*.json')):
        d = json.loads(f.read_text())
        for r in d['rows']:
            if not r['passes']:
                continue
            name = d['stage']
            if name not in cache:
                cache[name] = load(name)
            lower, upper = cache[name]
            row = next(x for x in rows02(name) if x['set'] == r['set'])
            P = lower + upper[:row['birth']]
            a, b = row['pair']; t = row['third']; c_, d_ = [x for x in row['set'] if x not in (a, b)]
            car = next(cd for cd in r['candidates'] if cd.get('passes'))['carrier']
            x, y = [v for v in car if v != t]
            ki = P.index(tuple(car))
            ps = Prefix(P)
            born = {}
            for i, k in enumerate(P):
                for z in k:
                    born.setdefault(z, i)

            def fall(A, z):
                lo, hi = born[z] + 1, len(P)
                while lo < hi:
                    mid = (lo + hi) // 2
                    if ps.forced(A, z, mid) is not None:
                        hi = mid
                    else:
                        lo = mid + 1
                return lo
            rec = {'stage': name, 'set': r['set'], 'carrier': car, 'held': r['held'], 'by_value': {}}
            for v in (0, 1):
                A = {a: 0, b: 0, c_: v, d_: v}; Ac = {a: 0, b: 0, d_: v}; Ad = {a: 0, b: 0, c_: v}
                jx = [ps.forced(A, z) is not None and ps.forced(Ac, z) is None and ps.forced(Ad, z) is None for z in (x, y)]
                ft = fall(A, t); fx = fall(A, x); fy = fall(A, y)
                adm = ki < ft and fx <= ft and fy <= ft
                rec['by_value'][v] = {'x_or_y_joint': any(jx), 'carrier_admissible_for_t': adm, 'fall_t': ft,
                                      'carrier_index': ki, 'fall_x': fx, 'fall_y': fy}
            ps.close()
            C['passing rows'] += 1
            C['x or y joint for some value (lemma e)'] += any(rec['by_value'][v]['x_or_y_joint'] for v in (0, 1))
            C['passing knot admissible for t for some value'] += any(rec['by_value'][v]['carrier_admissible_for_t'] for v in (0, 1))
            C['joint parent and admissible for the same value'] += any(rec['by_value'][v]['x_or_y_joint'] and rec['by_value'][v]['carrier_admissible_for_t'] for v in (0, 1))
            C['passing knot admissible for t for both values'] += all(rec['by_value'][v]['carrier_admissible_for_t'] for v in (0, 1))
            out.append(rec)
    (HERE / 'lemma_check.json').write_text(json.dumps({'tallies': dict(C), 'rows': out}, indent=1) + '\n')
    print(dict(C))
    for rec in out:
        if not all(rec['by_value'][v]['carrier_admissible_for_t'] for v in (0, 1)):
            print(rec['stage'], rec['set'], rec['held'], {v: (o['x_or_y_joint'], o['carrier_admissible_for_t'], o['carrier_index'], o['fall_t'], o['fall_x'], o['fall_y']) for v, o in rec['by_value'].items()})


if __name__ == '__main__':
    main()
