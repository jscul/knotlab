"""Referee R1: the advisor's 22-name stage (docs/ADVISOR_HIVEMIND.md, FOLLOW-FOUR close, item (c)), checked by brute force
and by growth.faithful. Run from the repository root."""
from itertools import combinations
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ref

K = [(0,1,4),(0,2,4),(0,3,4),(1,2,4),(1,3,4),(2,3,4),(0,5,6),(4,6,7),(1,7,8),(4,8,9),(2,9,10),(4,10,11),(3,11,12),
     (4,12,13),(0,5,13),(4,5,14),(0,14,15),(4,15,16),(1,16,17),(4,17,18),(2,18,19),(4,19,20),(3,20,21),(4,5,21)]
sol = ref.solutions(22, K)
projS = ref.projection(sol, (0, 1, 2, 3))
parts = {str(t): len(ref.projection(sol, t)) for t in combinations((0, 1, 2, 3), 3)}
ok, bad = ref.faithful_brute(K)
rec = {'knots': len(K), 'solutions': int(len(sol)), 'projection_S': projS, 'is_odd_class': projS == sorted(ref.CLASSES['odd']),
       'parts_of_S_words': parts, 'brute_faithful': ok, 'failures': [[list(a), b, c] for a, b, c in bad],
       'gate_faithful': ref.gate_faithful(K)}
print(json.dumps(rec))
(Path(__file__).resolve().parent / 'out' / 'stage22.json').write_text(json.dumps(rec, indent=1) + '\n')
