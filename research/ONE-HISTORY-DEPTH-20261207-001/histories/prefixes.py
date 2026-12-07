"""Tabulate every prefix reading: lower size, the cap log2 of it, late writes, and the census window.

Run from the repository root: .venv/bin/python -B research/ONE-HISTORY-DEPTH-20261207-001/histories/prefixes.py
"""
from math import floor, log2
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from prefix import STORED, reading, tape  # noqa: E402

WS = (47, 100, 200, 400)
WINDOW = 1500


def tapes():
    survivors = json.loads((HERE / 'survivors.json').read_text())['first_eight']
    return [('A', s) for s in survivors] + sorted(STORED)


def main():
    rows = []
    for law, seed in tapes():
        start, births = tape(law, seed)
        for W in WS:
            r = reading(start, births, W)
            if r is None:
                continue
            window = r['upper'][:WINDOW]
            late_in_window = [i for i in r['late'] if i < window[-1][0] + 1]
            rows.append({'law': law, 'seed': seed, 'W': W, 'lower_knots': len(r['lower']),
                         'cap': floor(log2(len(r['lower']))), 'window_births': len(window),
                         'late_writes_in_window': len(late_in_window), 'late_writes_on_tape': len(r['late']),
                         'last_late_after_prefix': (r['late'][-1] - r['first']) if r['late'] else None,
                         'names_at_window_end': max(max(k) for _, k in window) + 1})
    (HERE / 'prefixes.json').write_text(json.dumps(rows, indent=1) + '\n')
    for row in rows:
        print(row)


if __name__ == '__main__':
    main()
