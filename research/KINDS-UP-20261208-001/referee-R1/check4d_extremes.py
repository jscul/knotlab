"""Item 4: the facts with the most pairs found by the class-restricted probes (check4), reread directly: allowed words,
every proper projection, kind. Also the two four-name three-pair facts of the frozen sample.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/KINDS-UP-20261208-001/referee-R1/check4d_extremes.py
"""
from pathlib import Path
import json, sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflib as R
specs = {name: spec for arm, name, spec in R.stage_specs()}
recs = []
for p in sorted(HERE.glob('check4_restricted_*.jsonl')):
    recs += [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
cands = []
for r in recs:
    for tag in ('orig', 'up'):
        for x in r[tag]:
            if x['pairs'] >= 6:
                cands.append((r['stage'], tag, x['set']))
rows = json.loads((HERE.parent / 'implied_knots.json').read_text())
for r in rows:
    if r['size'] == 4 and r['pairs'] == 3:
        cands.append((r['stage'], 'frozen sample ' + r['d1'] + '/' + r['d2'], r['set']))
out = []
for st, tag, S in cands:
    V, base, stage, _ = R.load_spec(specs[st])
    B = R.Board(stage)
    k = R.read_set(B, S)
    full = all(len(B.allowed([v for v in S if v != y])) == 2 ** (len(S) - 1) for y in S)
    B.close()
    L = R.Board(base)
    lm = L.missing(S) if max(S) < V else None
    L.close()
    o = {'stage': st, 'class': tag, 'set': S, 'upper_born': sum(v >= V for v in S), 'size': k['size'], 'pairs': k['pairs'],
         'kind': k['kind'], 'groups': k['groups'], 'proper_projections_full': full, 'bare_lower_missing': lm, 'missing': k['missing']}
    out.append(o)
    print({kk: o[kk] for kk in ('stage', 'class', 'set', 'upper_born', 'size', 'pairs', 'kind', 'groups', 'proper_projections_full')},
          'bare lower misses', None if lm is None else len(lm) // 2, 'pairs', flush=True)
(HERE / 'check4d_extremes.json').write_text(json.dumps(out, indent=1) + '\n')
