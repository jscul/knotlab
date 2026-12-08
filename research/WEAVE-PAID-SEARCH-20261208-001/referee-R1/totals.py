"""Referee R1, claim 4: recount the totals of analysis.json (exact2 part) from the stored exact2/*.json files, and the
count of survivors meeting A, B, C' and E' with one free name (the table's 'and E'' column counts A, B and E' only).
Run from the repository root: python3 research/WEAVE-PAID-SEARCH-20261208-001/referee-R1/totals.py"""
import json, glob, re
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
t = defaultdict(Counter); stages = defaultdict(Counter); stretches = Counter()
for f in glob.glob(str(HERE.parent / 'exact2' / 's*_n60_k6_b*_w*.json')):
    s = int(re.search(r'/s(\d+)_', f).group(1)); stretches[s] += 1
    r = json.loads(Path(f).read_text())['windows'][0]
    for sv in r['survivors']:
        t[(s, len(sv['continuation']) + 1)]['ABC_and_E'] += any(sv['e'].values())
    for k, v in r['tally'].items():
        m = re.match(r'(candidates|A|B|AB|ABC|ABE)_d(\d+)$', k)
        if m:
            t[(s, int(m.group(2)))][m.group(1)] += v
    for d, n in enumerate(r['states_at_depth']):
        stages[s][d] += n
mine = {f'sample {s}, {d} births': dict(c) for (s, d), c in sorted(t.items())}
an = json.loads((HERE.parent / 'analysis.json').read_text())['exact2']
agree = True
for key, o in an.items():
    s = int(re.match(r'sample (\d+)', key).group(1))
    if o['stretches'] != stretches[s] or {int(k): v for k, v in o['stages'].items()} != dict(stages[s]):
        agree = False
    for d, c in o['by_births'].items():
        for k, v in c.items():
            if k != 'survivors' and t[(s, int(d))][k] != v:
                agree = False
            if k == 'survivors' and t[(s, int(d))]['ABC'] != v:
                agree = False
out = {'agrees_with_analysis_json': agree, 'stretches': dict(stretches), 'stages': {s: dict(c) for s, c in stages.items()},
       'by_sample_and_births': mine}
print(json.dumps(out, indent=1))
(HERE / 'totals.json').write_text(json.dumps(out, indent=1) + '\n')
