"""Replay small future-language controls by literal binary completions in a shared-word table."""
from questions import check,law,realize
import sys,json
from itertools import product
from math import prod
from fractions import Fraction as Q

def again(root,pair,new,q):
    edges=law.cofactors(root,*pair)
    rows=[]
    for k in range(q+1):
        choices=[v for bits,v in edges.items() if (sum(bits)+k)%2 or sum(bits)+k in (0,q+2)]
        t=choices[0]
        for r in choices[1:]:t=law.intersect(t,r)
        rows.append(t)
    return law.place(tuple(rows),new+q-1)

def tape(n,sign,q,record):
    state=law.place(tuple(int(k%2==sign) for k in range(n+1)),n)
    a=[]
    for j,pair in enumerate(record):
        old=state
        new=n+1+j*q
        state=again(old,pair,new,q)
        if q%2==0:
            # Both input classes exist for the four and six fresh cases.
            g,d,N,count=law.menu(old)
            x,y=pair
            assert bool(state)==bool(g[x]>>y&1)
            price=(Q(1,d[x])+Q(1,d[y]))/N if state else 0
            a.append([pair,str(price)])
        else:
            # Direct checks for the two three-fresh-letter tapes, including the competing menu.
            alive=law.labels(old)
            names={i:set() for i in alive}
            for i,x in enumerate(alive):
                for y in alive[:i]:
                    if again(old,(x,y),new,q):
                        names[x].add(y)
                        names[y].add(x)
            x,y=pair
            N=sum(bool(R) for R in names.values())
            assert bool(state)==(y in names[x])
            price=(Q(1,len(names[x]))+Q(1,len(names[y])))/N if state else 0
            a.append([pair,str(price)])
        if not state:break
    return dict(steps=a,named=str(prod(Q(price) for pair,price in a)))

def run(pilot):
    checks={}
    q3=[(1,2),(3,4),(5,6),(7,8),(9,13)]
    records=[]
    for q in ([3] if pilot else [3,4,6]):
        n=3 if q==3 else 4
        if q==3:
            control={format(k,'05b') for k in range(32) if k.bit_count() in (2,4)}
            checks['incoming']=check(5,control)
            for sign in (0,1):
                checks[str(sign)]=check(3,{format(k,'03b') for k in range(8) if k.bit_count()%2==sign})
        seq=q3 if q==3 else realize(n,((15,1),),q)
        a,b=[tape(n,s,q,seq) for s in (0,1)]
        assert Q(a['named'])>0 and Q(b['named'])==0
        records.append(dict(fresh=q,even=a,odd=b))
    assert all(z['is_knot'] for z in checks.values())
    return dict(checks=checks,records=records)

if __name__=='__main__':print(json.dumps(run('--pilot' in sys.argv),indent=1))
