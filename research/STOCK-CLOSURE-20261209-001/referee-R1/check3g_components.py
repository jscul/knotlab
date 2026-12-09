"""Check 3g: a certificate for check 3d. Join two knots of a stage when they share a pair of names. Under condition (iii)
every write after the first pays a pair held by an earlier write or the entrance pair, so it shares a pair with an earlier
write unless it holds the entrance pair; all knots holding the entrance pair share it. Hence a stage whose knots fall into
two or more such classes is attachable on no entrance pair. Counted here for the 219 least closed stages, for the patterns
of check 3c, and for the 12-name full-class stages (positive control: one class).
Run from the repository root:
  .venv/bin/python -B research/STOCK-CLOSURE-20261209-001/referee-R1/check3g_components.py
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def classes(knots):
    knots = [tuple(sorted(t)) for t in knots]
    parent = list(range(len(knots)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    first = {}
    for i, t in enumerate(knots):
        for p in combinations(t, 2):
            if p in first:
                parent[find(i)] = find(first[p])
            else:
                first[p] = i
    return len({find(i) for i in range(len(knots))})


cl = []
for i in range(219):
    th = json.loads((HERE.parent / f'out/{i}.json').read_text())
    cl.append(classes(th[th['least']]['closed']))
pat = [classes(r['pattern']) for r in json.loads((HERE / 'check3c_ancestral_all.json').read_text())]
pos = {s['name']: classes(s['knots']) for s in json.loads((ROOT / 'research/PARITY-ATTACH-20261209-001/out/stages.json').read_text())}
res = {'closed_stages_classes': dict(sorted(Counter(cl).items())), 'closed_stages_with_two_or_more': sum(c >= 2 for c in cl),
       'ancestral_patterns_classes': dict(sorted(Counter(pat).items())), 'full_class_stages_classes': pos}
(HERE / 'check3g_components.json').write_text(json.dumps(res, indent=1) + '\n')
print(json.dumps(res))
