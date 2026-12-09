"""Tally of check 3c (closed stage plus its ancestry as an attachable pattern), with the archived reader cross-reading every
prefix of the patterns of five sets. Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/STOCK-CLOSURE-20261209-001/referee-R1/check3c_tally.py
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib as R   # noqa: E402
sys.path.insert(0, str(R.ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth   # noqa: E402

rows = json.loads((HERE / 'check3c_ancestral_all.json').read_text())
assert [r['index'] for r in rows] == list(range(219))


def med(xs):
    xs = sorted(xs); return xs[len(xs) // 2]


w = [r['pattern_writes'] for r in rows]; n = [r['pattern_names'] for r in rows]
res = {'sets': len(rows), 'attachable_on_some_start_pair': sum(r['attachable_on_some_start_pair'] for r in rows),
       'all_keep_eight_and_parts_free': all(r['keeps_eight'] and r['parts_free'] for r in rows),
       'all_prefixes_faithful_own_reader': all(r['every_prefix_faithful_own_reader'] for r in rows),
       'pattern_writes': {'min': min(w), 'median': med(w), 'max': max(w)},
       'pattern_names': {'min': min(n), 'median': med(n), 'max': max(n)},
       'by_law_median_names': {L: med([r['pattern_names'] for r in rows if r['history'].startswith(L)]) for L in ('A_', 'W_')},
       'smallest': [{'index': r['index'], 'history': r['history'], 'set': r['set'], 'writes': r['pattern_writes'], 'names': r['pattern_names'],
                     'closed_knots': r['closed_knots']} for r in sorted(rows, key=lambda r: (r['pattern_names'], r['index']))[:6]],
       'archived_reader_cross_read': {}}
for idx in (7, 29, 24, 30, 216):
    H = [tuple(t) for t in rows[idx]['pattern']]
    res['archived_reader_cross_read'][idx] = all(growth.faithful(H[:k]) for k in range(1, len(H) + 1))
(HERE / 'check3c_tally.json').write_text(json.dumps(res, indent=1) + '\n')
print(json.dumps(res, indent=1))
