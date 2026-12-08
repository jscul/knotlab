"""Referee: credited closings per 250-birth window, pooled over the twelve 47-original census files, with
names per original (n/V), to compare with the 139-original log at equal n/V. Own code."""
import json
from collections import defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
rows = defaultdict(lambda: [0, 0, 0])
for f in sorted((HERE.parent / 'census').glob('*.json')):
    if f.name == 'summary.json':
        continue
    d = json.loads(f.read_text())
    for i, w in enumerate(d['windows']):
        c = sum(w['credited'].values())
        rows[i][0] += c; rows[i][1] += w['names']; rows[i][2] += 1
out = []
for i in sorted(rows):
    c, nsum, k = rows[i]
    n = nsum / k
    out.append({'window': i + 1, 'mean_names': round(n), 'n_over_V': round(n / 47, 2), 'credits_per_tape': round(c / k, 2),
                'credits_x_names': round(c / k * n)})
log139 = [(173, 30), (268, 71), (368, 64), (466, 57), (562, 44), (658, 39), (750, 26)]
out139 = [{'names': n, 'n_over_V': round(n / 139, 2), 'credits': c, 'credits_x_names': n * c} for n, c in log139]
(HERE / 'windows.json').write_text(json.dumps({'pooled_47_per_tape': out, 'log_139': out139}, indent=1) + '\n')
for r in out: print(r)
for r in out139: print(r)
