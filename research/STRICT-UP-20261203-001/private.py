"""private.py: a property of the layer above set beside whether growth beneath it ends strict.  STRICT-UP-20261203-001.

For a layer above U (knots on 27 distinctions, one in each group) and its units (crossings sharing two distinctions):
a unit is **private** when every group-0 and group-1 distinction its knots hold is held by no knot outside the unit.
(The advisor's argument for P6²: a witness on a unit's blocks extends when no knot outside the unit holds those
distinctions.)  Read for every layer above used here and in PAIR-GROW, with the share of units private and the
knots of U lying in private units.
Usage: private.py"""
import sys, json, glob
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import strictup as SU
sys.argv = _argv


def privacy(U):
    units = SU.PG.components(U); out = []
    for u in units:
        ab = {x for k in u for x in k[:2]}
        rest = [k for k in U if k not in set(u)]
        out.append(not any(x in ab for k in rest for x in k[:2]))
    return units, out


if __name__ == '__main__':
    rows = []
    srcs = ['plain:P6', 'plain:S6', 'plain:F5', 'plain:C7', 'least27', 'held48']
    for s in srcs:
        U = SU.layers_for(s)[2]; units, pr = privacy(U)
        rows.append({'layer above': s, 'units': len(units), 'private units': sum(pr),
                     'knots in private units': sum(len(u) for u, p in zip(units, pr) if p), 'knots': len(U)})
    seen = set()
    for f in sorted(glob.glob(str(ROOT / 'research/PAIR-GROW-20261203-001/out/h3_*.json'))):
        d = json.load(open(f)); U = [tuple(k) for k in d['layers']['2']]
        key = tuple(sorted(U))
        if key in seen:
            continue
        seen.add(key); units, pr = privacy(U)
        rows.append({'layer above': 'grown (PAIR-GROW) ' + Path(f).name[:45], 'units': len(units), 'private units': sum(pr),
                     'knots in private units': sum(len(u) for u, p in zip(units, pr) if p), 'knots': len(U)})
    for r in rows:
        print(r)
    (HERE / 'out' / 'private.json').write_text(json.dumps(rows, indent=1))
