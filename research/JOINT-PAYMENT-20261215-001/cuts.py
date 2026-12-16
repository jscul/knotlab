"""Exact two-draw sums. A bit of H denotes an allowed tuple of weights in the MISSING set."""
import sys, json, time
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations_with_replacement as pairs
from math import comb

# Mixed radices: the original eight, then one digit per subsequent issue.
stride=(1,)+tuple(9*7**j for j in range(12))

def sub(n,ij):
    r=list(n)
    for i in ij:
        r[i]-=1
    return tuple(r)

@lru_cache(maxsize=512)
def box(n):
    if not n:
        return 1
    a=box(n[:-1])
    return sum(a << (v*stride[len(n)-1]) for v in range(n[-1]+1))

def types(n):
    return [(i,j) for i,j in pairs(range(len(n)),2) if n[i] and n[j] and (i!=j or n[i]>=2)]

def multiplicity(n,p):
    i,j=p
    return comb(n[i],2) if i==j else n[i]*n[j]

def sections(h,n,p):
    i,j=map(stride.__getitem__,p)
    valid=box(sub(n,p))
    return ((h>>i)&(h>>j)&valid,h&(h>>(i+j))&valid)

def changes(h,n,p):
    i,j=map(stride.__getitem__,p)
    return bool(((h>>i)^(h>>j))&box(sub(n,p)))

def fresh(x,y,k):
    step=stride[k]
    return sum((x if w%2==0 else y)<<(step*w) for w in range(1,6))

def after(n,p,x,y):
    # The other fresh letters can be kept mixed at either parity.
    r=sub(n,p)
    k=len(n)
    support={(k,k):3}
    for a,b in types(r):
        i,j=stride[a],stride[b]
        valid=box(sub(r,(a,b)))
        diff=bool((((x>>i)&(x>>j))|((y>>i)&(y>>j)))&valid)
        same=bool(((x&(x>>(i+j)))|(y&(y>>(i+j))))&valid)
        if diff or same:
            support[a,b]=diff+2*same
    for a,m in enumerate(r):
        if m and ((x&(y>>stride[a]))|(y&(x>>stride[a])))&box(sub(r,(a,))):
            support[a,k]=3
    return support

def prices(n,offers):
    d=[0]*len(n)
    for i,j in offers:
        d[i]+=n[j]-(i==j)
        if i!=j:
            d[j]+=n[i]
    total=sum(m for m,z in zip(n,d) if z)
    if not total:
        return {}
    result={(i,j): Q(multiplicity(n,(i,j))*(d[i]+d[j]),total*d[i]*d[j]) for i,j in offers}
    assert sum(result.values())==1
    return result

def select(g,ij,avoid=()):
    out=[]
    for i in ij:
        out.append(next(x for x in g[i] if x not in out and x not in avoid))
    return tuple(out)

def replace(g,p,number):
    return tuple(tuple(x for x in group if x not in p) for group in g)+(tuple(range(number,number+6)),)

def alternative(g,before,births,p,q):
    # Require the rival first pair to lie in the pre-existing part of q.
    pp=select(g,p)
    qq=select(g,q,pp)
    def same(i):
        return i==q[0] or tuple(sorted((i,q[0]))) in before
    options=[]
    for s,post in births.items():
        if not post.get(q,0)&2 or not all(same(i) for i in s):
            continue
        for avoid in (pp+qq,qq):
            free=[sum(x not in avoid for x in u) for u in g]
            if multiplicity(free,s):
                alt=select(g,s,avoid)
                assert set(qq).isdisjoint(alt)
                options.append((not set(alt).isdisjoint(pp),alt))
                break
    return pp,qq,min(options) if options else (None,None)

def seed():
    return (8,),sum(1<<i for i in (2,4,6)),(tuple(range(1,9)),)

def replay(path):
    n,h,g=seed()
    for a,pair in enumerate(path):
        p=tuple(sorted(next(i for i,v in enumerate(g) if u in v) for u in pair))
        x,y=sections(h,n,p)
        assert x or y
        h=fresh(x,y,len(n))
        g=replace(g,pair,9+6*a)
        n=tuple(map(len,g))
    return n,h,g

def check_control(state,pair,nextpair):
    n,h,g=state
    pos={a:i for i,s in enumerate(g) for a in s}
    p=tuple(sorted(pos[i] for i in pair))
    q=tuple(sorted(pos[i] for i in nextpair))
    assert len(set(pair+nextpair))==4
    x,y=sections(h,n,p)
    assert x or y
    old=bool(sections(h,n,q)[1])
    val=after(n,p,x,y)[q]
    return changes(h,n,p),old,bool(val&2)

def controls():
    path=[(1,2),(3,9),(4,10),(5,11),(6,12)]
    assert check_control(replay(path),(7,8),(13,14))==(False,False,False)
    # For the later controls use the proved product on the ten and the untouched six.
    ten=sum(1<<(a+9*b) for a in range(1,4) for b in range(1,6) if (a+b)%2)
    start=((4,6),ten,((41,42,43,44),(51,52,53,54,55,56)))
    for p in ((41,51),(52,53),(41,42)):
        assert check_control(start,p,(43,44))==((True,True,False) if p==(41,51) else (False,True,True))
    # AB followed by an unrelated payment, then the same two of the triple.
    x,y=sections(ten,(4,6),(0,1))
    ab=fresh(x,y,2)
    full=sum(ab<<(v*stride[3]) for v in (2,4))
    groups=replace(start[2],(41,51),57)+(tuple(range(45,51)),)
    assert check_control(((3,5,6,6),full,groups),(45,46),(43,44))==(False,False,False)

def advance(cut,k,extend):
    nxt={}
    amounts=Counter()
    rival=Counter()
    examples={}
    ways=oldways=secondways=0
    for (n,h),(prob,number,g,path) in cut.items():
        assert prob and h and tuple(map(len,g))==n
        sec={p:sections(h,n,p) for p in types(n)}
        before={p:sec[p] for p in sec if any(sec[p])}
        first=prices(n,before)
        assert first
        births={p:after(n,p,*before[p]) for p in before}
        for p,(x,y) in before.items():
            changed=changes(h,n,p)
            r=sub(n,p)+(6,)
            mass=prob*first[p]
            named=number*multiplicity(n,p)
            oldways+=named
            post=births[p]
            second=prices(r,post)
            assert second
            for q,t in post.items():
                qty=named*multiplicity(r,q)
                secondways+=qty
                amount=mass*second[q]
                if q[-1]==len(n):
                    tag='fresh2' if q[0]==q[1] else 'fresh1'
                else:
                    prior=bool(sec[q][1])
                    now=bool(t&2)
                    assert not now or prior
                    tag=('kept' if now else 'loss') if prior else 'inherited'
                amounts[('changed_' if changed else 'preserved_')+tag]+=amount
                if tag=='loss':
                    assert t==1
                    pp,qq,(overlap,alt)=alternative(g,before,births,p,q)
                    key={None:'no_rival',True:'overlap_only',False:'disjoint'}[overlap]
                    rival[key]+=amount
                    # A witness with opposite first letters forces a change of swap if it is lost.
                    a,b=map(stride.__getitem__,p)
                    w=sec[q][1]
                    has_opp=bool(((w>>a)|(w>>b))&box(sub(sub(n,p),q)))
                    assert not has_opp or changed
                    lab=('changed_' if changed else 'preserved_')+key
                    if lab not in examples:
                        examples[lab]=dict(path=path,p=pp,q=qq,rival=alt,opposite_witness=has_opp)
            if extend:
                hh=fresh(x,y,len(n))
                if (r,hh) not in nxt:
                    pay=select(g,p)
                    nxt[r,hh]=[Q(0),0,replace(g,pay,9+6*k),path+[pay]]
                nxt[r,hh][0]+=mass
                nxt[r,hh][1]+=named
        ways+=number
    assert sum(amounts.values())==1
    assert sum(rival.values())==amounts['changed_loss']+amounts['preserved_loss']
    if extend:
        assert sum(a[0] for a in nxt.values())==1 and sum(a[1] for a in nxt.values())==oldways
    summ=lambda c:{a:str(c[a]) for a in sorted(c)}
    out=dict(cut=k,tables=len(cut),named=[ways,oldways,secondways],joint=summ(amounts),
             loss=str(sum(rival.values())),false=str(amounts['preserved_loss']),
             rivals=summ(rival),examples=examples,stop='0')
    return nxt,out

if __name__=='__main__':
    to=int(sys.argv[1])
    assert 0<=to<=5
    n,h,g=seed()
    controls()
    cut={(n,h):[Q(1),1,g,[]]}
    result=[]
    for k in range(to+1):
        start=time.perf_counter()
        cut,out=advance(cut,k,k<to)
        print('cut',k,'tables',out['tables'],'seconds',round(time.perf_counter()-start,5),file=sys.stderr)
        result.append(out)
        if out['false']!='0':
            break
    print(json.dumps(result,indent=2))
