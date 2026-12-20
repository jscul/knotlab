"""Reverse four independent finite prescriptions, retaining both old words at each payment."""

from itertools import product
from time import perf_counter
import argparse
import json


def old(name,i):
    return (name,i)


def pair_odd():
    return 2,[(old('old',0),old('old',1),'F'),(old('F',0),old('F',1),'X'),
              (old('F',2),old('F',3),'Y'),(old('F',4),old('X',0),'U'),(old('F',5),old('Y',0),'V')]


def four_free():
    return 4,[(old('old',0),old('old',1),'F'),(old('old',2),old('F',0),'G'),(old('old',3),old('G',0),'H')]


def classify(parcel):
    n,steps=parcel()
    living={old('old',i) for i in range(n)}
    for a,b,g in steps:
        assert {a,b}<=living
        living-=set((a,b))
        living|={old(g,i) for i in range(6)}
    groups={g:sorted(hit for hit in living if hit[0]==g) for g in sorted({g for g,_ in living})}
    classes=[]
    for names in groups.values():
        representatives={}
        for s in range(1<<len(names)):
            k=s.bit_count()
            tag=k if k in (0,len(names)) else -(1+k%2)
            representatives.setdefault(tag,dict(zip(names,((s>>i)&1 for i in range(len(names))))))
        classes.append(tuple(representatives.values()))
    result=set()
    for candidate in product(*classes):
        states=[{key:val for group in candidate for key,val in group.items()}]
        for a,b,g in reversed(steps):
            before=[]
            for state in states:
                total=sum(state[(g,i)] for i in range(6))
                if total in (0,6):
                    break
                others={k:v for k,v in state.items() if k[0]!=g}
                for v in (0,1):
                    before.append(others|{a:v,b:1^(total%2)^v})
            else:
                states=before
                continue
            break
        else:
            words=frozenset(sum(state[('old',i)]<<i for i in range(n)) for state in states)
            sign=next(iter(words)).bit_count()%2
            assert words==frozenset(w for w in range(1<<n) if w.bit_count()%2==sign)
            result.add(tuple(sorted(words)))
    return sorted(result)


def run(pilot):
    free4=classify(four_free)
    assert len(free4)==2
    if pilot:
        return {'free_four':free4}
    even2=classify(pair_odd)
    assert even2==[(0,3)]
    summaries=[]
    for p,q in product(free4,repeat=2):
        signs=set(); mixed=True
        for a,b,v,w in product(p,q,even2[0],even2[0]):
            x=(a<<2)|((v&1)<<1)|(w&1)
            y=(b<<2)|(v&2)|(w>>1)
            signs.add(2*(x.bit_count()%2)+y.bit_count()%2)
            mixed &= x not in (0,63) and y not in (0,63)
        if mixed:
            summaries.append(sorted(signs))
    assert summaries==[[0,3]]
    return {'free_four':free4,'equal_pair':even2,'supported_signs_of_entire_product':summaries}


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--pilot',action='store_true')
    start=perf_counter()
    out=run(parser.parse_args().pilot)
    out['seconds']=round(perf_counter()-start,6)
    print(json.dumps(out,indent=2))
