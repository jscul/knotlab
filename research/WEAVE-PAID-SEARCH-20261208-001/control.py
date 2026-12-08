"""Positive control for the search's grader: the two planted A454 joins the reader credits at depth two.

The planting study found the reader crediting depth two at the last close of two planted continuations (sample 15 cut at
100 names, sample 10 at 200). `search.grade_candidate` must credit them at depth two and report the paid checks the
planting study found (panel, causes, sibling and part cuts pass; four-to-three fails).
Run from the repository root: .venv/bin/python -B research/WEAVE-PAID-SEARCH-20261208-001/control.py
"""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import search  # noqa: E402

out = []
for seed, names in ((15, 100), (10, 200)):
    d = json.loads((ROOT / f'research/PLANT-WEAVE-JOIN-20261208-001/plant_s{seed}_n{names}.json').read_text())
    base = search.prefix_at(search.sample(seed), names)
    for r in d['results']:
        c = r.get('credits') and r['credits'][7]
        if c and c['credited'] and c['depth'] == 2:
            seq = [tuple(t) for t in r['births']]
            rec = search.grade_candidate(base, names, seq[:7], seq[7])
            out.append({'seed': seed, 'names': names, 'stretch': r['stretch'], **{k: rec.get(k) for k in (
                'credited', 'depth', 'independent', 'sibling', 'four_to_three', 'part_cuts', 'paid')}})
            print(out[-1], flush=True)
ok = len(out) == 2 and all(x['depth'] == 2 and x['independent'] and x['sibling'] and not x['four_to_three']
                           and not x['paid'] for x in out)
(HERE / 'control.json').write_text(json.dumps({'passes': ok, 'cases': out}, indent=1, default=str) + '\n')
print('grader control', 'passed' if ok else 'FAILED')
