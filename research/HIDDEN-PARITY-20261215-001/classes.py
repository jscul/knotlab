"""Exact full-menu check of the supplied introductions and the class tests."""
import json
import sys
from fractions import Fraction as Q
from math import comb, prod
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'FAMILY-RESTRICTION-20261215-001'))
from parts import law, parts, products
from sections import check


def root(k,t):
    missing={format(i,'0'+str(k)+'b') for i in range(2**k) if i.bit_count()%2==t}
    return law.place(tuple(int(j%2==t) for j in range(k+1)),k),(check(k,missing) if k>=3 else sorted(missing))


def birth(i):
    return 0 if i<=4 else (i-5)//6+1


def replay(h,first,tape):
    rows=[]
    for k,(x,y) in enumerate(tape):
        new=first+6*k
        g,d,n,offers=law.menu(h)
        a,b=[{z for z in d if birth(z)==birth(i)} for i in [x,y]]
        slots=comb(len(a),2) if a==b else len(a)*len(b)
        p=bool(g[x]>>y&1)
        assert all(bool(g[i]>>j&1)==p for i in a for j in b if i!=j)
        assert all(d[i]==d[x] for i in a) and all(d[j]==d[y] for j in b)
        assert n==len(d) and x!=y
        mass=(Q(1,d[x])+Q(1,d[y]))/n if p else Q(0)
        row=dict(pair=[x,y],origins_pair=[birth(x),birth(y)],slots=slots,
                 party=[len(s) for s in parts(h)],eligible=n,offers=offers,
                 degrees=[d[x],d[y]],stop=0,named=str(mass),origins=str(mass*slots))
        rows.append(row)
        h=law.pay(h,x,y,new)
        assert p==bool(h)
        if not h:
            break
    return h,dict(steps=rows,**products(rows))


def run(t,pilot):
    small,chk2=root(2,t)
    spectator=check(3,{word+'0' for word in chk2})
    assert spectator['is_knot']
    weights=law.weights(law.pay(small,1,2,3),3)
    assert weights==([1,3,5] if t==0 else [2,4])
    h,chk4=root(4,t)
    assert chk4['is_knot']
    cut,opening=replay(h,5,[(1,2),(3,4),(5,11),(6,12)])
    assert (opening['named'],opening['origins'])==('1/1330560','5/1232')
    assert [len(s) for s in parts(cut)]==[20]
    tape=[]
    for group in [range(7,11),range(13,17),range(17,23),range(23,29)]:
        a,b,*other=group
        tape.append((a,b))
        for x in other:
            tape.append((x,29+6*(len(tape)-1)))
    if pilot:
        tape=tape[:3]
    end,test=replay(cut,29,tape)
    if not pilot:
        assert bool(end)==(t==0)
    return dict(two=chk2,tie_with_spectator=spectator,six=weights,four=chk4,opening=opening,challenge=test)


if __name__=='__main__':
    pilot='--pilot' in sys.argv
    ans={str(t):run(t,pilot) for t in range(1 if pilot else 2)}
    if not pilot:
        assert ans['0']['opening']==ans['1']['opening']
        s=prod(Q(12+3*j,17+3*j) for j in range(15))*Q(31,32)
        ans['lower']={'at_cut':str(s),'at_start':str(s*Q(5,1232))}
    print(json.dumps(ans,sort_keys=True,indent=1))
