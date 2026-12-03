"""parts.py: the advisor's closing checks on the 48-knot stage.  HELD-TIE-20261203-001.

(a) Q_i, the 16 knots whose group-1 member lies in block b_i (the copies under (i,i,i) and (i,i,i+1) with the four
joining knots of crossing (i,i,i)): does the rest reach it, and does it reach the rest (exact, replay.reaches)?
(b) The stage relabelled by exchanging members 0 and 2 in a_0 and b_0, which carries (2,11,18) to the founder
(0,9,18): strict, gate, components, and held-pair orders from the founder with the gate after every birth.
Usage: parts.py"""
import sys, json, random
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import heldtie as H, replay as R

if __name__ == '__main__':
    K = R.advisor_stage(); res = {'Q parts': []}
    for i in range(3):
        S = [k for k in K if (k[1] - 9) // 3 == i]; T = [k for k in K if k not in set(S)]
        rs = R.reaches(S, T); rt = R.reaches(T, S)
        res['Q parts'].append({'i': i, 'knots': len(S), 'rest reaches it': rs[0], 'it reaches the rest': rt[0]})
    print(res['Q parts'], flush=True)
    sw = {0: 2, 2: 0, 1: 1}
    def relabel(x):
        if x < 3:
            return sw[x]
        if 9 <= x < 12:
            return 9 + sw[x - 9]
        return x
    K2 = sorted(tuple(sorted(relabel(x) for x in k)) for k in K)
    r = H.read(K2); r['holds the founder'] = H.FOUNDER in K2; r['in the pool'] = all(k in set(H.pool('cover+join')) for k in K2)
    res['relabelled'] = r
    print({k: v for k, v in r.items()}, flush=True)
    o = R.orders(K2, [H.FOUNDER], 5, 1)
    res['orders from the founder'] = o
    res['log10 weight from the founder, q = 0.1'] = round(R.weight(K2, H.FOUNDER, 0.1), 1)
    print([(x['reached'], x['every read prefix passes']) for x in o], res['log10 weight from the founder, q = 0.1'])
    json.dump(res, open(HERE / 'out/parts.json', 'w'), indent=1)
