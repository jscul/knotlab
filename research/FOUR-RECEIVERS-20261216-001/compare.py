"""Finite controls for the two-equation proof and the role of minimum words."""
from itertools import combinations
from collections import Counter
from pathlib import Path
from fractions import Fraction as Q
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'WHOLE-CHOICES-20261216-001'))
from check_counts import check,inspect,move
from readers import law


def span(M):
    S={0}
    for x in M:
        if x not in S:
            S|={x^v for v in S}
    return frozenset(S)


def all_linear(n):
    # Every excluded space must contain 1. Add generators of even weight,
    # using one of the two complementary representatives each time.
    one=(1<<n)-1
    E={z for z in range(one+1) if not z.bit_count()%2}
    Ls={frozenset({0,one})}
    for x in sorted(E):
        if x>one//2:continue
        Ls.update([T|frozenset(x^y for y in T) for T in Ls if x not in T])
    return E,Ls-{frozenset(E)}


def inventory(n):
    E,spaces=all_linear(n)
    cuts=[{x for x in E if (x&m).bit_count()%2} for m in E if 0<m<1<<(n-1)]
    cubes=[(d,{x for x in d if x.bit_count()==2}) for d in cuts]
    counts=Counter()
    distinct=set()
    for T in spaces:
        S=E-T
        M=frozenset(x for x in S if x.bit_count()==2)
        assert M
        distinct.add(M)
        U=set().union(*(d for d,m in cubes if d<=S))
        V=set().union(*(d for d,m in cubes if m<=M))
        K=span([x for x in T if x.bit_count()==2]+[(1<<n)-1])
        assert U==S and V==E-K
        assert (S==V)==(K==T)
        counts['total']+=1
        counts['exact' if S==V else 'larger']+=1
    return dict(counts,distinct_minima=len(distinct),cuts=len(cuts))


def table(kind):
    def take(z):
        a=sum(((z>>(2*j))&3) in (1,2) for j in range(4))
        return [a in (2,4),a==2,z.bit_count() in (2,6) or a==4,z.bit_count() in (2,4,6)][kind]
    return {w for w in range(256) if take(w)}


def direct(H,n):
    if n==0:return int(0 in H)
    m=1<<(n-1)
    return law.node(n,direct({z for z in H if z<m},n-1),
                     direct({z-m for z in H if z>=m},n-1))


def play(h,p,i):
    # Actual initial names need not be equivalent in these controls.
    g,d,N,o=law.menu(h)
    x,y=p
    assert x in d and y in d
    z=law.pay(h,x,y,9+6*i)
    assert bool(z)==bool(g[x]>>y&1)
    return z,(Q(1,d[x])+Q(1,d[y]))/N if z else Q(),[N,o,d[x],d[y]]


def trace(t,pairs):
    rows=[]
    P=Q(1)
    for j,p in enumerate(pairs):
        t,b,r=play(t,p,j)
        P*=b
        rows.append([p,str(b),r])
        if not t:break
    return t,dict(rows=rows,price=str(P))


def sample(h,k,short):
    s=Q()
    counts=Counter()
    for p in combinations(range(1,9),2):
        a,c,_=play(h,p,0)
        assert c==Q(1,28)
        g,d,N,o=law.menu(a)
        assert all((g[x]>>y)&1 for x,y in combinations(range(9,15),2))
        val=sum(Q(5,N*d[x]) for x in range(9,15))
        s+=c*val
        counts[str((d[9]+1,o))]+=1
        if short and p==(1,3):break
    _,b=trace(h,[(5,7),(1,6)])
    assert Q(b['price'])==[Q(1,28*66),0][k]
    return dict(second_latest=str(s),by_size_offers=counts,probe=b)


def controls(pilot):
    starts=[table(i) for i in range(4)]
    trees=[direct(H,8) for H in starts]
    assert all(law.menu(t)[-1]==28 for t in trees)
    for a,b in [(0,1),(2,3)]:
        assert starts[a]!=starts[b] and {x for x in starts[a] if x.bit_count()==2}=={x for x in starts[b] if x.bit_count()==2}
    out={}
    for k,(H,t) in enumerate(zip(starts,trees)):
        v=check(8,{format(w,'08b') for w in H})
        assert v['is_knot']
        out[k]=dict(canonical=v,missing=len(H))
        if k in (0,1):
            out[k].update(sample(t,k,pilot))
            x,out[k]['erase']=trace(t,[(1,2),(9,10),(11,12),(13,15),(14,21)])
            assert x
            if not k:y=x
            else:assert y==x
        else:
            z,out[k]['four']=trace(t,[(1,2),(3,4),(5,6),(7,8)])
            assert z
            if k==2:
                assert Q(out[k]['four']['price'])==Q(1,201600)
                a=1
                for j in range(4):
                    a=law.place(tuple(a if i in (2,4) else 0 for i in range(7)),14+6*j)
                assert a==z
            else:assert z!=a and law.intersect(a,z)==a
    for q in ([4] if pilot else [4,6,8]):
        for k in range(2):
            out[k][q]={}
            for p in [(0,1),(0,2)]:
                H=move(starts[k],8,p,q)
                out[k][q][str(p)]=inspect(H,6+q,3)
    return out


if __name__=='__main__':
    pilot='--pilot' in sys.argv
    if '--linear' in sys.argv:
        data={n:inventory(n) for n in ([4,6] if pilot else [4,6,8])}
    else:data=controls(pilot)
    print(json.dumps(data,indent=2))
