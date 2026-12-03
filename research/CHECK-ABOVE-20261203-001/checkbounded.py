"""checkbounded.py: `above.Bounded` checked.  CHECK-ABOVE-20261203-001.
(1) k = 0 beside the founder refuses exactly the 567 knots off the crossings' blocks; (2) k = 9 (every lift listed)
agrees with the SAT reading (`above.Above`) birth by birth along nine of HELD-TIE's stored runs, up to and including
each run's first lost state, where the lost states are compared.
Usage: checkbounded.py"""
import sys, json, glob
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import above as A, grow as G
sys.argv = _argv
if __name__ == '__main__':
    out = {}; f = G.FOUNDER; CB = {tuple(sorted(u)) for u in A.P6}
    b0 = A.Bounded(A.P6, 2, G.ALL, 0); b0.missing([f])
    adm = [(t, b0.admits([f], [t], commit=False)) for t in G.ALL if t != f]
    out['k0 admits exactly the knots on a crossing'] = all(ok == (A.blocks_of(t) in CB) for t, ok in adm)
    out['k0 admitted'] = sum(ok for _, ok in adm)
    print(out, flush=True)
    n = agree = same_lost = runs = 0
    for fl in sorted(glob.glob(str(ROOT / 'research/HELD-TIE-20261203-001/out/grow_cover+join*.json')))[:3]:
        for r in json.load(open(fl))['rows'][:3]:
            K = [tuple(k) for k in r['knots list']]; runs += 1
            b9 = A.Bounded(A.P6, 2, G.ALL, 9); b9.missing(K[:1]); sat = A.Above(A.P6, 2, G.ALL); sat.missing(K[:1])
            for j in range(1, len(K)):
                x = b9.admits(K[:j], [K[j]]); y = sat.admits(K[:j], [K[j]]); n += 1; agree += x == y
                if not y:
                    same_lost += sorted(A.Bounded(A.P6, 2, G.ALL, 9).missing(K[:j + 1])) == \
                        sorted(A.Above(A.P6, 2, G.ALL).missing(K[:j + 1]))
                    break
    out.update({'k9 against SAT: runs': runs, 'births read': n, 'verdicts agree': agree,
                'first losses with the same lost states': same_lost})
    print(out)
    (HERE / 'out' / 'checkbounded.json').write_text(json.dumps(out, indent=1))
