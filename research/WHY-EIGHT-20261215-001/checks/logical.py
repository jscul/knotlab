"""Independent finite comparison to the eight-name process at complete turnover.

Store possible missing words by weights in three opening groups and by
parity in each untouched mixed six. Payments in the shortest replacement
gap must spend two old names. Other offers still contribute their full price.
"""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations_with_replacement, product
from math import comb
from time import perf_counter
import json,sys
from turnover import entropy


def start(within):
    # After the first write the two groups are mixed sixes of odd total.
    sizes = (6,6)
    H = {(a,b) for a in range(1,6) for b in range(1,6) if (a+b)%2}
    sizes, H = spend(sizes,H,0,0 if within else 1)
    return expand(sizes,H, [2])


def expand(sizes,H,indices):
    """Replace selected parity entries (size code -6) by ordinary weights."""
    sizes = list(sizes)
    for i in indices:
        assert sizes[i] == -6
        H = {w[:i]+(k,)+w[i+1:] for w in H for k in range(1,6) if k%2==w[i]}
        sizes[i]=6
    return tuple(sizes),H


def spend(sizes,H,i,j):
    # For each surviving setting, record which old two-letter completions
    # are missing. The next mixed six must ask for exactly two such completions.
    assert sizes[i]>0 and sizes[j]>0 and (i!=j or sizes[i]>=2)
    left = list(sizes)
    left[i]-=1
    left[j]-=1
    table=defaultdict(int)
    for row in H:
        for x,y in product(range(2),repeat=2):
            w=list(row)
            w[i]-=x
            w[j]-=y
            if 0<=w[i]<=left[i] and 0<=w[j]<=left[j]:
                table[tuple(w)] |= 1<<(2*x+y)
    assert all(mask in (1,2,4,8,6,9) for mask in table.values())
    return tuple(left)+(-6,), {w+(int(mask==9),) for w,mask in table.items() if mask in (6,9)}


def offered(sizes,H,i,j):
    if i==j:
        if sizes[i]<0:
            return True
        if sizes[i]<2:
            return False
        for w in H:
            if 0<w[i]<sizes[i] or w[:i]+(w[i]+2,)+w[i+1:] in H:
                return True
        return False
    # A one-letter change alters a weight by 1 or toggles mixed parity.
    for w in H:
        for x,y in product((-1,1),repeat=2):
            v=list(w)
            v[i]+=x
            v[j]+=y
            if tuple(v) in H:
                return True
    return False


def menu(sizes,H):
    # Adjacency within a group excludes the payer itself.
    out = {}
    for i,j in combinations_with_replacement(range(len(sizes)),2):
        if not sizes[i] or not sizes[j]:
            continue
        if offered(sizes,H,i,j):
            out[i,j]=out[j,i]=True
    live = [i for i,s in enumerate(sizes) if s]
    partners = {i:sum(abs(sizes[j])-int(i==j) for j in live if (i,j) in out) for i in live}
    assert all(d>0 for d in partners.values())
    return out, partners


def cost(sizes,perm,degrees,i,j):
    if (i,j) not in perm:
        return Q(0)
    ways = comb(abs(sizes[i]),2) if i==j else abs(sizes[i]*sizes[j])
    return ways*(Q(1,degrees[i])+Q(1,degrees[j]))/sum(map(abs,sizes))


def diagnostic(sizes,H):
    perm,degrees=menu(sizes,H)
    ans=Q(0)
    total=Q(0)
    for i,j in combinations_with_replacement(range(len(sizes)),2):
        p=cost(sizes,perm,degrees,i,j)
        if not p:
            continue
        full,rows=expand(sizes,H,sorted({a for a in (i,j) if sizes[a]<0}))
        s,h=spend(full,rows,i,j)
        assert h
        k=len(s)-1
        d=sum(abs(s[g])-int(g==k) for g in range(len(s))
              if s[g] and offered(s,h,g,k))
        ans+=p*Q(30,sum(map(abs,s))*d)
        total+=p
    assert total==1
    return ans


def solve(within,depth):
    sizes,H=start(within)
    mass={():Q(1)}
    states={(): (sizes,H)}
    stats=[]
    initial=diagnostic(sizes,H)
    for r in range(depth):
        newmass=defaultdict(Q)
        nextstates={}
        for key,prob in mass.items():
            sizes,H=states[key]
            perm,d=menu(sizes,H)
            assert sum(cost(sizes,perm,d,i,j) for i,j in
                       combinations_with_replacement(range(len(sizes)),2))==1
            for i,j in combinations_with_replacement(range(3),2):
                p=cost(sizes,perm,d,i,j)
                if not p:
                    continue
                s,h=spend(sizes,H,i,j)
                assert h
                # A history has a given multiset of opening group pairs.
                # Sort the corresponding fresh parity slots and check exact equality.
                labels=key+((i,j),)
                order=sorted(range(len(labels)),key=labels.__getitem__)
                newkey=tuple(sorted(labels))
                newh={w[:3]+tuple(w[3+a] for a in order) for w in h}
                assert nextstates.setdefault(newkey,(s,newh))==(s,newh)
                newmass[newkey]+=prob*p
        states,mass=nextstates,newmass
        stats.append(len(mass))
    ans={'states':stats, 'D_at_opening':str(initial)}
    if depth==8:
        prob=sum(mass.values(),Q())
        joint=sum(p*diagnostic(*states[k]) for k,p in mass.items())
        ans.update(p_E=str(prob),p_D_given_E=str(joint/prob))
    return ans


if __name__=='__main__':
    t=perf_counter()
    depth=3 if 'pilot' in sys.argv else 8
    w,c=solve(True,depth),solve(False,depth)
    report={'within':w,'cross':c}
    if depth==8:
        a,b=Q(5,11)*Q(w['p_E']),Q(6,11)*Q(c['p_E'])
        x,y=Q(w['p_D_given_E']),Q(c['p_D_given_E'])
        report['difference']=str(x-y)
        report['bits_approx']=entropy((a*x+b*y)/(a+b))-float(a/(a+b))*entropy(x)-float(b/(a+b))*entropy(y)
    print(json.dumps(report,indent=2))
    print('seconds',perf_counter()-t,file=sys.stderr)
