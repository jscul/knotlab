"""Full-menu exact prices. No decomposition of the logical process into parts."""
import json, sys
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"FAMILY-RESTRICTION-20261215-001"))
from parts import law, ordinary, parts, products

def prices(start,choices):
    # X means pay across issues, D means pay two in the first one.
    prefix=[(1,2)]
    if start=='even':
        prefix.extend([(3,9),(4,10),(5,11),(6,12),(7,8)])
    base=9+6*len(prefix)
    h,origin=law.route(law.seed(),9,prefix)
    q=base-6
    groups=parts(h)
    w=law.weights(h,q)
    assert w==([2,4] if start=='even' else [1,2,3,4,5])
    result=dict(start=start,choices=choices,menu=[sorted(g) for g in groups],
                preparation=origin,weights=[w],forks=[])
    rows=[]; null=[]
    result['logical']=rows
    result['permanent']=null
    for round_no,ch in enumerate(choices+'T'):
        u=base+24*round_no
        q=u-6
        schedule=[(q,q+1),(q+2,q+3)]
        if ch=='T':
            schedule.extend([(q+4,u),(q+5,u+6)])
        else:
            schedule.extend([(u,u+6 if ch=='X' else u+1),(q+4,q+5)])
        for offset,pair in enumerate(schedule):
            new=u+6*offset
            g,d,n,total=law.menu(h)
            same=all({j,*law.positions(g[j])}==block for block in groups for j in block)
            if offset==2 and ch!='T':
                fork={}
                for variant,candidate in [('X',(u,u+6)),('D',(u,u+1)),('other',(u+6,u+7))]:
                    newh,a=law.step(h,candidate,new)
                    assert newh
                    fork[variant]=a
                assert len({r['named'] for r in fork.values()})==1
                assert [r['slots'] for r in fork.values()]==[36,15,15]
                result['forks'].append(fork)
            groups,b=ordinary(groups,pair,new)
            h,a=law.step(h,pair,new)
            b['same_menu']=same
            assert Q(b['named'])
            rows.append(a);null.append(b)
            if not h:
                assert ch=='T' and offset==3
        if ch!='T':
            assert not (set(range(q,q+6))&set(law.labels(h)))
            w=law.weights(h,u+18)
            assert w==([2,4] if start=='even' and 'D' not in choices[:round_no+1] else [1,2,3,4,5])
            result['weights'].append(w)
    assert bool(h)==any(v%2 for v in w)
    assert len(rows)==len(null)==12 and null[0]['same_menu']
    result.update(original_from_seed=products(origin['steps']+rows),
                  original_from_opening=products(rows),null_from_opening=products(null))
    return result

if __name__=='__main__':
    options=['evenXX'] if '--pilot' in sys.argv else [s+a+b for s,a,b in product(['even','both'],'XD','XD')]
    print(json.dumps({k:prices(k[:-2],k[-2:]) for k in options},indent=1,sort_keys=True))
