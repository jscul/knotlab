"""autarky.py: is every copy the rest never restricts explained by an autarky?  TIED-COPIES-20261203-001.

For each of the 16 strict, gate-passing, one-work-group stages (joined_*.json) and each copy: is there an assignment of
the distinctions the copy does not hold under which every other knot holds a 0 and a 1 among its members outside the
copy (so the rest is satisfied whatever the copy does)?  That is sufficient for "the rest never restricts the copy";
the test is whether it also accounts for every unrestricted copy found by apart.py.
Usage: autarky.py"""
import sys, json, glob, itertools
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tied, controls


def outside_autarky(K, S_idx):
    S = set(S_idx); held = {x for i in S for x in K[i]}
    cl = []
    for i, k in enumerate(K):
        if i in S:
            continue
        out = [x for x in k if x not in held]
        if len(out) < 2:
            return False
        cl.append([x + 1 for x in out]); cl.append([-(x + 1) for x in out])
    with Solver(name='g4', bootstrap_with=cl) as s:
        return s.solve()


if __name__ == '__main__':
    T = tied.PATTERNS['P6']; laws, n = controls.stage(T, 2); nT = len(T)
    def blocks(t):
        return tuple(sorted(x // 3 for x in t))
    cb = [blocks(laws[c * nT]) for c in range(nT)]
    agree = disagree = 0; rows = []
    for f in sorted(glob.glob(str(HERE / 'out/joined_near_*.json'))):
        src = Path(f).name.replace('joined_', '')
        d = json.load(open(HERE / 'out' / src))
        for r in json.load(open(f)):
            if len(d['rows'][r['row']]['groups']) != 1:
                continue
            K = [tuple(k) for k in d['rows'][r['row']]['knots list']]
            for c in range(nT):
                S = [i for i, k in enumerate(K) if blocks(k) == cb[c]]
                a = outside_autarky(K, S)
                un = r['splits'][f'copy {list(T[c])}']['T does not reach S']
                rows.append({'stage': src, 'row': r['row'], 'copy': list(T[c]), 'unrestricted': un, 'autarky': a})
                if a and not un:
                    raise SystemExit('an autarky with the copy restricted: impossible')
                agree += (a == un); disagree += (a != un)
    print('copies read:', len(rows), '| unrestricted:', sum(r['unrestricted'] for r in rows),
          '| with an outside autarky:', sum(r['autarky'] for r in rows), '| unrestricted without one:', disagree)
    json.dump(rows, open(HERE / 'out/autarky.json', 'w'), indent=1)
