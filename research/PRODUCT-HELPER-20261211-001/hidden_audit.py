"""Check hidden products on the referee's two physical schedules."""
from itertools import product
import json
import sys
from pysat.solvers import Solver

from crosscheck import supports
from finite.reader import read_knots
from projected import check
from referee.replay import Trace


def inspect(m, core):
    trace = Trace(cyclic=core==5).line(m+1,off_branch=True)
    reading, = read_knots(trace.raw,seed_count=core).assignments
    assert reading.signals == {v:k for k,v in trace.names.items()}
    rows = sorted(trace.birth.items(),key=lambda kv:kv[1].knots[1][2])
    eq = [(*b.knots[0][:2], b.knots[1][2]) for tag,b in rows]
    name = trace.name
    T = 2**m
    def v(n):
        return ("V", 2**n, (5+2*(n%2)) * 2**n)
    def r(n,t):
        return ("R"+str(n%2), 2**n+t, (5+2*(n%2))*(2**n-t))
    earlier = [('H',1,0),('A',1,5)] + [v(n) for n in range(min(3,m+1))]
    earlier += [r(n,t) for n in range(m) for t in (1,2) if t<2**n]
    selected = earlier + [('H',T+1,0),r(m,1),('H',T+2,0)]
    obs = [name(t) for t in selected]
    assert len(set(obs)) == len(obs) == 2*m+5
    z = len(earlier)
    expected = {z:[(1<<z)-1], z+2:[3*(1<<z)-1,3<<z]}
    assert supports(eq,obs) == expected
    result = check(dict(width=len(obs), T=T, supports=expected))
    result.update(core=core, knots=len(trace.raw), observed=obs)
    if m>=3:
        larger = supports(eq, obs+[name(v(3))])
        assert len(obs) in larger
    removed, unaffected = [], []
    for n in range(m+1):
        x = ('BA'[n%2], *v(n)[1:])
        h = ('H', 2**n+1,0)
        q = ('Q'+str(n%2), *v(n)[1:])
        assert name(x) not in obs and x in trace.birth[h].inputs
        for tag in (x, h):
            assert supports(eq, obs, name(tag)) == {z+2:[3<<z]}
            removed.extend(trace.birth[tag].knots)
        assert supports(eq, obs, name(q)) == expected
        unaffected.extend(trace.birth[q].knots)

    def rejected(omitted, tested):
        raw = [[sign*u for u in row] for row in trace.raw if row!=omitted
               for sign in (1,-1)]
        with Solver(name='glucose4', bootstrap_with=raw) as s:
            return [''.join(w) for w in tested if not s.solve(
                assumptions=[u if b=='1' else -u for u,b in zip(obs,w,strict=True)])]
    blocked = result['omitted']
    assert rejected(None,product('01',repeat=len(obs))) == blocked
    assert all(rejected(row,blocked) == [] for row in removed)
    assert all(rejected(row,blocked) == blocked for row in unaffected)
    result.update(creation_and_H_omissions=len(removed), Q_omissions=len(unaffected))
    return result


if __name__=='__main__':
    maximum = int(sys.argv[1]) if len(sys.argv)>1 else 5
    print(json.dumps([inspect(m,k) for m in range(1,maximum+1) for k in (5,6)],indent=2))
