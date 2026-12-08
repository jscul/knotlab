"""Item 5: the quantities behind the frozen predictions, recomputed with the referee's own code.
P5: cohort 0's knots per name (mean and median over its names on the stage) at read a against cohort 1's at read a + 100,
a = 200, 300, 400, on each of the eight 9/10 histories; the prediction needs ratio >= 1.6 in every cell.
P3: facts per probe, cohort 0 at reads 200-300 against later cohorts at reads 400-600 (from the job summaries).
P6: later (cohort 1) facts per matched-age cell at 1/2, per history.
Also: the finding's 'median of 10 to 20 knots per name against 5 to 9'.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/AGE-LAYER-20261208-001/referee-R1/check5_predictions.py
"""
from collections import defaultdict
from pathlib import Path
import json
import statistics
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib as R  # noqa: E402

out = {'P5_cells': {}, 'P5_min_ratio_mean': None, 'P5_min_ratio_median': None}
ratios_mean, ratios_med = [], []
med0, med1 = [], []
for s in (0, 2, 6, 8, 9, 10, 15, 16):
    p = f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz'
    ks = R.history_knots(p)
    for a in (200, 300, 400):
        d0 = R.degrees(R.history_stage(ks, a))
        d1 = R.degrees(R.history_stage(ks, a + 100))
        c0 = [d0[v] for v in range(0, 100) if v in d0]
        c1 = [d1[v] for v in range(100, 200) if v in d1]
        m0, m1 = sum(c0) / len(c0), sum(c1) / len(c1)
        q0, q1 = statistics.median(c0), statistics.median(c1)
        out['P5_cells'][f's{s} age {a}'] = {'cohort0_mean': round(m0, 2), 'cohort1_mean': round(m1, 2), 'ratio_mean': round(m0 / m1, 3),
                                            'cohort0_median': q0, 'cohort1_median': q1, 'ratio_median': round(q0 / q1, 3)}
        ratios_mean.append(m0 / m1); ratios_med.append(q0 / q1); med0.append(q0); med1.append(q1)
out['P5_min_ratio_mean'] = round(min(ratios_mean), 3)
out['P5_min_ratio_median'] = round(min(ratios_med), 3)
out['P5_holds_by_mean'] = min(ratios_mean) >= 1.6
out['P5_holds_by_median'] = min(ratios_med) >= 1.6
out['median_ranges'] = {'cohort0': [min(med0), max(med0)], 'cohort1': [min(med1), max(med1)]}

# P3 and P6 from the job summaries and rows
fpp = defaultdict(lambda: [0, 0])
later_cells = {}
for f in sorted(R.OUT.glob('*.json')):
    j = json.loads(f.read_text())
    if j['arm'] == 'one law 9/10':
        for sm in j['summary']:
            if sm['class'] == 0 and sm['read'] <= 300:
                fpp['cohort0 reads 200-300'][0] += sm['implied_knots']; fpp['cohort0 reads 200-300'][1] += sm['probes']
            if sm['class'] != 0 and sm['read'] >= 400:
                fpp['later reads 400-600'][0] += sm['implied_knots']; fpp['later reads 400-600'][1] += sm['probes']
    if j['arm'] == 'one law 1/2':
        for a in (200, 300, 400):
            later_cells[f"{j['path'].split('/')[-1]} age {a}"] = sum(1 for r in j['rows'] if r['class'] == 1 and r['read'] == a + 100)
out['P3_facts_per_1000_probes'] = {k: round(1000 * v[0] / v[1], 2) for k, v in fpp.items()}
out['P3_ratio'] = round((fpp['cohort0 reads 200-300'][0] / fpp['cohort0 reads 200-300'][1]) / (fpp['later reads 400-600'][0] / fpp['later reads 400-600'][1]), 1)
out['P6_later_facts_per_cell'] = later_cells
out['P6_cells_under_10'] = sum(v < 10 for v in later_cells.values())
out['P6_cells'] = len(later_cells)
(HERE / 'check5_predictions.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps({k: v for k, v in out.items() if k not in ('P5_cells', 'P6_later_facts_per_cell')}, indent=1))
for k, v in out['P5_cells'].items():
    print(k, v)
print(out['P6_later_facts_per_cell'])
