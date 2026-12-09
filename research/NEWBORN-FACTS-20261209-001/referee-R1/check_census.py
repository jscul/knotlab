"""Referee R1, check 2: my own census at the 150-name read and at 650 births against the study's lists.
Usage: check_census.py LAW SEED HISTFILE OUT.json [--skip150]"""
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflib as L  # noqa: E402

ROOT = HERE.parents[2]
STUDY = HERE.parent / 'out'
RATE = ROOT / 'research/KIND-RATE-20261209-001/out'

law, seed, hf, outp = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
skip150 = '--skip150' in sys.argv
start, acc, _ = L.load(hf)
H = L.Hist(start, acc)
row = None
for f in RATE.glob(f'rate_{law}_*.json'):
    for r in json.loads(f.read_text())['rows']:
        if r['seed'] == seed:
            row = r
b150 = row['reads']['150']['births']
st = json.loads((STUDY / f'nb_{law}_{seed}.json').read_text())[0]
res = {'law': law, 'seed': seed, 'b150_rate': b150, 'b150_mine': H.stage_for_names(150), 'b150_study': st['b150'],
       'names_at_b150': H.names_after[b150], 'knots_at_b150': len(H.knots(b150)),
       'rate_names': row['reads']['150']['names'], 'rate_knots': row['reads']['150']['knots']}
stored150 = {tuple(x['set']): x for x in row['reads']['150']['sets']}
t0 = time.time()
if not skip150:
    stats = {}
    k150 = L.census(H.knots(b150), random.Random(1000 + seed), stats=stats)
    mine150 = {tuple(sorted(key)): v for key, v in k150.items()}
    res['at150'] = {'mine': len(mine150), 'stored': len(stored150),
                    'only_mine': [list(k) for k in mine150 if k not in stored150],
                    'only_stored': [list(k) for k in stored150 if k not in mine150],
                    'class_mismatch': [list(k) for k in mine150 if k in stored150 and mine150[k][0] != stored150[k]['class']],
                    'stats': stats, 'seconds': round(time.time() - t0, 1)}
t1 = time.time()
stats = {}
kend = L.census(H.knots(len(acc)), random.Random(2000 + seed), stats=stats)
mine = {tuple(sorted(k)): v for k, v in kend.items()}
ended = {tuple(S) for S in st['kinds_150_not_at_end']}
study_end = {k: stored150[k]['class'] for k in stored150 if k not in ended}
for e in st['new_kinds']:
    study_end[tuple(e['set'])] = e['class']
res['at650'] = {'mine': len(mine), 'study': len(study_end), 'study_kinds_end_field': st['kinds_end'],
                'only_mine': [list(k) for k in mine if k not in study_end],
                'only_study': [list(k) for k in study_end if k not in mine],
                'class_mismatch': [list(k) for k in mine if k in study_end and mine[k][0] != study_end[k]],
                'ended_by_study': [list(k) for k in ended],
                'ended_confirmed_by_me': [k not in mine for k in ended],
                'new_by_study_that_were_kinds_at_150_by_me': ([list(k) for k in study_end if k not in stored150 and k in mine150]
                                                              if not skip150 else None),
                'stats': stats, 'seconds': round(time.time() - t1, 1)}
# pins: mine (names) against stored 150 pins
pins = []
for k, (cls, pp) in mine.items():
    if k in stored150 and pp is not None:
        pins.append(sorted([k[pp[0]], k[pp[1]]]) == sorted(stored150[k]['pair']))
res['pin_agree_150_kinds_at_650'] = [sum(pins), len(pins)]
Path(outp).write_text(json.dumps(res, indent=1) + '\n')
print(json.dumps({k: (v if k not in ('at150', 'at650') else {kk: vv for kk, vv in v.items() if kk not in ('ended_by_study',)})
                  for k, v in res.items()})[:3000])
