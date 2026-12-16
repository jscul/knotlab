"""Finite checks of the compatibility questions and of their realization as histories."""
from functools import cache
from itertools import product, combinations
from pathlib import Path
import json,sys
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/p)
              for p in ('FAMILY-RESTRICTION-20261215-001','COMBINE-AGAIN-20261215-001')]
from sections import check
import words as law

def places(m):
    while m:
        b=m & -m
        yield b
        m^=b

@cache
def queries(m):
    if not m:return ((),)
    i=m & -m
    out=list(queries(m^i))
    a=m^i
    while a:
        block=a|i
        for t in queries(m^block):
            for flag in range(1+(block.bit_count()%2==0)):
                out.append(((block,flag),)+t)
        a=(a-1)&(m^i)
    return tuple(out)

def ordered(t):
    return tuple(sorted(t,key=lambda p:p[0]&-p[0]))

def pull(req,x,y,fresh):
    if req is None:return None
    left=[];mixed=[];free=[]
    block=x|y
    unused=fresh
    for mask,forced in req:
        touched=mask&fresh
        if not touched:
            left.append((mask,forced))
        elif touched==mask:
            if not forced:free.append(mask.bit_count()&1)
        else:
            block|=mask^touched
            mixed.append(forced)
        unused&=~mask
    free.extend([1]*unused.bit_count())
    if not free or free==[1]:return None
    forced=(len(free)==1 or free==[1,1]) and all(mixed)
    assert not forced or block.bit_count()%2==0
    return ordered(left+[(block,int(forced))])

def witness_masks(n,req):
    # Each possible witness is a set of words. Use no pullback identity.
    if req is None:return ()
    groups={}
    for w in range(1<<n):
        remaining=w
        signs=[]
        for mask,forced in req:
            remaining &= ~mask
            sign=(w&mask).bit_count()%2
            if sign and forced:break
            signs.append(sign)
        else:
            key=remaining,tuple(signs)
            groups[key]=groups.get(key,0)|(1<<w)
    return tuple(groups.values())

def truth(h,opts):
    return any(h&word_set==word_set for word_set in opts)

def project(h,n,q):
    # Inputs are the two least significant bits. Enumerate all permitted old fillings.
    z=0
    for s,y in product(range(1<<(n-2)),range(1<<q)):
        weights=[y.bit_count()+x.bit_count() for x in range(4)]
        if all(h>>(4*s+x)&1 for x,w in enumerate(weights) if w%2 or w in (0,2+q)):
            z |= 1<<(s+(y<<(n-2)))
    return z

def realize(n,request,q):
    req=list(request);path=[]
    while req:
        m,even=req.pop(0)
        x,y,*tail=places(m)
        f=(1<<n)*((1<<q)-1)
        path.append((x,y,f))
        if not even:
            if tail:req.append((sum(tail)+(1<<n),0))
        elif not tail:
            req.append((f,0))
        else:
            req.extend([(tail[0]+(1<<n),1),(sum(tail[1:])+(2<<n),1),(f^(3<<n),0)])
        n+=q
    back=()
    for x,y,f in reversed(path):back=pull(back,x,y,f)
    assert back==request,(back,request)
    return [(x.bit_length(),y.bit_length()) for x,y,f in path]

def exhaustive(pilot):
    n=4;q=4
    valid=[]
    for h in range(1,1<<16):
        if all(not (h>>(w^i)&1) for w in range(16) if h>>w&1 for i in (1,2,4,8)):
            valid.append((h,project(h,n,q)))
    if pilot:valid=valid[:16]
    pre={req:witness_masks(4,req) for req in queries(15)}
    pre[None]=()
    tests=queries(63)
    for row in tests:
        # Remap survivor indices 0,1 to 2,3 and shift fresh indices too.
        back=pull(tuple((m<<2,e) for m,e in row),1,2,240)
        opts=witness_masks(6,row)
        for h,k in valid:
            assert truth(h,pre[back])==truth(k,opts),(h,row,back)
    count=0; longest=0
    for q,n in product([4,6],[4,6,8] if not pilot else [4]):
        for req in queries((1<<n)-1):
            path=realize(n,req,q)
            longest=max(longest,len(path))
            count+=1
    return dict(starts=len(valid),nonempty_after=sum(bool(k) for h,k in valid),
                post_questions=len(tests),comparisons=len(valid)*len(tests),
                realized=count,max_total_payments=longest)

def agreement():
    def readings(H):
        n=len(next(iter(H)))
        h=sum(1<<int(w[::-1],2) for w in H)
        return {req for req in queries((1<<n)-1) if truth(h,witness_masks(n,req))}
    hh=[{'0000','1100','0011','1111'},{'0000','1100','0011'},
        {f'{k:04b}' for k in range(16) if k.bit_count()%2==0},
        {f'{k:04b}' for k in range(16) if k.bit_count()%2==1},
        {'000000','110000'},{'000000','110000','001111'}]
    hh.extend([{'010','100'},{'010'},{format(k,'04b') for k in (3,5,6,9,10,12)}])
    hh.append({format(k,'06b') for k in range(64) if k.bit_count()%2==0})
    hh.append({format(k,'06b') for k in range(64) if k.bit_count() in (2,4)})
    hh.append({word for word in hh[-1] if word[2:] not in ('0000','1111')})
    differences=[]
    for i in [0,2,4]:
        a,b=map(readings,hh[i:i+2])
        diff=a^b
        assert (diff and all(len(r)>1 for r in diff)) if i==0 else (
            (diff and all(any(e for m,e in r) for r in diff)) if i==2 else not diff)
        differences.append(dict(positive=[len(a),len(b)],different=len(diff)))
    checks=[check(len(next(iter(h))),h) for h in hh]
    assert all(r['is_knot'] for r in checks)
    return dict(differences=differences,checks=checks,
                even_four=realize(4,((15,1),),4))

def grown():
    # One marked comparison in the actual eight-name law. Automatically test all
    # single-block choices by how many slots of each still-interchangeable birth.
    blocks=[range(5,9),range(11,15),range(15,21),range(21,27)]
    sizes=[len(b) for b in blocks]
    root,_=law.route(law.seed(),9,[(1,2),(3,4),(9,10)])
    def missing(weights):
        a,b,u,v=weights
        return sum(weights)%2 and 0<u<6 and 0<v<6 and (0<a<4 or u%2==0) and (0<b<4 or v%2==0)
    for weights in product(*(range(n+1) for n in sizes)):
        bits=tuple(sorted(((x,int(i<w)) for g,w in zip(blocks,weights)
                          for i,x in enumerate(g)),reverse=True))
        assert bool(law.fixes(root,bits))==bool(missing(weights))
    def probe(t):
        parity=[[],[]]
        for w in product(*(range(v+1) for v in t)):
            parity[sum(w)%2].append(w)
        found=set()
        for rest in product(*(range(n+1-v) for n,v in zip(sizes,t))):
            for b in (0,1):
                if b not in found and all(missing(tuple(x+y for x,y in zip(w,rest))) for w in parity[b]):
                    found.add(b)
            if len(found)==2:break
        return found
    from math import prod,comb
    rows={t:probe(t) for t in product(*(range(v+1) for v in sizes)) if sum(t)>=2}
    totals={}
    first=None
    for t,h in sorted(rows.items(),key=lambda x:(sum(x[0]),x[0])):
        a,b,u,v=t
        other=rows[a,b,v,u]
        k=sum(t); mult=prod(comb(n,w) for n,w in zip(sizes,t))
        counts=totals.setdefault(k,[0,0,0])
        counts[0]+=mult
        counts[1]+=mult*(bool(h)!=bool(other))
        counts[2]+=mult*(k%2==0 and ((0 in h)!=(0 in other)))
        if first is None and bool(h)!=bool(other):
            first=t
    assert sum(t[0] for t in totals.values())==2**20-21
    assert first
    results=[]
    for t in [first,first[:2]+first[:1:-1]]:
        req=((sum(1<<(j-1) for b,w in zip(blocks,t) for j in b[:w]),0),)
        tape=realize(26,req,6)
        r=root;receipts=[]
        for j,p in enumerate(tape):
            r,row=law.step(r,p,27+6*j)
            receipts.append(row)
            if not r:break
        assert bool(r)==bool(rows[t])
        results.append(dict(group_counts=t,path=tape,prices=receipts))
    return dict(tests=totals,first=results)

if __name__=='__main__':
    pilot='--pilot' in sys.argv
    out={'finite':exhaustive(pilot)}
    if not pilot:
        out.update(prepared=agreement(),grown=grown())
    print(json.dumps(out,indent=1,sort_keys=True))
