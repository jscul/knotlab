"""Check the growth receipts by counting feasible hidden weights of the original O rules."""

import argparse
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import product
import json
from math import comb, prod
from pathlib import Path
from time import perf_counter


@cache
def allowed(r,k):
    return k in (0,r) or k%2==1


def checker(r,case):
    q=r-2
    if case=='exhausted':
        dims=[q]*(r//2)
    else:
        dims=[r-4,q,q] if case=='within' else [r-3,r-3,q]

    @cache
    def tag(w):
        return tuple(i for i in range(3) if allowed(r,w+i)) if case=='exhausted' else w

    @cache
    def missing(tags):
        if case=='exhausted':
            possible=1
            for options in tags:
                new=0
                for i in options:
                    new |= possible<<i
                possible=new
            return not any((possible>>i)&1 and allowed(r,i) for i in range(r+1))
        a,b,u=tags
        if case=='within':
            return not any(allowed(r,a+h+k) and allowed(r,b+h) and allowed(r,u+k)
                           for h in range(3) for k in range(3))
        # Two shared seed names h, plus one other seed and one first-issue name l,m.
        return not any(allowed(r,a+h+l) and allowed(r,b+h+m) and allowed(r,u+l+m)
                       for h in range(3) for l,m in product((0,1),repeat=2))

    def tally(pin):
        axes=[]
        for j,n in enumerate(dims):
            old,new=pin[j]
            histogram=Counter()
            for s in range(n-len(old)+1):
                histogram[tag(s+sum(old)),tag(s+sum(new))]+=comb(n-len(old),s)
            axes.append(histogram.items())
        base=lost=0
        for cells in product(*axes):
            flags,counts=zip(*cells)
            before,after=zip(*flags)
            if missing(before):
                m=prod(counts)
                base+=m
                if not missing(after):
                    lost+=m
        return base,lost

    mass,_=tally([([],[]) for n in dims])
    arithmetic=[]
    for a,b in ((0,0),(0,1)):
        total=lost=0
        for x,y in ((0,1),(1,0)):
            pin=[([],[]) for n in dims]
            pin[a][0].append(x)
            pin[a][1].append(y)
            pin[b][0].append(y)
            pin[b][1].append(x)
            n,f=tally(pin)
            total+=n
            lost+=f
        arithmetic.append({'C':(1<<(sum(dims)-1))-total,'loss':lost,'d':str(Fraction(lost,mass))})
    if case=='exhausted':
        # Certify a shared setting for the cross-group probes. Selected names start zero.
        # Choosing one or two OTHER ones gives the requested odd or even parity.
        def trial(x,p,q):
            return [missing(tuple(tag(k+int(j in delta)) for j,k in enumerate(x)))
                    for delta in (set(),p,q,p^q)]
        corners=trial([2,2,2,2]+[1]*(len(dims)-4),{0,1},{2,3})
        overlap=trial([2,2]+[1]*(len(dims)-2),{0,2},{1,2})
        assert corners==overlap==[True,True,True,False]
    return {'r':r,'case':case,'missing':mass,'numeric':arithmetic}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot',action='store_true')
    opt=parser.parse_args()
    here=Path(__file__).resolve().parent.parent/'replay'
    records=[json.loads(line) for line in (here/'six-ten.jsonl').read_text().splitlines()]
    if opt.pilot:
        records=records[:2]
    else:
        records.append(json.loads((here/'held-out.json').read_text()))
    start=perf_counter()
    checked=[]
    for rec in records:
        item=checker(rec['arity'],rec['case'])
        assert item['missing']==rec['missing']
        for done,saved in zip(item['numeric'],rec['numerical'],strict=True):
            assert done=={k:saved[k] for k in ('C','loss','d')}
        checked.append(item)
    print(json.dumps({'receipts':checked,'seconds':perf_counter()-start},indent=2))
