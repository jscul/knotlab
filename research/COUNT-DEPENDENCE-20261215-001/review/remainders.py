"""Compute the parts kept in common, from their mixed-group formula alone."""
from collections import Counter
from itertools import combinations,product
from math import comb
import json
import sys


def count(sizes):
    names=[i for i,s in enumerate(sizes) for _ in range(s)]
    answers={}
    def exists(groups,p,q):
        # One unmarked exterior, held fixed as the marked letters change.
        key=groups,p,q
        if key not in answers:
            rooms=[n-groups.count(i) for i,n in enumerate(sizes)]
            def try_marks():
                for bits in range(1<<len(groups)):
                    offsets=[]
                    for trial in (bits,bits^p,bits^q,bits^p^q):
                        shift=[0]*len(sizes)
                        for j,g in enumerate(groups):
                            shift[g]+=(trial>>j)&1
                        offsets.append(shift)
                    for v in product(*(range(r+1) for r in rooms)):
                        if (sum(v)+bits.bit_count())%2==0:
                            continue
                        def mixed(t):
                            return all(0<x+y<n for x,y,n in zip(v,offsets[t],sizes))
                        if mixed(0) and mixed(1) and (not q or (mixed(2) and not mixed(3))):
                            return True
                return False
            answers[key]=try_marks()
        return answers[key]
    out=[]
    for k in (2,3,4):
        good=all_queries=0
        for ix in combinations(range(len(names)),k):
            groups=tuple(names[j] for j in ix)
            for p,q in {2:[(3,0)],3:[(3,5),(3,6),(5,6)],4:[(3,12),(5,10),(9,6)]}[k]:
                good+=exists(groups,p,q)
                all_queries+=1
        assert all_queries==comb(len(names),k)*(1 if k==2 else 3)
        out.append(good)
    assert out[0]==comb(len(names),2)
    return out


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("assertions required")
    if sys.argv[1:]==['--pilot']:
        print(count((4,4,4,4)))
        sys.exit()
    seed=count((6,6,6,6))
    repeated=count((4,6,6,6))
    def compose(first,second,third):
        counts=[x+137*y+first*z+second*t+third*w for x,y,z,t,w in
                zip(seed,repeated,[91,822,2250],[91,1056,2352],[91,1092,2397])]
        return dict(S=counts[0],overlap=counts[1],disjoint=counts[2],total=sum(counts[1:]))
    left=compose(0,139,0)
    right=compose(27,0,112)
    assert left['total']==right['total'] and left['S']==right['S'] and left!=right
    print(json.dumps(dict(common24=seed,common22=repeated,left=left,right=right),indent=2))
