"""measure.py: how much spare binding the over-tied rule has.  THIN-TIE-20261203-001.

Rule B at height 4 (TIE-EVERY: the 48-knot tied layer beneath every knot, 2,304 knots): the fewest knots that a state
with the three top readings equal must break (each such state breaks at least one knot, since the top is bound; no
single knot is needed, so the least is at least 2).  Exact: a break indicator per knot, a totaliser over them, and
increasing bounds until a state exists.  The same for the plain substitution P6^4 (control: 1, since every knot is
needed) and for the tied layer S2 itself at height 2.
Usage: measure.py"""
import sys, json, time, itertools
from pathlib import Path
from pysat.solvers import Solver
from pysat.card import ITotalizer
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/TIE-EVERY-20261203-001'))
_argv = sys.argv[:]
import tieevery as TE, rules as RU
import controls
sys.argv = _argv
H, R, tied = TE.H, TE.R, TE.tied


def least_break(K, h, kmax=200):
    n = 3 * 3 ** h; cl = []; nxt = [n + 1]
    def new():
        nxt[0] += 1; return nxt[0] - 1
    def maj(a, b, c):
        o = new()
        for x, y in itertools.combinations((a, b, c), 2):
            cl.append([-x, -y, o]); cl.append([x, y, -o])
        return o
    level = [x + 1 for x in range(n)]
    while len(level) > 3:
        level = [maj(*level[3 * i:3 * i + 3]) for i in range(len(level) // 3)]
    top = level
    br = []
    for k in K:
        b = new(); br.append(b)
        a_, b_, c_ = (x + 1 for x in k)
        cl.append([a_, b_, c_, b]); cl.append([-a_, -b_, -c_, b])
    cl += [[-t] for t in top]                        # top all 0 (all 1 is the complement)
    tot = ITotalizer(lits=br, ubound=kmax, top_id=nxt[0])
    with Solver(name='g4', bootstrap_with=cl + tot.cnf.clauses) as s:
        for k in range(0, kmax + 1):
            if k < len(tot.rhs) and s.solve(assumptions=[-tot.rhs[k]]):
                m = set(x for x in s.get_model() if x > 0)
                return k, [list(K[i]) for i, b in enumerate(br) if b in m]
    return None, None


if __name__ == '__main__':
    t0 = time.time(); res = {}
    S2 = R.advisor_stage(); cr2 = {1: tied.plain_crossings(H.T, 2)[1]}
    for name, K, h in [('the tied layer S2 (height 2)', S2, 2),
                       ('P6^4 (height 4, control)', controls.stage(H.T, 4)[0], 4),
                       ('rule B, S2 (x) S2 (height 4)', RU.product(S2, 2, cr2, S2, 2, cr2)[0], 4)]:
        k, broken = least_break([tuple(sorted(x)) for x in K], h)
        res[name] = {'knots': len(K), 'fewest knots a top-equal state breaks': k, 'one such set': broken,
                     'seconds': round(time.time() - t0)}
        print(name, res[name]['knots'], k, broken, round(time.time() - t0), flush=True)
    json.dump(res, open(HERE / 'out/measure.json', 'w'), indent=1)
