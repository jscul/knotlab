"""Referee R1: the 150-name known answer redone with own code: KIND-RATE's exact all-pin sets (rate_A_*.json) whose pin
is held at the stage, against this study's held-pin kinds at 150, on every law-A read present; also the share of
KIND-RATE's sets whose pin is NOT held (what the held-pin census leaves out at 150).
Usage (repo root): .venv/bin/python -B research/LATE-KINDS-20261209-001/referee-R1/ref_known150.py
"""
import glob, gzip, json, math, sys
from itertools import combinations
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_reader import stage_at
D = 'research/LATE-KINDS-20261209-001'
rate = {}
for f in glob.glob('research/KIND-RATE-20261209-001/out/rate_A_*.json'):
    for r in json.load(open(f))['rows']:
        rate[r['seed']] = r
tot = dict(histories=0, births_differ=0, rate_sets=0, rate_sets_held=0, found=0, missing=0, extra=0,
           rate_sets_late16=0, rate_sets_late16_held=0)
miss, extra = [], []
for p in sorted(glob.glob(f'{D}/out/read_*_A_*.json')):
    me = json.load(open(p)); sd = me['seed']
    rr = rate.get(sd)
    if rr is None or rr.get('stalled') or '150' not in me['reads'] or '150' not in rr['reads'] or 'sets' not in rr['reads']['150']:
        continue
    rd, ref = me['reads']['150'], rr['reads']['150']
    tot['histories'] += 1
    if rd['births'] != ref['births']:
        tot['births_differ'] += 1; continue
    h = json.loads(gzip.decompress(open(f'{D}/histories/A_{sd}.json.gz', 'rb').read()))
    kn = stage_at(h, 150)
    assert len(kn) == rd['knots']
    held = {p_ for k in kn for p_ in combinations(k, 2)}
    found = {(tuple(x['set']), x['class']) for x in rd['kinds'] if x['family'] == 'held'}
    listed = {(tuple(x['set']), x['class']) for x in ref['sets']}
    listed_held = {(tuple(x['set']), x['class']) for x in ref['sets'] if tuple(sorted(x['pair'])) in held}
    tot['rate_sets'] += len(listed); tot['rate_sets_held'] += len(listed_held)
    tot['rate_sets_late16'] += sum(1 for x in ref['sets'] if min(x['set']) >= 10)
    tot['rate_sets_late16_held'] += sum(1 for x in ref['sets'] if min(x['set']) >= 10 and tuple(sorted(x['pair'])) in held)
    tot['found'] += len(listed_held & found)
    miss += [(sd,) + t for t in sorted(listed_held - found)]
    extra += [(sd,) + t for t in sorted(found - listed)]
tot['missing'] = len(miss); tot['extra'] = len(extra)
print(json.dumps(tot), miss[:5], extra[:5])
json.dump({'totals': tot, 'missing': miss, 'extra': extra}, open(f'{D}/referee-R1/ref_known150.json', 'w'), indent=1)
