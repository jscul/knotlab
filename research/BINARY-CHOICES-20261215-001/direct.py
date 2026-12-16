"""One-step reduction versus projection of the allowed relation and literal containment tests.
All old sets have four names. In the survivor list the low two bits are old.
"""
import json,sys
from pathlib import Path
from itertools import product
from collections import Counter
from functools import cache
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"FAMILY-RESTRICTION-20261215-001"))
from sections import check

@cache
def questions(mask):
    if not mask:return ((),)
    i=mask&-mask
    a=mask^i
    out=list(questions(a))
    while a:
        s=i|a
        for t in questions(mask^s):
            out.extend(((s,sign),)+t for sign in (-1,0,1))
        a=(a-1)&(mask^i)
    return tuple(out)

def words(n,h):
    return {format(w,'0'+str(n)+'b')[::-1] for w in range(1<<n) if h>>w&1}

def starts():
    # No two missing words differing only at one place.
    return [h for h in range(1,1<<16) if all(not h>>(w^i)&1
            for w in range(16) if h>>w&1 for i in (1,2,4,8))]

def allowed(q,demand):
    return tuple(sum(1<<p for p in range(4) if b==-1 or p.bit_count()%2==b)
                 for b in demand)

def demands(allowed):
    return tuple({6:1,9:0}.get(m,-1) for m in allowed)

def project(h,rule):
    # Every allowed input filling of the incoming relation must be old missing.
    return sum(1<<(s+4*y) for s in range(4) for y,m in enumerate(rule) if (h>>(4*s))&m==m)

@cache
def witnesses(n,t):
    if t is None:return ()
    z={}
    for w in range(1<<n):
        key=[];outside=w
        for mask,flag in t:
            b=(w&mask).bit_count()%2
            if flag>=0 and b!=flag:break
            key.append(b)
            outside&=~mask
        else:
            k=outside,tuple(key)
            z[k]=z.get(k,0)|(1<<w)
    return tuple(z.values())

def vector(n,req,hs):
    ws=witnesses(n,req)
    return sum(1<<i for i,h in enumerate(hs) if any(h&m==m for m in ws))

def back(t,profile):
    merged=3
    prior=[];pure=[];mixed=0;sign=0
    for mask,b in t:
        fresh=mask>>2
        if not fresh:prior.append((mask<<2,b))
        elif mask&3:
            merged|=(mask&3)<<2
            mixed|=fresh
            sign=-1 if b<0 or sign<0 else sign^b
        else:pure.append((fresh,b))
    slots={}
    for y,d in enumerate(profile):
        u=y&~mixed
        k=[]
        for m,b in pure:
            v=(y&m).bit_count()%2
            if b>=0 and b!=v:break
            k.append(v);u&=~m
        else:
            key=u,tuple(k)
            slots.setdefault(key,set()).add(-1 if d<0 else d^((mixed&y).bit_count()%2))
    possible=set()
    for s in slots.values():
        if -1 in s or len(s)!=1:continue
        if sign<0:possible.update((0,1))
        else:possible.add(sign^next(iter(s)))
    if not possible:return None
    return ((merged,-1 if len(possible)==2 else next(iter(possible))),)+tuple(prior)

def checkrule(profile,rule,hs,reference,q,pilot):
    n=q+2
    images=[project(h,rule) for h in hs]
    out=Counter()
    for t in questions((1<<n)-1):
        r=back(t,profile)
        out['impossible' if r is None else str(r[0][1])]+=1
        assert reference[r]==vector(n,t,images),(profile,t,r)
    return dict(questions=sum(out.values()),cases=len(images)*sum(out.values()),
                images=sum(map(bool,images)),merged=dict(out))

def run(pilot):
    whole=starts()
    assert len(whole)==742
    hs=whole[:12] if pilot else whole
    reference={r:vector(4,r,hs) for r in (*questions(15),None)}
    if not pilot:assert len(set(reference.values()))==len(reference)
    profiles={}
    for h in whole:
        rule=tuple(15^(h>>(y*4)&15) for y in range(4))
        profiles.setdefault(demands(rule),set()).add(rule)
    small={}
    for profile,rules in sorted(profiles.items()):
        rule=min(rules)
        assert all(project(h,a)==project(h,rule) for h in hs for a in rules)
        small[str(profile)]=dict(laws=len(rules),**checkrule(profile,rule,hs,reference,2,pilot))
    cases={}
    for q in (3,4):
        parity=tuple(y.bit_count()%2 for y in range(1<<q))
        cases['parity'+str(q)]=(q,tuple(b^1 for b in parity))
    cases['odd-or-constant4']=(4,(-1,)+cases['parity4'][1][1:-1]+(-1,))
    for conflict in (0,1):
        d=tuple(-1 if y&3 in (1,2) else ((y>>2).bit_count()%2)^int(conflict and y&3==3)
                for y in range(16))
        cases['offset'+str(conflict)]=(4,d)
    large={}
    for name,(q,d) in cases.items():
        a=allowed(q,d)
        k=check(q+2,words(q+2,sum((15-v)<<(4*i) for i,v in enumerate(a))))
        assert k['is_knot']
        row=checkrule(d,a,hs,reference,q,pilot)
        large[name]=dict(**row,knot=k,even_first_pair=back(((12,0),),d))
    assert large['offset1']['even_first_pair'] is None
    assert large['offset0']['even_first_pair']==((3,-1),)
    return dict(starts=len(hs),old_questions=len(reference)-1,profiles=len(small),
                small=small,larger=large,cases=sum(r['cases'] for r in [*small.values(),*large.values()]))

if __name__=='__main__':print(json.dumps(run('--pilot' in sys.argv),indent=1,sort_keys=True))
