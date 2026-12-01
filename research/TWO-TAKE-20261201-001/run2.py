"""run2.py: every target under SHORT-TAKES with the meeting rule's take (law 'short'), and law 'one' as a check against
LAY-TWO; both modes, both fresh counts, census and any start."""
import sys, json, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / 'LAY-TWO-20261201-001'))
import stages, roles2
targets = ['L16-' + ''.join(map(str, o)) for o in itertools.product((0, 1), repeat=4)] + ['C24', 'C27', 'C36']
out = []
for name in targets:
    L = stages.get(name)
    for law, mode, floor, census in itertools.product(('short', 'one'), ('out', 'whole'), ('FLOOR0', 'FLOOR1'), (True, False)):
        res, _ = roles2.solve(L, mode, floor, law, census)
        res['stage'] = name
        print(json.dumps({k: v for k, v in res.items() if k not in ('roles', 'outside', 'rounds_of', 'given', 'given_outside')}), flush=True)
        out.append(res)
        json.dump(out, open('out/targets2.json', 'w'))
