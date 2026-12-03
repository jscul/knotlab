"""nextheight.py: the advisor's 48-knot stage, read with the joining knots on the part's side, and one height up.
HELD-TIE-20261203-001.

(a) For every union of copies, the same exact test as replay.py with the twelve joining knots put in the part instead
of the rest.  (b) Height 3 by the copying law and by the written substitution (TIED-COPIES' height3.py): strictness,
the gate, the work groups, and shared-pair components (whether held-pair births could grow it from one knot).
Usage: nextheight.py"""
import sys, itertools, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/TIED-COPIES-20261203-001'))
import heldtie as H, replay as R
import height3

if __name__ == '__main__':
    t0 = time.time(); K = R.advisor_stage(); res = {}
    copies = [[k for k in K if H.blocks(k) == H.COPY_BLOCKS[ci]] for ci in range(H.NT)]
    J = [k for k in K if H.joins(k)]
    out = []
    for r_ in range(1, H.NT):
        for C in itertools.combinations(range(H.NT), r_):
            S = [k for ci in C for k in copies[ci]] + J; T = [k for k in K if k not in set(S)]
            rs, n1 = R.reaches(S, T); rt, n2 = R.reaches(T, S)
            out.append({'copies': [list(H.T[ci]) for ci in C], 'rest reaches it': rs, 'it reaches the rest': rt})
    res['unions of copies with the joining knots'] = out
    print('with the joining knots in the part: never reached', [u['copies'] for u in out if u['rest reaches it'] is False],
          '| undecided', sum(u['rest reaches it'] is None for u in out), flush=True)
    for how in ('copy', 'write'):
        K3 = height3.grow(H.T, K, how)
        r = height3.read3(H.T, K, K3, True); r.pop('crossings', None)
        r['shared-pair components'] = H.components(K3)[:8]
        r['number of shared-pair components'] = len(H.components(K3))
        res[f'height 3, {how}'] = r
        print(how, r, flush=True)
    print(round(time.time() - t0, 1), 's')
    json.dump(res, open(HERE / 'out/nextheight.json', 'w'), indent=1)
