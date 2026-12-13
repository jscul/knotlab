"""Whole exact pair tables before fresh-only joint tests. No optimizer rematches rows."""
import json, sys
from pathlib import Path
from itertools import combinations,permutations
from fractions import Fraction as F
from collections import Counter

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'TWO-COUNTS-20261212-001/tree'))
from trees import SEED,birth,measure,legal
from partition import val

START=[(1,2),(3,9),(4,10),(5,11),(6,12),(7,8)]
CASES={
'seed': ([(1,2),(3,4),(5,6),(7,9)],[(8,15),(21,27)],[(10,11),(28,29),(30,31)],[(39,45),(40,51)]),
'released': (START+[(39,40),(41,45)],[(42,46),(43,51)],[(52,53),(54,55),(47,48)],[(63,75),(69,76)]),
'asymmetric': (START+[(39,40),(45,46),(41,42)],[(43,51),(44,57)],[(52,53),(54,55),(47,48)],[(69,81),(75,82)]),
'three_doubles': (START+[(39,40),(41,42)],[(43,45),(13,14)],[(51,52),(53,54),(55,56)],[(75,63),(76,69)]),
'grandchild': (START+[(39,40),(41,42)],[(43,45),(13,14)],[(51,52),(63,64),(53,54)],[(55,69),(56,75)])}


def tables(tape,final):
    t = SEED
    live = dict.fromkeys(range(1,9),0)
    for r,(i,j) in enumerate(tape):
        x,y = live.pop(i),live.pop(j)
        assert legal(val(measure(t)[0],x,y))
        t = birth(t,x,y)
        live.update(dict.fromkeys(range(9+6*r,15+6*r),r+1))
    data,_=measure(t)
    for i,j in final:
        assert legal(val(data,live[i],live[j]))
    both=set()
    for (i,j),(k,l) in permutations(final):
        both.add(legal(val(measure(birth(t,live[i],live[j]))[0],live[k],live[l])))
    assert len(both)==1
    return live,data,both.pop()


def rounding(x,b):
    y=x*(1<<b)+F(1,2)
    return y.numerator//y.denominator


def compare(case):
    prefix,options,common,final=case
    (left,u,a),(right,v,b)=[tables(prefix+[p]+common,final) for p in options]
    assert a!=b
    common_names = left.keys() & right.keys()
    order=sorted(left)
    out=[]
    for targets in permutations(sorted(right.keys()-common_names)):
        match={i:i for i in common_names}
        match.update(zip(sorted(left.keys()-common_names),targets,strict=True))
        assert set(match.values())==set(right)
        counts=Counter()
        first={}
        for i,j in combinations(order,2):
            l=val(u,left[i],left[j])
            r=val(v,right[match[i]],right[match[j]])
            for kind,entry in enumerate('du'):
                x,y=F(*l[kind]), F(*r[kind])
                if x!=y:
                    counts[entry,x,y]+=1
                    first.setdefault((entry,x,y),(i,j))
        assert counts
        maxdiff={}
        for kind in 'du':
            k=max((k for k in counts if k[0]==kind),key=lambda z:abs(z[1]-z[2]),default=None)
            if k:
                maxdiff[kind]=[str(abs(k[1]-k[2])),first[k],str(k[1]),str(k[2])]
        rows=[{entry:sum(cnt for (kind,x,y),cnt in counts.items()
                         if kind==entry and rounding(x,s)!=rounding(y,s))
               for entry in 'du'} for s in range(5)]
        out.append(dict(private=[(i,j) for i,j in match.items() if i!=j],
                        different=[sum(cnt for (kind,x,y),cnt in counts.items() if kind==entry) for entry in 'du'],
                        maximum=maxdiff,unequal_at_bits_0_to_4=rows))
    return dict(names=len(left),measured_pairs=len(left)*(len(left)-1)//2,probes=final,joint=[a,b],matches=out)


if __name__=='__main__':
    print(json.dumps({k:compare(v) for k,v in CASES.items() if k=='seed' or '--pilot' not in sys.argv},indent=2))
