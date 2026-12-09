"""Referee R1: does my brute-force reader agree with the archived gate growth.faithful?
Stages: every three-matchings stage at 7 names, a seeded sample of the B394 stages at 8 names, every one of them
with one knot toggled (seeded sample), and seeded random stages. Run from the repository root."""
from pathlib import Path
import json
import random
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ref

rng = random.Random(20261208)
tm7, _, _, _ = ref.solve(7, 'threematch', solver='cadical153', enumerate_all=True)
b8, _, _, _ = ref.solve(8, 'b394', solver='cadical153', enumerate_all=True)
pool = [('tm7', st) for st in tm7] + [('b394_8', st) for st in rng.sample(b8, 400)]
from itertools import combinations
toggled = []
for tag, st in rng.sample(pool, 800):
    n = 1 + max(v for t in st for v in t)
    allT = list(combinations(range(n), 3))
    t = rng.choice(allT)
    new = sorted(set(st) ^ {t})
    if new:
        toggled.append((tag + '_toggled', new))
rand = []
for _ in range(600):
    n = rng.randint(5, 9)
    allT = list(combinations(range(n), 3))
    st = sorted(rng.sample(allT, rng.randint(1, min(len(allT), 3 * n))))
    rand.append(('random', st))
agree = disagree = 0
counts = {}
dis = []
for tag, st in pool + toggled + rand:
    b, _ = ref.faithful_brute(st)
    g = ref.gate_faithful(st)
    key = (tag.split('_toggled')[0] + ('_toggled' if 'toggled' in tag else ''), b)
    counts[str(key)] = counts.get(str(key), 0) + 1
    if b == g:
        agree += 1
    else:
        disagree += 1; dis.append([tag, st, b, g])
rec = {'stages': agree + disagree, 'agree': agree, 'disagree': disagree, 'by_source_and_verdict': counts, 'disagreements': dis[:20]}
print(json.dumps(rec))
(Path(__file__).resolve().parent / 'out' / 'gatecheck.json').write_text(json.dumps(rec, indent=1) + '\n')
