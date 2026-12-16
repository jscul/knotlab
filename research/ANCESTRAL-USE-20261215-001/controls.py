"""K1–K3 for the prepared controls, their first updates and the six-name same-law control."""
from itertools import product, combinations
from pathlib import Path
import sys, json
base=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(base/'FAMILY-RESTRICTION-20261215-001'),str(base/'COMBINE-AGAIN-20261215-001')]
import words as w
from sections import check

def cube(n):
    return {''.join(s) for s in product('01',repeat=n)}

def parity(s):
    return s.count('1')%2

def banned(count):
    return {x+y for x in cube(2) for y in cube(count) if parity(y)==0 and parity(x)!=int(y[0])}

def replace(h,pair,rule):
    n=len(next(iter(h)))
    f=len(next(iter(rule)))-2
    seq=[i for i in range(n) if i not in pair]
    # Actual parent assignments in the original positions. Literals written out before projection.
    def old(x,s):
        a=dict(zip(seq,s));a.update(zip(pair,x))
        return ''.join(a[i] for i in range(n))
    return {s+y for s in cube(n-2) for y in cube(f)
            if all(x+y in rule or old(x,s) in h for x in cube(2))}

def offers(h):
    return sorted({tuple(i for i in range(len(a)) if a[i]!=b[i]) for a,b in combinations(h,2)
                   if sum(x!=y for x,y in zip(a,b))==2})

def controls(pilot):
    old={s for s in cube(3) if not parity(s)}
    checks={'old':old}; data={}
    for f in [2,3,4]:
        rule=banned(f)
        viable=[y for y in cube(f) if sum(x+y in rule for x in cube(2))==2]
        assert len({int(y[0]) for y in viable})==2
        assert all(sum(x!=z for x,z in zip(a,b))!=1 for a,b in combinations(viable,2))
        checks['rule_'+str(f)]=rule
        after=replace(old,(0,1),rule) if f<4 else replace(rule,(3,4),rule)
        if f<4:
            assert after=={y[0]+y for y in viable}
            if f==2:assert not offers(after)
            if f==3:
                assert offers(after)==[(2,3)]
                twice=replace(after,(2,3),rule)
                assert twice=={v[0]*2+v for v in viable}
                checks['twice_3']=twice
        else:
            assert {s[3:] for s in rule if s[:3]=='010'}==old
            assert after=={x+t+v for x in cube(2) for t in cube(2) for v in viable
                           if parity(x)!=int(t[0]) and v[0]==str(parity(t))}
            assert (5,6) in offers(after)
        checks['after_'+str(f)]=after
        data[f]=dict(viable=sorted(viable),after=sorted(after),offers=offers(after))
    data['allowed_checks']={k:check(len(next(iter(v))),v) for k,v in checks.items() if not pilot or k=='after_4'}
    assert all(z['is_knot'] for z in data['allowed_checks'].values())
    for name,tape in [('six',[(1,2),(9,3),(15,4),(21,5),(27,6)]),
                      ('replaced',[(1,2),(9,3),(4,5),(21,6),(15,27)])]:
        parents={i:{i} for i in range(1,9)}
        for j,(a,b) in enumerate(tape):
            if j==4 and name=='replaced':assert not set(parents).intersection(range(1,7))
            used=parents.pop(a)|parents.pop(b)
            parents.update((i,used) for i in range(9+j*6,15+j*6))
        assert used==set(range(1,7))
        h,data[name]=w.route(w.seed(),9,tape)
        assert h
    assert data['six']['named']=='1/11629094400'
    return data

if __name__=='__main__':print(json.dumps(controls('--pilot' in sys.argv),indent=1))
