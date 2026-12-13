"""All measured matchings on reduced components, with one protected correspondence."""
import json
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from argparse import ArgumentParser

from normalized import C,P,Q,T,codes,all_shapes,expand,blocks,refusal
from trees import on_tree, legal
from partition import compress, row_keys, val
from test import groups_to_letters


def iso(t,u,kt,ku,at=0,to=None):
    # Find one full map, optionally fixing earlier points and sending at to to.
    if len(kt)!=len(ku):
        return
    n=len(kt)
    images={k:[] for k in kt}
    for j,z in enumerate(ku):
        if z not in images:
            return
        images[z].append(j)
    opts=[images[k] for k in kt]
    f=[None]*n
    if to is not None:
        for x in range(at):
            opts[x]=(x,)
        opts[at]=(to,)
    order=sorted(range(n),key=lambda x:len(opts[x]))
    def visit(r,busy):
        if r==n:
            return tuple(f)
        x=order[r]
        for y in opts[x]:
            if busy>>y&1:
                continue
            if all(val(t[1],x,i)==val(u[1],y,f[i]) for i in order[:r]):
                f[x]=y
                z=visit(r+1,busy|1<<y)
                if z is not None:
                    return z
        return None
    return visit(0,0)


def generators(t,keys):
    for x in range(len(keys)):
        for y in range(x+1,len(keys)):
            if keys[x]==keys[y]:
                f=iso(t,t,keys,keys,x,y)
                if f is not None:
                    yield f


@lru_cache(maxsize=400)
def info(shape):
    sizes,types,graph=expand(shape)
    data,mass=on_tree(sizes,types,graph)
    assert mass and all(legal(v) for v in data.values())
    g,t=compress((sizes,),data)
    return g,t,tuple(row_keys(t)),sizes


def check(a,b,f,counts):
    ga,ta,_,sa=info(a)
    gb,tb,_,sb=info(b)
    if a==b and all(len(g)==1 for g in ga) and codes(a)==codes(b,f):
        counts['structural']+=1
        return
    counts['nonstructural']+=1
    if a==b:
        counts['nonstructural_self']+=1
    x=groups_to_letters(sa,ga)
    y=groups_to_letters(sb,gb)
    lift={i:j for h,g in enumerate(x) for i,j in zip(g,y[f[h]],strict=True)}
    A,B=blocks(a),blocks(b)
    for triple in combinations(range(a[0]),3):
        image=tuple(lift[i] for i in triple)
        if refusal(A,*triple)!=refusal(B,*image):
            return dict(source=a,target=b,matching=lift,triple=triple,image=image)


def test(n):
    buckets=defaultdict(list)
    counts=Counter()
    for shape in all_shapes(n):
        counts['descriptions']+=1
        g,t,k,s=info(shape)
        key=hash(tuple(sorted(k)))
        for old in buckets[key]:
            _,u,l,_=info(old)
            f=iso(t,u,k,l)
            if f is not None:
                counts['matched']+=1
                bad=check(shape,old,f,counts)
                if bad:
                    return counts,bad
                break
        else:
            buckets[key].append(shape)
            counts['patterns']+=1
            for f in generators(t,k):
                counts['generators']+=1
                bad=check(shape,shape,f,counts)
                if bad:
                    return counts,bad
    return counts,None


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('first',type=int)
    parser.add_argument('last',type=int)
    args=parser.parse_args()
    for n in range(args.first,args.last+1,2):
        counts,bad=test(n)
        print(json.dumps(dict(size=n,counts=dict(counts),failure=bad)),flush=True)
        if bad:
            raise SystemExit(1)
