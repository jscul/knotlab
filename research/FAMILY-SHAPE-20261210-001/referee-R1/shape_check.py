"""Referee R1 (FAMILY-SHAPE): own three-part reads of drawn members, written without the authors' modules.

For each drawn stage:
  * three-part splits are counted as proper 3-colourings of the pair graph (two names joined when some knot holds
    both), by a forward-checking search with smallest-domain choice; splits = colourings / 3! (every knot uses all
    three colours, so no colour is empty);
  * the fewest knots missing a split, for stages with no split:
      - z3's Optimize (soft Distinct per knot; a different solver from the authors' RC2 MaxSAT), with a time limit;
      - for stages with a common name h, exactly: |pairs| - maxcut(pair graph on the other names), since putting any
        other name in h's part only loses knots (C brute force, maxcut.c);
  * tau = 1 (a common name) is recorded.
Compares with the authors' split_*.json / mult_*.json when given.
Usage: python shape_check.py OUT.json DRAW.json[:SPLIT.json[:MULT.json]] ...
"""
from itertools import combinations
from pathlib import Path
import json
import subprocess
import sys
import time

import z3

HERE = Path(__file__).resolve().parent


def pair_graph(K, n):
    adj = [0] * n
    for k in K:
        for a, b in combinations(k, 2):
            adj[a] |= 1 << b
            adj[b] |= 1 << a
    return adj


def count_colourings(K, n, cap=10 ** 6):
    adj = pair_graph(K, n)
    dom = [7] * n
    col = [-1] * n
    found = []
    sols = [0]

    def rec(unassigned):
        if sols[0] >= cap:
            return
        if not unassigned:
            sols[0] += 1
            if len(found) < 4:
                found.append(list(col))
            return
        v = min(unassigned, key=lambda u: (bin(dom[u]).count('1'), -bin(adj[u]).count('1')))
        rest = [u for u in unassigned if u != v]
        d = dom[v]
        for c in range(3):
            if not d >> c & 1:
                continue
            col[v] = c
            changed = []
            ok = True
            nb = adj[v]
            for u in rest:
                if nb >> u & 1 and dom[u] >> c & 1:
                    dom[u] &= ~(1 << c)
                    changed.append(u)
                    if dom[u] == 0:
                        ok = False
                        break
            if ok:
                rec(rest)
            for u in changed:
                dom[u] |= 1 << c
            col[v] = -1

    rec(list(range(n)))
    return sols[0], found


def canon(split):
    """Relabel parts by first appearance, so equal splits compare equal."""
    m = {}
    return tuple(m.setdefault(x, len(m)) for x in split)


def min_missing_z3(K, n, timeout_ms=120000):
    c = [z3.Int(f'c{v}') for v in range(n)]
    o = z3.Optimize()
    o.set('timeout', timeout_ms)
    for v in range(n):
        o.add(c[v] >= 0, c[v] <= 2)
    o.add(c[0] == 0)
    for a, b, d in K:
        o.add_soft(z3.Distinct(c[a], c[b], c[d]), 1)
    r = o.check()
    m = o.model()
    miss = sum(1 for a, b, d in K if len({m.eval(c[a]).as_long(), m.eval(c[b]).as_long(), m.eval(c[d]).as_long()}) < 3)
    return miss, str(r) == 'sat'   # optimal only when the check returned sat within the limit


def common_name(K, n):
    s = set(range(n))
    for k in K:
        s &= set(k)
    return sorted(s)


def min_missing_star(K, n, h):
    others = [v for v in range(n) if v != h]
    idx = {v: i for i, v in enumerate(others)}
    edges = [tuple(idx[x] for x in k if x != h) for k in K]
    inp = f'{len(others)} {len(edges)}\n' + '\n'.join(f'{a} {b}' for a, b in edges) + '\n'
    out = subprocess.run([str(HERE / 'maxcut')], input=inp, capture_output=True, text=True, check=True).stdout
    return len(edges) - int(out)


def main():
    out = sys.argv[1]
    res = {}
    for spec in sys.argv[2:]:
        parts = spec.split(':')
        d = json.loads(Path(parts[0]).read_text())
        n = d['n']
        theirs_split = json.loads(Path(parts[1]).read_text())['splits'] if len(parts) > 1 and parts[1] else None
        theirs_mult = json.loads(Path(parts[2]).read_text())['members'] if len(parts) > 2 and parts[2] else None
        rows = []
        t0 = time.time()
        for i, K in enumerate(d['stages']):
            K = [tuple(sorted(k)) for k in K]
            assert len(set(K)) == len(K)
            assert {v for k in K for v in k} == set(range(n)), 'a name is idle'
            cnt, found = count_colourings(K, n)
            assert cnt % 6 == 0
            row = {'i': i, 'knots': len(K), 'splits': cnt // 6, 'common': common_name(K, n)}
            if cnt:
                sp = found[0]
                row['split'] = canon(sp)
                row['sizes'] = sorted(sp.count(c) for c in range(3))
                row['missing'] = 0
            else:
                if row['common']:
                    row['missing'] = min_missing_star(K, n, row['common'][0])
                    row['method'] = 'maxcut'
                else:
                    mm, opt = min_missing_z3(K, n)
                    row['missing'] = mm
                    row['method'] = 'z3' if opt else 'z3-timeout(upper)'
            if theirs_split is not None:
                row['theirs_missing'] = theirs_split[i]['missing_knots']
                row['theirs_sizes'] = theirs_split[i]['part_sizes']
                if cnt and 'split' in theirs_split[i]:
                    row['same_split_as_theirs'] = canon(theirs_split[i]['split']) == row['split']
            if theirs_mult is not None:
                row['theirs_splits'] = theirs_mult[i]['splits']
            rows.append(row)
        three = [r for r in rows if r['splits']]
        distinct = sorted({r['split'] for r in three})
        summ = {'n': n, 'members': len(rows), 'exactly_three_part': len(three),
                'splits_per_member': sorted({r['splits'] for r in three}),
                'distinct_splits_among_three_part': len(distinct),
                'sizes': sorted({tuple(r['sizes']) for r in three}),
                'missing_sorted': sorted(r['missing'] for r in rows),
                'tau1_members': sum(1 for r in rows if r['common']),
                'agree_missing': all(r['missing'] == r.get('theirs_missing', r['missing']) for r in rows),
                'agree_splits': all(r['splits'] == r.get('theirs_splits', r['splits']) for r in rows),
                'agree_split_itself': all(r.get('same_split_as_theirs', True) for r in rows),
                'seconds': round(time.time() - t0, 1)}
        res[parts[0]] = {'summary': summ, 'rows': rows}
        print(parts[0], json.dumps(summ), flush=True)
    Path(out).write_text(json.dumps(res, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
