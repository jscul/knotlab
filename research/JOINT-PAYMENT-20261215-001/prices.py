"""Two marked births. Enumerate six old survivors and the two separate families."""
from itertools import product,combinations_with_replacement
from math import prod,comb
from fractions import Fraction as Q
from pathlib import Path
from functools import cache
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'FREE-PERMISSION-20261215-001'))
from prices import inside, pair, single, change

# A family has group 0 for its initial issue, and 1 to 4 in its internal issue order.
test = ((0,0),(0,0),(0,1),(0,2))
other = test[:3]+((0,1),)
bits = tuple(product((0,1),repeat=2))
def old(arm,z,c,u):
    # Each of the four old A letters and each of the six old B letters is present.
    a,b = (c+u,z) if arm=='AA' else (z[:2]+u,z[2:]+c)
    return 0<sum(a)<4 and 0<sum(b)<6 and sum(a+b)%2==1

@cache
def exterior(arm):
    def roots(t):
        return [b for b in bits if sum(b)%2==1-t]
    return {(i,j):{z for z in product((0,1),repeat=6)
                    if all(old(arm,z,c,u) for c in roots(i) for u in roots(j))}
            for i,j in bits}

def margins(arm):
    zlist=list(product((0,1),repeat=6))
    eq=[(0,0),(1,1)]
    x=sum(all(old(arm,z,c,u) for c in eq) for z in zlist for u in bits)
    y=sum(all(old(arm,z,c,u) for u in eq) for z in zlist for c in bits)
    h=exterior(arm)
    print(arm,'equal sections before (q,p)',x,y,'settings by (C,U) parity',
          {str(i)+str(j):len(h[i,j]) for i,j in bits})
    print('first common witness',min(h[1,1],default=None))

@cache
def menu(arm,m,n,control=False):
    choices=(other if control else test,test)
    f=[inside(choices[i][:k]) for i,k in enumerate((m,n))]
    h=exterior(arm)
    active=[t for t in bits if h[t] and all(f[i][1][t[i]] for i in (0,1))]
    assert active
    sizes={(2,i):1 for i in range(6)}
    for k,(sz,rows) in enumerate(f):
        sizes.update({(k,i):s for i,s in enumerate(sz) if s})
    def ok(a,b):
        (k,i),(l,j)=sorted([a,b])
        if k==l:
            if k==2:
                return any(change(z,i,1-2*z[i],j,1-2*z[j]) in h[t] for t in active for z in h[t])
            return any(pair(f[k][1][t[k]],i,j,f[k][0]) for t in active)
        if not single(f[k][1],i):
            return False
        if l==2:
            return any(change(z,j,1-2*z[j]) in h[change(t,k,1-2*t[k])]
                       for t in active for z in h[t])
        return single(f[l][1],j) and any(h[t]&h[1-t[0],1-t[1]] for t in active)
    degree={a:0 for a in sizes}
    menu={}
    for a,b in combinations_with_replacement(sorted(sizes),2):
        qty=comb(sizes[a],2) if a==b else sizes[a]*sizes[b]
        if qty and ok(a,b):
            menu[a,b]=qty
            degree[a]+=sizes[b]-(a==b)
            if a!=b:
                degree[b]+=sizes[a]
    eligible=30+sum(sizes[a] for a,d in degree.items() if d)
    assert eligible==48+4*(m+n)
    masses={ab:Q(q,eligible)*sum(Q(1,degree[x]) for x in ab) for ab,q in menu.items()}
    assert Q(30,eligible)+sum(masses.values())==1
    p=[]
    for k,s in enumerate([m,n]):
        if s<4:
            a,b=((k,i) for i in choices[k][s])
            p.append(masses.get((a,b),Q(0)))
        else:
            p.append(None)
    return p,eligible,sum(menu.values())+comb(24,2)+15,active,degree

def price(arm,path,control=False):
    st=[0,0]
    pathprice=Q(1)
    out=Q(0)
    print(arm,path,'substitute' if control else 'registered')
    for index,ch in enumerate(path):
        k='CU'.index(ch)
        step,eligible,total,active,degs=menu(arm,*st,control=control)
        a,b=((k,i) for i in (other if k==0 and control else test)[st[k]])
        x=step[k]
        print(' ',*st,'on',ch,'eligible',eligible,'offered',total,
              'partners',degs[a],degs[b],'parities',*(''.join(map(str,t)) for t in active),
              'step',x,'prefix',pathprice)
        out+=pathprice*(1-x)
        pathprice*=x
        st[k]+=1
        if not pathprice:
            assert index==len(path)-1
    assert out+pathprice==1
    print(' total',pathprice,'first departure',out,'stop',0,'incl named preparation',pathprice/51480)
    return pathprice

if __name__=='__main__':
    for arm in ('AA','BB'):
        margins(arm)
        price(arm,'CCCC')
        if '--pilot' in sys.argv:break
        price(arm,'UUUU')
    if '--pilot' not in sys.argv:
        for arm in ('AA','BB'):
            price(arm,'CCCCUUUU')
            price(arm,'CCCUUUU')
            price(arm,'CCCUUUCU')
            price(arm,'CCCCUUUU',control=True)
