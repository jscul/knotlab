"""Independent finite check of the two repairs on the actual not-all-equal knots.

Use .venv/bin/python -B research/ESSENTIAL-RETURNS-20261211-001/rescue_check.py
from the repository root. No input or output from the derivation check is used.
"""
import json
from itertools import count, product
from time import monotonic
from sys import argv

from pysat.solvers import Solver

ADVANCE = dict(H=(1,0), V=(0,1), A=(1,3), B=(1,9),
               G=(3,15), F=(3,21), P=(0,1), Q=(0,1), T=(0,1), U=(0,1),
               R=(1,-5), S=(1,-7))
MEET = ('VAB','VBA', 'GVP','BPQ','QGR','RHV', 'FVT','ATU','UFS','SHV')
SEEDS = [('H',0,0), ('V',1,0), ('A',1,5), ('G',1,5), ('F',2,14)]
WORDS = [''.join(w) for w in product('01',repeat=3)]
MIXED = WORDS[1:-1]


def build(i, h, meeting):
    # Include both extremes of each range, and as many indices as the *second*
    # return requires. F, T, U, S stand for G1, P1, Q1, R1.
    m, n = 4*i, max(14,h,14*i if meeting=='VAB' else 10*i)
    variables = count(1)
    def block():
        return tuple(next(variables) for _ in range(3))
    site = {(k,u,v):block() for k in ADVANCE for u in range(m+1) for v in range(n+1)}
    rows = [site[key] for key in SEEDS]
    def link(x,y):
        for t in range(3):
            rows.append(y[:t]+x[t:t+1]+y[t+1:])
    for (k,u,v),source in site.items():
        a,b = ADVANCE[k]
        dest = site.get((k,u+a,v+b))
        if dest:
            via = block()
            link(source,via)
            link(via,dest)
    omitted = []
    for u in range(m+1):
        for v in range(n+1):
            for x,y,z in MEET:
                a,b,c = block()
                d,e,f = block()
                link(site[x,u,v],(a,b,c))
                link(site[y,u,v],(a,e,f))
                link((d,e,f),site[z,u,v])
                rows.append((d,b,f))
                match = (u,v,x+y+z)==(i,h,meeting)
                (omitted if match else rows).append((d,e,c))
    assert len(omitted)==1
    return site,rows,omitted[0],next(variables)-1,(m,n)


def check(i,h,meeting):
    site,rows,knot,variables,limit = build(i,h,meeting)
    targets = [(meeting[2],i,h),('V',2*i,0),('V',4*i,0)]
    other = (meeting[1],i,h)
    interventions = dict(intact=knot, removed=None, pulse=site[targets[1]],
                         product=site[targets[0]], already_made=site[other])
    expected = dict(intact='666', removed='888', pulse='868',
                    product='666',already_made='888')
    results = {}
    for variant,extra in interventions.items():
        with Solver(name='cadical195') as s:
            for trip in rows+([extra] if extra else []):
                s.add_clause(trip)
                s.add_clause([-x for x in trip])
            readings = {}
            for key in [*targets,other]:
                vals = []
                for word in WORDS:
                    if s.solve(assumptions=[x if b=='1' else -x for b,x in zip(word,site[key])]):
                        vals.append(word)
                readings[str(key)] = vals
            for key,width in zip([*targets,other],expected[variant]+'6',strict=True):
                assert readings[str(key)] == (MIXED if width=='6' else WORDS), (variant,key,readings)
            results[variant] = readings
    return dict(index=[i,h],meeting=meeting,upper_indices=limit,
                distinctions=variables,intact_knots=len(rows)+1,readings=results)

if __name__=='__main__':
    t = monotonic()
    cases = [(1,5,'VAB'),(2,14,'VBA'),(4,20,'VAB')]
    data = [check(*args) for args in cases[:int(argv[1]) if len(argv)>1 else None]]
    print(json.dumps(data, indent=1))
    import sys
    print('seconds',round(monotonic()-t,3),file=sys.stderr)
