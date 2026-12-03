"""supplied.py: the supplied height-2 layers and the written substitution beneath each.  CHECK-ABOVE-20261203-001.

`out/k2_supplied.json` holds three samples (A347): P6², HELD-TIE's 48-knot stage and the 27-knot least layer
(`least.py`: one 9-knot pair set and its two rotations i -> i + 1).  Each is read at height 2 (strict, gate, every
state of P6 realised), then the written substitution (P6's first cover laid beneath every knot, members by slot) is read
at height 3 with the crossings of both layers (strict, gate).  A strict, gate-passing stage has every part passing the
gate (no knot of it is implied by the others: TAKE-UP's Lemma 3, ONE-HELD's Lemma 1), and its knots all lie on the
blocks of a knot of the layer above, so every order of its knots is a legal growth under births on any knot with the
check at k = 0 at height 3: the substitution is possible under that law.
Usage: supplied.py"""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import above as A, grow as G
import tied
sys.argv = _argv

if __name__ == '__main__':
    out = []
    names = ['P6^2', "HELD-TIE's 48-knot stage", 'the 27-knot least layer']
    for row, name in zip(json.load(open(HERE / 'out' / 'k2_supplied.json'))['rows'], names):
        K2 = [tuple(k) for k in row['thinned list']]
        tw = tied.Tower(K2, 2, {1: A.P6}); r2 = tw.read()
        K3 = []
        for t in K2:
            B = [[3 * x + s for s in range(3)] for x in t]
            for (i, j, k) in tied.P6:
                K3.append(tuple(sorted((B[0][i], B[1][j - 3], B[2][k - 6]))))
        K3 = sorted(set(K3))
        tw3 = tied.Tower(K3, 3, {1: A.P6, 2: K2}); r3 = tw3.read()
        res = {'layer': name, 'knots': len(K2), 'strict': r2['strict'], 'needed at the top': r2['knots needed at the top'],
               'gate': G.gate_fast(K2), 'registered gate': tied.faithful(K2, 27),
               'states of P6 not realised': len(A.Above(A.P6, 2, K2).missing(K2)),
               'substitution': {'knots': len(K3), 'strict': r3['strict'], 'needed at the top': r3['knots needed at the top'],
                                'crossings bound': {j: c['bound'] for j, c in r3['crossings'].items()},
                                'gate': G.gate_fast(K3)}}
        out.append(res); print(res, flush=True)
    (HERE / 'out' / 'supplied.json').write_text(json.dumps(out, indent=1))
