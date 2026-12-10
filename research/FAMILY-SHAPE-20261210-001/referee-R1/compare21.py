"""Referee R1: compare the referee's 21-name confined ladders (cladder.c) with the records (runs/files/tri_21_*.json),
level by level and in total, and add the log2 number of splits of each type. Also sums the partial JSON if a run was
cut by its time limit (levels written so far). Usage: python compare21.py"""
from math import lgamma, log, log2
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
REC = HERE.parent / 'runs' / 'files'


def splits(a, b, c):
    sym = 6 if a == b == c else (2 if a == b or b == c else 1)
    return (lgamma(a + b + c + 1) - lgamma(a + 1) - lgamma(b + 1) - lgamma(c + 1)) / log(2) - log2(sym)


def load_mine(p):
    txt = p.read_text()
    if 'log2_one_split' not in txt:
        txt = txt.rstrip().rstrip(',') + '\n]}'
    d = json.loads(txt)
    return d


out = {}
for tag, (a, b, c) in {'777': (7, 7, 7), '678': (6, 7, 8)}.items():
    d = load_mine(HERE / 'ladder21' / f'c{tag}_s21.json')
    L = {lv['m']: lv['logN'] for lv in d['levels']}
    peak = max(L.values())
    one = peak + log2(sum(2 ** (v - peak) for v in L.values()))
    rec = json.loads((REC / f'tri_21_{a}-{b}-{c}.json').read_text())
    RL = {int(k): v for k, v in rec['logN_one_split'].items()}
    diffs = {m: round(L[m] - RL[m], 2) for m in sorted(L) if m in RL}
    out[f'{a}-{b}-{c}'] = {
        'referee_levels': [min(L), max(L)], 'referee_peak_m': max(L, key=L.get), 'referee_one_split': round(one, 2),
        'referee_summed_over_splits': round(one + splits(a, b, c), 2), 'log2_splits': round(splits(a, b, c), 3),
        'records_one_split': round(rec['log2_one_split'], 2), 'records_summed': round(rec['log2_three_part_upper'], 2),
        'records_peak_m': rec['peak_m'], 'difference_referee_minus_records': round(one - rec['log2_one_split'], 2),
        'level_differences_every_5': {m: diffs[m] for m in list(diffs)[::5]},
        'max_abs_level_difference': max(abs(x) for x in diffs.values()),
        'full_rechecks_failed': d['levels'][-1]['full_fail'],
        'min_swap_accept': round(min(lv['swap_accept'] for lv in d['levels'] if lv['m'] > min(L)), 4)}
(HERE / 'compare21.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps(out, indent=1))
