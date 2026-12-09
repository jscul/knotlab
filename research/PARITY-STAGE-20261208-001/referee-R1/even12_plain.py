"""Referee R1: the even 12-name stage re-read in plain Python (no numpy, no SAT), and by growth.faithful under ten
seeded relabelings of its names. Run from the repository root."""
from itertools import combinations, product
from pathlib import Path
import json
import random
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ref

ST = json.loads((Path(__file__).resolve().parent / 'out' / 'even12.json').read_text())['grown_order']
ST = [tuple(t) for t in ST]
n = 12
sols = [x for x in product((0, 1), repeat=n) if not any(x[a] == x[b] == x[c] for a, b, c in ST)]
proj = sorted({''.join(map(str, (x[0], x[1], x[2], x[3]))) for x in sols})
held = set(tuple(sorted(t)) for t in ST)
fails = []
for t in combinations(range(n), 3):
    words = {(x[t[0]], x[t[1]], x[t[2]]) for x in sols}
    need = set(product((0, 1), repeat=3)) - ({(0, 0, 0), (1, 1, 1)} if t in held else set())
    if words != need:
        fails.append(t)
rng = random.Random(12)
relabeled = []
for _ in range(10):
    p = list(range(n)); rng.shuffle(p)
    relabeled.append(ref.gate_faithful([tuple(sorted(p[v] for v in t)) for t in ST]))
rec = {'solutions': len(sols), 'projection_S': proj, 'even': proj == sorted(ref.CLASSES['even']),
       'triples_failing': fails, 'gate_under_relabelings': relabeled}
print(json.dumps(rec))
(Path(__file__).resolve().parent / 'out' / 'even12_plain.json').write_text(json.dumps(rec, indent=1) + '\n')
