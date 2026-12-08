"""Referee R1, side check of the advisor's lead in finding.md: is the close at x1 (x4) ever credited where x0 (x5) has
count one in the base? Reads the author's records as data; counts from the referee's own replay."""
from collections import Counter
from pathlib import Path
import json, sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rule import Stage, key
from legality import load, cut
STUDY = HERE.parent
tab = Counter()
for f in sorted(STUDY.glob('plant_s*_n*.json')):
    d = json.loads(f.read_text())
    if not any(r['illegal_birth'] is None for r in d['results']):
        continue
    st = Stage(cut(load(d['seed']), d['names']))
    for r in d['results']:
        if r['illegal_birth'] is not None:
            continue
        x0, x1, x2, x3, x4, x5 = r['stretch']
        cr = r['credits']
        for end, i in ((x0, 6), (x5, 7)):
            c = cr[i - 1]
            tab[(f'outer count {"1" if st.count[end] == 1 else ">1"}', 'credited' if (c and c['credited']) else 'not')] += 1
print(dict(tab))
(HERE / 'results/lead_x0.json').write_text(json.dumps({str(k): v for k, v in tab.items()}, indent=1) + '\n')
