"""An intrinsic test by live size: look for ambiguity of even the complete missing function."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path
import sys
from shapes import C,P,all_shapes,layout,codes,branches

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"tree"))
from trees import on_tree, fraction, legal
from partition import row_keys, compress, maps, val
from census import generators


@lru_cache(maxsize=5)
def masks(n):
    full = (1<<(1<<n))-1
    high = tuple(full- full//((1<<(1<<i))+1) for i in range(n))
    return full,high


def missing(shape,order):
    """One bit per exterior word. The upward parity at each place is forced."""
    n = shape[0]
    full,bits = masks(n)
    live = iter(order)
    good = full
    def visit(node,parent):
        nonlocal good
        mass,kind,r,sons = node
        incident = [(bits[next(live)],1) for _ in range(r)]
        for part in sons:
            entry = visit(part,kind)
            if kind==part[1]==C:
                entry ^= full
            incident.append((entry,part[0]%2))
        need = 0
        if kind==P and (len(sons)+int(parent is not None)-1)%2:
            need = full
        for row,_ in incident:
            need ^= row
        if parent is None:
            good &= full^need
        else:
            incident.append((need,mass%2))
        if kind==C:
            nonzero,other = 0,0
            for row,changes in incident:
                nonzero |= row
                other |= (row^full) if changes else row
            good &= nonzero & other
        return need
    visit(shape,None)
    assert next(live,None) is None
    return good


def pair_reading(table,n,i,j):
    full,bits = masks(n)
    den = table.bit_count()
    def flip(t,b):
        delta = 1<<b
        return ((t & (full^bits[b]))<<delta) | ((t & bits[b])>>delta)
    other = flip(flip(table,i),j)
    diff = bits[i]^bits[j]
    return (fraction((table & ~other & diff).bit_count(),den),
            fraction((table & diff).bit_count(),den),
            fraction((table & other & bits[i] & bits[j]).bit_count(),den))


def groups_to_letters(sizes,groups):
    index = 0
    by_site = []
    for r in sizes:
        by_site.append(tuple(range(index,index+r)))
        index += r
    return tuple(tuple(z for site in g for z in by_site[site]) for g in groups)


@lru_cache(maxsize=400)
def info(shape):
    sizes,kinds,graph = layout(shape)
    entries,mass = on_tree(sizes,kinds,graph)
    assert mass>0 and all(legal(v) for v in entries.values())
    groups,t = compress((sizes,),entries)
    return groups,t,groups_to_letters(sizes,groups),mass,entries


def direct(shape):
    n = shape[0]
    _,_,_,m,entries = info(shape)
    bits = missing(shape,range(n))
    assert bits.bit_count()==m
    pos = [i for i,r in enumerate(layout(shape)[0]) for _ in range(r)]
    for i,j in combinations(range(n),2):
        assert pair_reading(bits,n,i,j)==val(entries,pos[i],pos[j])
    return len(pos)*(len(pos)-1)//2


def test_mapping(a,b,f,counts):
    ga,ta,left,_,_ = info(a)
    gb,tb,right,_,_ = info(b)
    if a==b and all(len(g)==1 for g in ga) and codes(a)==codes(b,f):
        counts["tree_maps"] += 1
        return None
    n = a[0]
    lift = [None]*n
    for i,g in enumerate(left):
        for old,new in zip(g,right[f[i]],strict=True):
            lift[new] = old
    assert sorted(lift)==list(range(n))
    counts["word_comparisons"] += 1
    x = missing(a,range(n))
    y = missing(b,lift)
    if x!=y:
        return dict(first=a,second=b,permutation=lift,first_missing=x.bit_count(),
                    second_missing=y.bit_count(),one_difference=((x^y)&-(x^y)).bit_length()-1)


def level(n,bound):
    seen = defaultdict(list)
    counts = Counter()
    for shape in all_shapes(n):
        counts["shapes"] += 1
        if n<=bound:
            counts["literal_pairs"] += direct(shape)
        g,t,letters,m,entries = info(shape)
        if any(len(c)>1 for c in g):
            counts["merged"] += 1
        # Only an index to candidate comparisons. An accidental hash match adds work.
        key = hash(tuple(sorted(row_keys(t))))
        for before in seen[key]:
            f = next(maps(t,info(before)[1]),None)
            if f is None:
                continue
            counts["matching_shapes"] += 1
            bad = test_mapping(shape,before,f,counts)
            if bad:
                return counts,bad
            break
        else:
            seen[key].append(shape)
            counts["different_patterns"] += 1
            for f in generators(t):
                counts["generators"] += 1
                bad = test_mapping(shape,shape,f,counts)
                if bad:
                    return counts,bad
    return counts,None


if __name__=="__main__":
    p = ArgumentParser()
    p.add_argument("bound",type=int)
    p.add_argument("--start",type=int,default=2)
    p.add_argument("--literal",type=int,default=10)
    args = p.parse_args()
    for n in range(args.start,args.bound+1,2):
        c,f = level(n,args.literal)
        print(json.dumps(dict(size=n,counts=dict(c),complete=f is None,discrepancy=f)),flush=True)
        if f:
            break
