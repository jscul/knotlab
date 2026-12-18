"""Referee R1 (exploratory): seed readings of the L-only walk with drift a/L (per bin, a*ln2/2^k) and b = 0, floor 4,
c = 0.59, 16M names, 240 histories per a.  Tests the finding's statement that quadratic seed balls need a = 1."""
import json, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent.parent
BIN = str(HERE / 'outputs/rwalk')
WIN = [16 * 2 ** i for i in range(10)]
out = {}
for a in (0.0, 0.1, 0.25, 0.5, 1.0):
    tab = ','.join(f'{(a * np.log(2) / 2.0 ** k if k >= 2 else 0.0):.12g}' for k in range(33))
    jobs = [[BIN, tab, '4', '0.59', '16000000', str(777000 + int(a * 100) * 100 + j), '20'] for j in range(12)]
    with ThreadPoolExecutor(12) as ex:
        texts = list(ex.map(lambda q: subprocess.run(q, capture_output=True, text=True, check=True).stdout, jobs))
    rows = np.array([[float(z) for z in line.split()] for t in texts for line in t.splitlines()])
    cell = {'histories': len(rows), 'h_median': float(np.median(rows[:, 0])), 'L16_median': float(np.median(rows[:, 2]))}
    for j, r in enumerate(WIN):
        v = rows[:, 3 + j]; v = v[~np.isnan(v)]
        if len(v) >= 20:
            cell[r] = {'n': len(v), 'median': round(float(np.median(v)), 3), 'mean': round(float(np.mean(v)), 3)}
    out[a] = cell
    print(a, json.dumps(cell), flush=True)
(HERE / 'outputs/a_sweep.json').write_text(json.dumps(out, indent=1) + '\n')
