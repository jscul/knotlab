"""Referee R1, claim 5: the reader's credited share by class (count of base names in the close) under A454 (this study's
parts) against A461 at the same W read to about the same width (READY-DEPTH-TWO-20261208-001/parts, law A seeds 2, 6, 8
at W = 100 and seed 2 at W = 200, every birth to about 1,150 names), and against the finding's chosen comparison (ONE-HISTORY
law A seed 2 at W = 47 read to the end). Data files only; Fisher exact tests with scipy."""
from pathlib import Path
from collections import Counter
import gzip, json
from scipy.stats import fisher_exact
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def load(p):
    return json.loads(gzip.decompress(Path(p).read_bytes()))


def tally(files):
    allc, cred = Counter(), Counter()
    names = []
    for f in files:
        d = load(f)
        names.append(d['final_names'])
        for r in d['old_writes']:
            allc[r[2]] += 1
            cred[r[2]] += bool(r[5])
    return allc, cred, names


groups = {
    'A454 W=100 (s0,s1,s2)': [HERE.parent / f'parts/R_s{s}_W100.json.gz' for s in (0, 1, 2)],
    'A454 W=200 (s0)': [HERE.parent / 'parts/R_s0_W200.json.gz'],
    'A461 W=100 (A s2,s6,s8)': [ROOT / f'research/READY-DEPTH-TWO-20261208-001/parts/A_s{s}_W100.json.gz' for s in (2, 6, 8)],
    'A461 W=200 (A s2)': [ROOT / 'research/READY-DEPTH-TWO-20261208-001/parts/A_s2_W200.json.gz'],
    'A461 W=47 to end (A s2)': [ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001/runs/A_s2_W47_frozen.json.gz'],
}
res = {}
for g, files in groups.items():
    allc, cred, names = tally(files)
    res[g] = {'final_names': names, 'closes': dict(sorted(allc.items())), 'credited': dict(sorted(cred.items())),
              'total': [sum(cred.values()), sum(allc.values())]}
    print(g, 'names', names, 'by base names (credited/closes):',
          {k: f'{cred[k]}/{allc[k]}' for k in sorted(allc)}, 'total', f'{sum(cred.values())}/{sum(allc.values())}')
tests = {}
for a, b in (('A454 W=100 (s0,s1,s2)', 'A461 W=100 (A s2,s6,s8)'), ('A454 W=200 (s0)', 'A461 W=200 (A s2)')):
    for k in ('0', '1', '2'):
        x = res[a]['credited'].get(int(k), 0), res[a]['closes'].get(int(k), 0)
        y = res[b]['credited'].get(int(k), 0), res[b]['closes'].get(int(k), 0)
        odds, p = fisher_exact([[x[0], x[1] - x[0]], [y[0], y[1] - y[0]]])
        tests[f'{a} vs {b}, {k} base names'] = {'A454': x, 'A461': y, 'p_two_sided': p}
        print(f'{a} vs {b}, {k} base names: {x[0]}/{x[1]} vs {y[0]}/{y[1]}  p = {p:.2e}')
x = (2, 810)
y = (9, 1049)
print('finding comparison 2/810 vs 9/1049 p =', fisher_exact([[2, 808], [9, 1040]])[1])
# decomposition at W = 100: A454's own menu with A461's class rates
a454, a461 = res['A454 W=100 (s0,s1,s2)'], res['A461 W=100 (A s2,s6,s8)']
rate461 = {k: a461['credited'].get(k, 0) / a461['closes'][k] for k in a461['closes']}
expected = sum(a454['closes'][k] * rate461.get(k, 0) for k in a454['closes'])
print('W=100: A461 overall credited share', a461['total'][0] / a461['total'][1], '; A454 menu with A461 class rates',
      expected / a454['total'][1], '; A454 actual', a454['total'][0] / a454['total'][1])
(HERE / 'results/class_rates.json').write_text(json.dumps({'groups': res, 'tests': tests,
    'decomposition_W100': {'A461_share': a461['total'][0] / a461['total'][1], 'A454_menu_A461_rates': expected / a454['total'][1],
                           'A454_share': a454['total'][0] / a454['total'][1]}}, indent=1, default=list) + '\n')
