"""Referee R1: tally ref_runs_all.json. Run from the repository root:
  .venv/bin/python -B research/LIFT-KNOT-20261209-001/referee-R1/tally.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
d = json.loads((HERE / 'ref_runs_all.json').read_text())
T = defaultdict(Counter)
wk = defaultdict(set)
fails = Counter()
for r in d['runs']:
    key = r['mode'] + (' control' if r['base'].startswith('control') else '')
    t = T[key]
    t['runs'] += 1
    t['agrees_with_study'] += bool(r.get('agrees_with_study'))
    if r['agrees_with_study'] is False:
        print('DISAGREE', r['base'], r['stage'], r['entrance'], r['mode'], r.get('compare'))
    inc_pass = all(not x for x in r['incidence_fail_pairs'])
    t['incidence passes on all three pairs'] += inc_pass
    t['grown'] += r['grown']
    t['grown == incidence passes'] += (r['grown'] == inc_pass)
    if not r['grown']:
        fails[(r['base'], r['mode'], tuple(r['failed_on']), r['failed_write'], r['reason'],
               bool(r['incidence_fail_pairs'][r['failed_copy']]))] += 1
        t['refused at write 0 by the gate on an incidence-failing pair'] += (
            r['failed_write'] == 0 and r['reason'] == 'gate' and bool(r['incidence_fail_pairs'][r['failed_copy']]))
        t['refused on the first incidence-failing pair in laying order'] += (
            r['failed_copy'] == next(i for i, x in enumerate(r['incidence_fail_pairs']) if x))
        t['derivation: every failing (i, j) leaves (i, j, w) missing i = j != w'] += all(
            x['misses_a_eq_c_ne_w'] for x in r.get('derivation', []))
        continue
    t['faithful'] += r['faithful']
    t['dictionary holds'] += r['dictionary_holds']
    t['forced dim 3'] += r['forced_dim'] == 3
    t['forced = span of the three copy parities'] += r['forced_is_copy_parities']
    if r['mode'] == 'seen':
        t['16 missing, all-equal distinctions'] += bool(r.get('exact_all_equal_missing')) and r['missing'] == 16
        t['five-name parts free'] += all(x == 0 for x in r['five_name_parts_missing'])
    else:
        t['24 allowed, weight two'] += bool(r.get('exact_weight_two')) and r['missing'] == 40
        t['five-name parts each miss 8'] += all(x == 8 for x in r['five_name_parts_missing'])
    if r.get('without_K_missing') is not None:
        wk[(key, r['base'])].add((r['without_K_missing'], r.get('without_K_stage_faithful'), r.get('without_K_base_faithful'),
                                  tuple(r.get('without_K_base_K_r_missing') or ()), r.get('without_K_dictionary_holds')))
for k, t in T.items():
    print(k, dict(t))
print('refusals:')
for k, v in sorted(fails.items()):
    print(' ', k, v)
print('K deleted (missing, stage faithful, base faithful, K+r missing without K, dictionary):')
for k, v in sorted(wk.items()):
    print(' ', k, sorted(v))
