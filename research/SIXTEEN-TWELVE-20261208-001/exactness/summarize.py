"""After the referee: the 0-to-2 rows of an exact rerun (atwrite.py, every constant name checked by SAT) on Part 2's 32
stages, tallied by arm and class and compared with Part 2's lists. Run from the repository root:
  .venv/bin/python -B research/SIXTEEN-TWELVE-20261208-001/exactness/summarize.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
FLIP = str.maketrans('01', '10')


def cls(miss):
    reps = sorted({min(w, w.translate(FLIP)) for w in miss})
    return str(tuple(sorted(min(w.count('1'), 4 - w.count('1')) for w in reps)))


def arm(n):
    return 'closed 94' if 'closed' in n else 'open 94' if 'open' in n else 'one law 9/10' if 'c0.9' in n else 'one law 1/2'


out = defaultdict(lambda: {'sets': 0, 'by_class': Counter(), 'old_writes': 0})
extra, missing = [], []
for line in (HERE / 'jobs.txt').read_text().split('\n'):
    if not line.strip():
        continue
    name = Path(line.split()[2]).name
    e = json.loads((HERE / name).read_text()); p = json.loads((HERE.parent / 'out' / name).read_text())
    E = {(r['birth'], tuple(r['set'])): r for r in e['rows'] if r['pairs_before'] == 0 and r['pairs_after'] == 2}
    P = {(r['birth'], tuple(r['set'])) for r in p['falls'] if r['kept']}
    a = out[arm(name)]
    a['sets'] += len(E); a['old_writes'] += e['stats']['old_writes']
    a['by_class'].update(cls(r['missing_after']) for r in E.values())
    extra += [dict(stage=name, birth_index=k[0], set=list(k[1]), missing=E[k]['missing_after']) for k in sorted(set(E) - P)]
    missing += [dict(stage=name, birth_index=k[0], set=list(k[1])) for k in sorted(P - set(E))]
res = {'arms': {k: {**v, 'by_class': dict(v['by_class'])} for k, v in out.items()}, 'in_rerun_not_in_part2': extra, 'in_part2_not_in_rerun': missing}
(HERE / 'summary.json').write_text(json.dumps(res, indent=1) + '\n')
print(json.dumps(res, indent=1))
