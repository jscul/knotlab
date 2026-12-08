"""Referee R1: distinct (stage, close) pairs up to renaming new names among the stored survivor rows (separate2.json):
all 7,275 rows meeting A, B, C'; the 112 meeting D; the 32 meeting D and E'. Same names on two stretches count once.
Run from the repository root: .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/referee-R1/distinct_rows.py"""
import json, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ref_lib import true_key
rows = json.loads((HERE.parent / 'separate2.json').read_text())['rows']
out = {}
for label, sel in (('A,B,C\'', lambda r: True), ('and D', lambda r: r['passes_d']), ('and D and E\'', lambda r: r.get('passes_de'))):
    by = Counter()
    for r in rows:
        if sel(r):
            seq = [tuple(k) for k in r['continuation']]; t = tuple(r['close'])
            by[(r['seed'], len(seq) + 1, true_key(seq + [(-1,) + t], 60))] += 1
    rows_n = Counter(); dist = Counter()
    for (s, d, _), n in by.items():
        rows_n[f'sample {s}, {d} births'] += n; dist[f'sample {s}, {d} births'] += 1
    out[label] = {k: {'rows': rows_n[k], 'distinct': dist[k]} for k in sorted(rows_n)}
print(json.dumps(out, indent=1))
(HERE / 'distinct_rows.json').write_text(json.dumps(out, indent=1) + '\n')
