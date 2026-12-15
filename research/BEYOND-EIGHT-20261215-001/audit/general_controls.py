"""Direct hidden-bit projection and qualitative reconstruction on selected mixed systems."""

import argparse
from collections import Counter
from functools import cache
from itertools import combinations
import json
from time import perf_counter


def project(n,rules):
    used=Counter(i for _,args in rules for i in args)
    assert sorted(used)==list(range(len(used)))
    assert all(used[i]==(1 if i<n else 2) for i in used)
    compiled=[]
    for t,args in rules:
        assert len(set(args))==len(args) and len(args)>=4 and len(args)%2==0
        compiled.append((t,len(args),sum(1<<i for i in args)))
    h=set(range(1<<n))
    for w in range(1<<len(used)):
        outside=w&((1<<n)-1)
        if outside not in h:
            continue
        for t,k,mask in compiled:
            s=(w&mask).bit_count()
            allowed=(s%2==0) if t=='E' else (s%2==1 or s in (0,k))
            if not allowed:
                break
        else:
            h.remove(outside)
    return frozenset(h)


def observations(h):
    @cache
    def s(i,j):
        p=(1<<i)|(1<<j)
        return any((x^p) in h for x in h)
    @cache
    def interference(p,q):
        return any((x^p) in h and (x^q) in h and (x^p^q) not in h for x in h)
    def iq(i,j,k,l):
        return interference(*sorted(((1<<i)|(1<<j),(1<<k)|(1<<l))))
    return s,iq


def groups(values,linked):
    items=set(values)
    out=[]
    while items:
        found={items.pop()}
        changed=found
        while changed:
            changed={i for i in items if any(linked(i,j) for j in changed)}
            found |= changed
            items -= changed
        out.append(frozenset(found))
    return out


def infer(part,r,iq):
    def visit(u):
        if len(u)==1:
            return min(u)
        links=set()
        for i,j,k in combinations(sorted(u),3):
            ans=(iq(i,j,k,r),iq(i,k,j,r),iq(i,r,j,k))
            if sum(ans)==2:
                links.add(((i,j),(i,k),(j,k))[ans.index(False)])
        ch=groups(u,lambda i,j:tuple(sorted((i,j))) in links)
        assert len(ch)>=2
        i,j=[min(a) for a in ch[:2]]
        deg=1+len(ch)
        if not iq(r,i,r,j):
            kind='P'
        elif any(len(a)%2 for a in [part-u]+ch):
            kind='C'
        elif deg==3 or not iq(i,j,r,min(ch[2])):
            kind='Q'
        else:
            kind='T'
        tree=[visit(g) for g in ch]
        if u==part-{r}:
            tree.append(r)
        return kind,tuple(tree)
    return visit(part-{r})


def admitted(tree,w,partsize):
    # Return table membership, parent-boundary bit in own coordinates and leaf count.
    def rec(node,parent):
        if isinstance(node,int):
            return True,(w>>node)&1,1
        kind,children=node
        bits=[]
        sides=[]
        c=int(parent is not None and parent!='P')
        for child in children:
            ok,b,m=rec(child,kind)
            if not ok:
                return False,0,0
            if isinstance(child,tuple) and child[0]!='P':
                c+=1
                if kind!='P':
                    b^=1
            bits.append(b)
            sides.append(m)
        n=sum(sides)
        deg=len(bits)+int(parent is not None)
        target=(c-1)%2 if kind=='P' else (deg-1)%2 if kind=='Q' else 0
        boundary=(sum(bits)+target)%2
        if parent is not None:
            bits.append(boundary)
            sides.append(partsize-n)
        elif boundary:
            return False,0,0
        if kind=='Q':
            valid=bits.count(0)==1
        elif kind=='T':
            valid=any(bits)
        elif kind=='C':
            valid=any(bits) and bits!=[size%2 for size in sides]
        else:
            valid=True
        return valid,boundary,n
    return rec(tree,None)[0]


def check_case(n,rules):
    h=project(n,rules)
    if not h:
        assert n==0
        return {'arity_list':[len(a) for _,a in rules],'names':n,'missing':0}
    support,iq=observations(h)
    parts=groups(range(n),lambda i,j:support(*sorted((i,j))))
    assert all(support(*sorted((i,j))) for p in parts for i,j in combinations(p,2))
    readers=[]
    counts=Counter()
    for p in parts:
        if len(p)==2:
            i,j=sorted(p)
            readers.append(lambda w,i=i,j=j:((w>>i)^(w>>j))&1)
            continue
        trees=[infer(p,r,iq) for r in sorted(p)]
        def label(node):
            if isinstance(node,int):
                return
            yield (node[0],len(node[1])+int(node is not trees[0]))
            for child in node[1]:
                yield from label(child)
        counts.update(label(trees[0]))
        def common(w,trees=trees,m=len(p)):
            results={admitted(t,w,m) for t in trees}
            assert len(results)==1
            return results.pop()
        readers.append(common)
    built={w for w in range(1<<n) if all(test(w) for test in readers)}
    assert h==built
    return {'arity_list':[len(a) for _,a in rules],'names':n,'missing':len(h),
            'parts':sorted(map(len,parts)), 'sites':{f'{k}{d}':v for (k,d),v in sorted(counts.items())}}


def cases():
    bridge=[[0,1,2,6],[3,4,5,6]]
    triangle=[[0,1,6,8],[2,3,6,7],[4,5,7,8]]
    shared=[10,11,12,13,14,15,16,17]
    five=[('O',[0,1]+shared)]
    five.extend(('E',[2+2*j,3+2*j,10+2*j,11+2*j]) for j in range(4))
    return {'mixed_single_bridge':(6,list(zip('OE',bridge))),
            'opposing_single_bridge':(6,list(zip('OO',bridge))),
            'pure_even_cycle':(6,list(zip('EEE',triangle))),
            'one_odd_or_constant_in_cycle':(6,list(zip('OEE',triangle))),
            'two_odd_or_constant_in_cycle':(6,list(zip('OOE',triangle))),
            'isolated_two_name_factor':(2,[('E',[0,2,3,4]),('E',[1,2,3,4])]),
            'no_living_names':(0,[('O',[0,1,2,3]),('E',[0,1,2,3])]),
            'split_two_changing_large_invariant':(10,five),
            'large_changing_table':(10,[('O',list(range(10)))])}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot',action='store_true')
    opt=parser.parse_args()
    t=perf_counter()
    available=cases()
    if opt.pilot:
        available={k:v for k,v in available.items() if k in ('mixed_single_bridge','pure_even_cycle')}
    out={k:check_case(n,rules) for k,(n,rules) in available.items()}
    if not opt.pilot:
        assert out['one_odd_or_constant_in_cycle']['parts']==[2,4]
        assert out['two_odd_or_constant_in_cycle']['parts']==[2,2,2]
        assert out['split_two_changing_large_invariant']['sites']=={'P3':5,'T5':1}
        assert out['large_changing_table']['sites']=={'C10':1}
    print(json.dumps({'systems':out,'seconds':perf_counter()-t},indent=2))
