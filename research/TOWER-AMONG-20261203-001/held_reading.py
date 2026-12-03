"""held_reading.py: outside knots that hold a block's reading as a distinction, and a knot on three such readings.
TOWER-AMONG-20261203-001 (the advisor's ten-knot candidate of 3 December 2026, a counterexample to "outside knots
never change the readings").

The three knots (x, y, o), (x, z, o), (y, z, o) on a block {x, y, z} and a new distinction o force o to be the opposite
of the block's majority (any two of x, y, z agree, and o must differ from them).  Beside P6 at height 1: on an A block
and on a B block they pass the gate; on a C block they are refused (Lemma T).  At height 2 they are laid on A blocks 0
and 1 and B block 2 of P6^2 (o1, o2, o3), and one more knot (o1, o2, o3) is laid on the three held readings.
Read: the gate on every prefix of that order of births (each a one-distinction birth: the first knot of a block brings
o, the others share two held distinctions); the words of the nine readings one layer below the top and of the triple of
readings (A0, A1, B2); the top's words and the tower laws needed; and the gate on the grown stage P6^3 + the ten knots.
Usage: held_reading.py OUT.json"""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import among as am


def three(base, o):
    x, y, z = base, base + 1, base + 2
    return [(x, y, o), (x, z, o), (y, z, o)]


def main(outname):
    out = {}
    laws1, n1 = am.stage(1)
    out['height 1, three knots on one block, kept by the gate'] = {
        g: am.faithful(laws1 + three(3 * i, n1)) for i, g in enumerate('ABC')}
    laws, n = am.stage(2)
    o1, o2, o3 = n, n + 1, n + 2
    K = three(0, o1) + three(3, o2) + three(9 + 6, o3) + [(o1, o2, o3)]
    out['births'] = K
    out['every prefix kept by the gate'] = [am.faithful(laws + K[:i]) for i in range(1, len(K) + 1)]
    S = laws + K; idx = list(range(len(S))); R = am.Readings(n, S)
    R0 = am.Readings(n, laws); i0 = list(range(len(laws)))
    below, below0 = R.layers[-2], R0.layers[-2]
    out['words one layer below the top, with the ten knots'] = len(R.words(idx, below))
    out['words one layer below the top, tower alone'] = len(R0.words(i0, below0))
    trip = [below[0], below[1], below[5]]
    out['words of the readings (A0, A1, B2), with the ten knots'] = R.words(idx, trip)
    out['words of the readings (A0, A1, B2), tower alone'] = len(R0.words(i0, [below0[0], below0[1], below0[5]]))
    out['top words'] = len(R.words(idx, R.top))
    out['tower laws needed at the top'] = len(R.needed(idx, list(range(len(laws)))))
    out['outside knots needed at the top'] = len(R.needed(idx, list(range(len(laws), len(S)))))
    laws_up, n_up, cps = am.copies(2); emb = am.embed(2)
    m = lambda x: emb[x] if x < n else x - n + n_up
    out['grown stage P6^3 + the ten knots kept by the gate'] = am.faithful(list(laws_up) + [tuple(sorted(m(x) for x in t)) for t in K])
    json.dump(out, open(HERE / outname, 'w'), indent=1)
    print(json.dumps(out))


if __name__ == '__main__':
    main(sys.argv[1])
