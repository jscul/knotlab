"""verify.py: the readings again by a second encoding.  CHECK-ABOVE-20261203-001.

`above.Above` reads majorities through auxiliary variables (`tied.Tower`, Glucose 4).  Here a block's majority is v
exactly when at least two of its three members are v, written directly as three two-member clauses, and Minisat 2.2
decides.  For a stage K at height 2 beneath P6:
- realised(K, s): some state K allows has block majorities s;
- bound(K, u): no state K allows has the three majorities of crossing u equal.
Read on every finished stage (grown and thinned) of the given output files, on the 48-knot stage, the plain stage and
the 39-knot stage, and on every first loss in HELD-TIE's stored runs (the lost state realised before that birth, not
after it).
Usage: verify.py FILE.json [FILE.json ...]"""
import sys, json, glob, itertools
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/HELD-TIE-20261203-001'))
_argv = sys.argv[:]
import above as A
import heldtie as H, replay as R
sys.argv = _argv
S = A.nae_states(9, A.P6)


def base(K):
    cl = []
    for t in K:
        a, b, c = (x + 1 for x in t); cl.append([a, b, c]); cl.append([-a, -b, -c])
    return cl


def maj(block, v):
    m = [3 * block + i + 1 for i in range(3)]
    return [[x if v else -x, y if v else -y] for x, y in itertools.combinations(m, 2)]


def realised(K, s):
    cl = base(K)
    for blk in range(9):
        cl += maj(blk, bool(s[blk]))
    with Solver(name='m22', bootstrap_with=cl) as so:
        return so.solve()


def bound(K, u):
    for v in (False, True):
        cl = base(K)
        for blk in u:
            cl += maj(blk, v)
        with Solver(name='m22', bootstrap_with=cl) as so:
            if so.solve():
                return False
    return True


def finished(K):
    return all(realised(K, s) for s in S) and all(bound(K, u) for u in A.P6)


if __name__ == '__main__':
    out = {}
    for name, K in [('plain', H.LAWS), ('48-knot', R.advisor_stage()), ('39-knot', R.localised())]:
        out[name] = finished(K); print(name, out[name])
    n = agree = 0
    for f in sys.argv[1:]:
        for r in json.load(open(f))['rows']:
            for key in ('knots list', 'thinned list'):
                if r['stop'] == 'finished' and key in r:
                    n += 1; agree += finished([tuple(k) for k in r[key]])
    out['finished stages read again'] = n; out['finished by the second encoding'] = agree
    print('finished stages', n, 'confirmed', agree)
    m = ok = 0
    for f in sorted(glob.glob(str(ROOT / 'research/HELD-TIE-20261203-001/out/grow_cover+join*.json'))):
        for r in json.load(open(f))['rows']:
            K = [tuple(k) for k in r['knots list']]
            ab = A.Above(A.P6, 2, K)
            for j in range(1, len(K) + 1):
                lost = ab.missing(K[:j])
                if lost:
                    m += 1; ok += realised(K[:j - 1], S[lost[0]]) and not realised(K[:j], S[lost[0]]); break
    out['first losses read again'] = m; out['confirmed'] = ok
    print('first losses', m, 'confirmed', ok)
    (HERE / 'out' / 'verify.json').write_text(json.dumps(out, indent=1))
