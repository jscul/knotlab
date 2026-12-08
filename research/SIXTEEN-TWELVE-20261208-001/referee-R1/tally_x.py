"""Per-arm tallies of Part 2's form from the referee's exact census (census_X/), in the finding's table's columns.
Run from the repository root after run_all.py X:
  .venv/bin/python -B research/SIXTEEN-TWELVE-20261208-001/referee-R1/tally_x.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_common import ROOT, load_tape, load_history   # noqa: E402

HERE = Path(__file__).resolve().parent
STUDY = ROOT / 'research/SIXTEEN-TWELVE-20261208-001'
jobs = [l.split() for l in (STUDY / 'jobs.txt').read_text().splitlines() if l.strip()]
arms = defaultdict(lambda: {'old_writes': 0, 'sets': 0, 'by_class': Counter(), 'stages_with_one': 0, 'first': [], 'later_born': 0})
for tape, births, out in jobs:
    name = Path(out).name
    arm = 'closed 94' if 'closed' in name else 'open 94' if 'open' in name else 'one law 9/10' if 'c0.9' in name else 'one law 1/2'
    r = json.loads((HERE / 'census_X' / name).read_text())
    if tape.endswith('.json.gz'):
        base, upper = load_history(tape); originals = set(range(100))
    else:
        V, base, upper = load_tape(tape); originals = {v for k in base for v in k}
    a = arms[arm]
    a['old_writes'] += r['stats']['old_writes']
    kept = r['kept']
    a['sets'] += len(kept)
    a['by_class'].update(str(tuple(x['class'])) for x in kept)
    a['later_born'] += sum(bool(set(x['set']) - originals) for x in kept)
    if kept:
        a['stages_with_one'] += 1
        first = min(x['birth'] for x in kept)
        names, idx = {v for k in base for v in k}, 0
        for i, K in enumerate(upper[:first + 1]):
            idx += set(K) <= names
            names |= set(K)
        a['first'].append(idx)
out = {k: {**v, 'by_class': dict(v['by_class']), 'first_range': [min(v['first']), max(v['first'])] if v['first'] else None} for k, v in arms.items()}
out['total'] = {'sets': sum(v['sets'] for v in arms.values()), 'class (0, 2)': sum(v['by_class'].get('(0, 2)', 0) for v in arms.values())}
(HERE / 'tally_x.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps(out, indent=1))
