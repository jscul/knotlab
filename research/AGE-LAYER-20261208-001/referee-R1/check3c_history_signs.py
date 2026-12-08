"""Item 3, the history as the unit: per-history T on one law 9/10 under the frozen and the alternative matchings, the count
of negative histories and the two-sided sign-test p (robust to sets sharing names within a history).
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/AGE-LAYER-20261208-001/referee-R1/check3c_history_signs.py
"""
from pathlib import Path
import json
import sys

from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib as R  # noqa: E402
import rstat as S  # noqa: E402

B = S.band
M = {
    'frozen: band of mean': lambda r: (r['read'], r['size'], B(r['mean_kpn'])),
    'band of least': lambda r: (r['read'], r['size'], B(r['min_kpn'])),
    'band of greatest': lambda r: (r['read'], r['size'], B(r['max_kpn'])),
    'band of knots meeting 2+': lambda r: (r['read'], r['size'], 0 if r['knots_meeting_2plus'] < 4 else 1 if r['knots_meeting_2plus'] < 8 else 2),
    'mean x least x greatest bands': lambda r: (r['read'], r['size'], B(r['mean_kpn']), B(r['min_kpn']), B(r['max_kpn'])),
}
out = {}
for arm in ('one law 9/10', 'closed 94'):
    rows = [r for r in R.load_rows() if r['arm'] == arm]
    out[arm] = {}
    for name, f in M.items():
        per = {}
        for st in sorted({r['stage'] for r in rows}):
            t, w = S.T_of(S.build([r for r in rows if r['stage'] == st], f))
            per[st] = (round(t, 4) if t is not None else None, w)
        vals = [t for t, _ in per.values() if t is not None and t != 0]
        neg = sum(t < 0 for t in vals)
        out[arm][name] = {'per_history': per, 'negative': neg, 'nonzero': len(vals),
                          'sign_p_two_sided': round(stats.binomtest(neg, len(vals), 0.5).pvalue, 4) if vals else None}
        print(arm, '|', name, '| negative', neg, 'of', len(vals), 'sign p', out[arm][name]['sign_p_two_sided'], flush=True)
(HERE / 'check3c_history_signs.json').write_text(json.dumps(out, indent=1) + '\n')
