"""subst.py: the written substitution (T's cover beneath every knot) beneath each layer above of this study, read at
height 3 (strict, knots needed at the top, gate).  STRICT-UP-20261203-001.
Usage: subst.py"""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import strictup as SU
import tied
sys.argv = _argv

if __name__ == '__main__':
    out = []
    for s in ['plain:P6', 'plain:S6', 'plain:F5', 'plain:C7', 'least27', 'held48']:
        L = SU.layers_for(s); T, U = L[1], L[2]
        K3 = sorted({tuple(sorted((3 * u[0] + t[0], 3 * u[1] + t[1] - 3, 3 * u[2] + t[2] - 6))) for u in U for t in T})
        r = tied.Tower(K3, 3, {1: T, 2: U}).read()
        row = {'layer above': s, 'its knots': len(U), 'substitution knots': len(K3), 'strict': r['strict'],
               'needed at the top': r['knots needed at the top'], 'gate': SU.G.gate_fast(K3)}
        out.append(row); print(row, flush=True)
    (HERE / 'out' / 'subst.json').write_text(json.dumps(out, indent=1))
