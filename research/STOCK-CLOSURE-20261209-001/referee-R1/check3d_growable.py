"""Check 3d: on all 219 least closed stages and every held pair, can the closed stage be written at all by fresh births on
paid held pairs (condition (iii) alone, decided by greedy saturation since the writable set only grows)? Also counts the
'orphan' names: names every knot of which has its other two names held by no other knot of the closed stage. Such a name
can be born only as the fresh third of one of its own knots, which needs that knot's other pair to be the entrance pair
(or the name itself to be an entrance name).
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/STOCK-CLOSURE-20261209-001/referee-R1/check3d_growable.py OUT.json
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rlib as R   # noqa: E402
from check3_attach import Stage   # noqa: E402

pick = set(random.Random(1).sample(range(219), 30))
rows = []
for idx in range(219):
    th = json.loads((R.OUT / f'{idx}.json').read_text())
    CL = [tuple(t) for t in th[th['least']]['closed']]
    st = Stage(CL)
    pc = Counter(frozenset(p) for t in st.K for p in combinations(t, 2))
    orphans = [v for v in st.names if all(pc[frozenset(u for u in t if u != v)] == 1 for t in st.K if v in t)]
    held = sorted({tuple(sorted(p)) for t in st.K for p in combinations(t, 2)})
    g = [st.grows(y, z) for y, z in held]
    inc_ok = sum(not st.incidence(y, z) for y, z in held)
    rows.append({'index': idx, 'history': th['history'], 'closed_knots': len(CL), 'closed_names': len(st.names),
                 'held_pairs': len(held), 'incidence_ok_pairs': inc_ok, 'growable_pairs': sum(x[0] for x in g),
                 'most_knots_grown': max(x[1] for x in g), 'orphans': len(orphans), 'sampled': idx in pick})
    st.sel.close()
summ = {'sets': len(rows), 'sets_growable_on_some_pair': sum(r['growable_pairs'] > 0 for r in rows),
        'sampled_growable_on_some_pair': sum(r['growable_pairs'] > 0 for r in rows if r['sampled']),
        'orphans_min_median_max': [min(r['orphans'] for r in rows), sorted(r['orphans'] for r in rows)[109], max(r['orphans'] for r in rows)],
        'share_grown_best_pair_median': sorted(r['most_knots_grown'] / r['closed_knots'] for r in rows)[109],
        'share_grown_best_pair_max': max(r['most_knots_grown'] / r['closed_knots'] for r in rows),
        'incidence_ok_share_of_held_pairs': round(sum(r['incidence_ok_pairs'] for r in rows) / sum(r['held_pairs'] for r in rows), 3)}
print(json.dumps(summ))
Path(sys.argv[1]).write_text(json.dumps({'summary': summ, 'rows': rows}, indent=1) + '\n')
