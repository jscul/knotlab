"""Direct count on parity settings, with three central one-zero restrictions."""
from fractions import Fraction as F
from itertools import combinations,product
from math import prod
import sys,json
from model import probe


def port(a,b,c):
    # The three child bits reverse on their way to the four-place restriction.
    i,j,k=1-a,1-b,1-c
    return i^j^k if i+j+k else None


def settings(L,swap):
    for b in product(range(2),repeat=9):
        inlets=tuple(port(*b[i:i+3]) for i in (0,3,6))
        if None in inlets:
            continue
        out=port(*inlets)
        if out is None:
            continue
        for a,x,y in product(range(2),repeat=3):
            r,s=(y,x) if swap else (x,y)
            if a+r==0 or (1-out)+s==0:
                continue
            need=(a^r)^((1-out)^s)
            for i in (range(L) if need else (-1,)):
                marks=(a,x,y)+b+tuple(int(j!=i) for j in range(L))
                yield sum(v<<p for p,v in enumerate(marks)),30**(9-sum(b))*32**sum(b)


def data(L,swap):
    # Mode counts followed by successful single flips from either mode.
    m=[(2,2,2),(648,648,432),(405000,405000,378000)]+[(30,32,30)]*9+[(2,2,2)]*L
    mass={k:w*2*648*405000*(2**L) for k,w in settings(L,swap)}
    total=sum(mass.values())
    d={}
    group=['a','x','y']+['b'+str(i) for i in range(9)]+['z']*2
    for i,j in combinations(range(len(group)),2):
        flip=sum(w//(m[i][k>>i&1]*m[j][k>>j&1])*m[i][2]*m[j][2]
                 for k,w in mass.items() if k^(1<<i)^(1<<j) in mass)
        d[group[i],group[j]]=((1-F(flip,total))/2,F(1,2))
    d['x','x']=F(5,18),F(1,2)
    d['y','y']=F(29,450),F(1,2)
    d['x','inside']=F(0),F(2,3)
    d['y','inside']=F(0),F(8,15)
    for i in [0,12]+list(range(3,12)):
        odd=F(sum(w for k,w in mass.items() if k>>i&1),total)
        u=odd if i in (0,12) else odd/2+(1-odd)*F(16,30)
        d[group[i],'inside']=F(0),u
    return total,d,len(mass)


def check(L):
    sides=[]
    for swap in (False,True):
        total,d,rows=data(L,swap)
        numbers,m=probe('pair','TTsix',L,swap)
        assert total==m,(total,m)
        for ((s,i),(t,j)),c in numbers.items():
            def name(k,x):
                return {'a':'a','3':'x','5':'y','b':'b'+str(x),'c':'z'}[k]
            k=name(s,i),name(t,j)
            if s==t and i==j:
                k=(k[0],'inside')
            assert c==d.get(k,d.get(k[::-1])),(k,c,d.get(k,d.get(k[::-1])))
        w=[F(1),F(2,3),F(14,15),F(14,15),F(30,31),F(30,31)]
        side={(1-i*j)/2 for i,j in combinations(w,2)}|{F(0),F(1,2)}
        levels=sorted({v[0] for v in d.values()}|side)
        order={k:levels.index(v[0]) for k,v in d.items()}
        sides.append((total,d,levels,order,rows))
    (za,a,A,p,r),(zb,b,B,q,t)=sides
    assert za==zb and a.keys()==b.keys() and all(a[k][1]==b[k][1] for k in a)
    match=(p==q and len(A)==len(B) and all(A.index(v)==B.index(v) for v in side))
    assert match==(L in (20,21))
    ax='a','x'
    return dict(order_preserved=match,rows=[r,t],core_mass=za,
                losses=[[str(x),str(y)] for x,y in zip(A,B)],
                marked_rank=[p[ax],q[ax]],
                marked_next_missing_ratio=[str(F(31,2)*(1-2*d[ax][0])) for d in (a,b)])


if __name__=='__main__':
    print(json.dumps({L:check(L) for L in map(int,sys.argv[1:])},indent=2))
