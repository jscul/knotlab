"""Referee R1: the explicit-pin control (law-A seed 9 at read 300, pins (21, 51, =) and (23, 44, =)) and the known
answers (law-A seeds 0 and 2 at read 200, pins from FIVE-LEAST's native kinds, read as data) with rcensus's census.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/LAYER-SCALE-20261209-001/referee-R1/rexplicit.py OUT.json
"""
from pathlib import Path
import json
import random
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib as L   # noqa: E402
import rcensus as C   # noqa: E402

res = {}
kn = L.stored_stage('A_s9', 300)
rd = L.Reader(kn)
hits, sets, events, tally, brute = C.census(kn, [], [((21, 51, 0), (23, 44, 0))], random.Random(3), rd)
res['explicit A_s9 300'] = {'sets': [list(S) for S in sets], 'events': len(events), 'tally': dict(tally),
                            'T': [h['T'] for h in hits]}
print('explicit', res['explicit A_s9 300'])
nat = json.loads((L.ROOT / 'research/FIVE-LEAST-20261209-001/out/native.json').read_text())
for h in ('A_s0', 'A_s2'):
    kn = L.stored_stage(h, 200)
    kinds = [{'set': r['set'], 'class': r['classes'][0][0], 'pair': r['classes'][0][1:]} for r in nat if r['history'] == h]
    rd = L.Reader(kn)
    hits, sets, events, tally, brute = C.census(kn, kinds, C.frozen_pins(kinds), random.Random(3), rd)
    res[f'known {h} 200'] = {'kinds': len(kinds), 'pin pairs': tally['pin pairs'], 'sets': [list(S) for S in sets],
                             'families': sorted({v['family'] for v in hits}), 'events': len(events)}
    print(h, res[f'known {h} 200'])
Path(sys.argv[1]).write_text(json.dumps(res) + '\n')
