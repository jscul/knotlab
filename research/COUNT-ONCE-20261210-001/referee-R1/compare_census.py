"""Compare the referee's census (census_N.txt) with the authors' out/census_N.json, row by row and in totals."""
from collections import Counter
from math import comb
import json, sys
HERE = __file__.rsplit('/', 1)[0]
res = {}
for n in (4, 5, 6, 7, 8):
    mine = Counter(); mine_exact_tau = Counter(); sw = Counter(); swtot = 0; joined = Counter(); bym_tau1 = Counter()
    rows_mine = Counter()
    for line in open(f'{HERE}/census_{n}.txt'):
        m, t, top, j, s, c = map(int, line.split())
        tc = min(t, 3)
        mine[tc] += c; mine_exact_tau[t] += c
        if s: sw[tc] += c; swtot += c
        if j: joined[tc] += c
        if t == 1: bym_tau1[m] += c
        rows_mine[(m, tc, top, j, s)] += c
    d = json.load(open(f'{HERE}/../out/census_{n}.json'))
    rows_theirs = Counter()
    for r in d['rows']:
        rows_theirs[(r['knots'], r['tau'], r['top'], int(r['joined']), None if r.get('single_write') is None else int(r['single_write']))] += r['count']
    if n == 8:  # authors did not flag single-write at 8 names: compare without it
        a = Counter(); [a.__setitem__(k[:4], a[k[:4]] + v) for k, v in rows_mine.items()]
        b = Counter(); [b.__setitem__(k[:4], b[k[:4]] + v) for k, v in rows_theirs.items()]
    else:
        a, b = rows_mine, rows_theirs
    tot = sum(mine.values())
    # one-name formula
    def N1(m):
        s = n * sum((-1) ** k * comb(n - 1, k) * comb(comb(n - 1 - k, 2), m) for k in range(n))
        return s - (comb(n, 2) if m == n - 2 else 0)
    f_ok = all(N1(m) == bym_tau1.get(m, 0) for m in range(0, comb(n - 1, 2) + 2))
    res[n] = {'total': tot, 'by_tau_capped': dict(sorted(mine.items())), 'by_tau_exact': dict(sorted(mine_exact_tau.items())),
              'share_by_tau_capped': {k: round(v / tot, 4) for k, v in sorted(mine.items())},
              'single_write': swtot, 'single_write_by_tau': dict(sorted(sw.items())),
              'not_single_write_share': round(1 - swtot / tot, 5),
              'pair_joined_by_tau': dict(sorted(joined.items())),
              'rows_identical_to_authors': a == b, 'authors_total': d['faithful_using_every_name'],
              'authors_by_tau': d['by_tau'], 'N1_formula_matches_every_level': f_ok}
    print(n, json.dumps(res[n]))
json.dump(res, open(f'{HERE}/census_compare.json', 'w'), indent=1)
