"""ctl_carriers.py: controls for carriers.py.
  (a) the family's constraints accept LAY-TWO's targets as carriers (top binding and covers), and with the growth
      conditions reject them, as LAY-TWO proved;
  (b) without the top binding, a single bound crossing triple (a first layer) is found under the growth conditions."""
import sys, json, itertools
from pathlib import Path
import z3
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'LAY-TWO-20261201-001'))
import carriers, stages
BMAP = {0: 0, 1: 1, 2: 3, 3: 4, 4: 6, 5: 7}          # L16's held blocks into this family's groups (0-2, 3-5, 6-8)
def l16_here(o):
    return [tuple(3 * BMAP[x // 3] + x % 3 for x in l) for l in stages.l16(o)]
out = []
for name, laws in [('L16-0000', l16_here((0, 0, 0, 0))), ('L16-1111', l16_here((1, 1, 1, 1))), ('L16-0101', l16_here((0, 1, 0, 1))), ('C24', stages.c24())]:
    for growth in (False, True):
        M = carriers.build('out', 'FLOOR0', fix_laws=laws)
        if not growth:      # the family alone: drop every growth condition by checking a copy built without roles
            s = z3.Solver()
            T = carriers.triples(); L = M['L']
            fl = {tuple(sorted(l)) for l in laws}
            ok_top = all(any(len({(b in {g * 3 + m[g] for g in range(3) if m[g] is not None}) for b in t}) == 1
                             for t in {T[ti] for ti, l in L if tuple(sorted(l)) in fl}) for m in itertools.product(*[[None, 0, 1, 2]] * 3))
            res = 'family accepts' if ok_top else 'family rejects'
        else:
            res = str(M['s'].check())
        out.append({'carrier': name, 'with growth conditions': growth, 'result': res}); print(out[-1], flush=True)
M = carriers.build('out', 'FLOOR0', top=False)
M['s'].add(z3.Or(*M['tri']))
res = M['s'].check(); m = M['s'].model() if res == z3.sat else None
laws = [M['L'][q][1] for q in range(len(M['L'])) if m is not None and z3.is_true(m.eval(M['pres'][q]))]
out.append({'carrier': 'one bound crossing triple, no top', 'with growth conditions': True, 'result': str(res), 'laws': laws}); print(out[-1])
json.dump(out, open('out/controls.json', 'w'), indent=1)
