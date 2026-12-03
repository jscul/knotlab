"""subst.py: the written substitution beneath the grown height-2 layers.  PAIR-GROW-20261203-001.

P6's first cover laid beneath every knot (members by slot) of each height-2 layer that a height-3 layer was grown
beneath here, read at height 3 with the crossings of both layers above (strict, gate).  Where it is strict and passes
the gate, every part passes the gate, so it is a possible outcome of this study's law at height 3 (the advisor's check,
3 December 2026).
Usage: subst.py"""
import sys, json, glob
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import pairgrow as PG
import tied
sys.argv = _argv

if __name__ == '__main__':
    seen = {}; out = []
    for f in sorted(glob.glob(str(HERE / 'out' / 'h3_*.json'))):
        d = json.load(open(f)); K2 = tuple(sorted(tuple(k) for k in d['layers']['2']))
        if K2 in seen:
            continue
        seen[K2] = f
        P6 = [tuple(k) for k in d['layers']['1']]
        K3 = sorted({tuple(sorted((3 * t[0] + i, 3 * t[1] + j - 3, 3 * t[2] + k - 6))) for t in K2 for (i, j, k) in tied.P6})
        r = tied.Tower(K3, 3, {1: P6, 2: list(K2)}).read()
        row = {'layer above from': Path(f).name, 'its knots': len(K2), 'substitution knots': len(K3), 'strict': r['strict'],
               'needed at the top': r['knots needed at the top'], 'gate': PG.G.gate_fast(K3)}
        out.append(row); print(row, flush=True)
    (HERE / 'out' / 'subst.json').write_text(json.dumps(out, indent=1))
