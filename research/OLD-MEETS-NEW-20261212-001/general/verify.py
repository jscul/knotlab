"""Compare the measured reconstruction with every named site of the reference."""
import sys
import json
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from read import Reader, C, P, Q, T, HERE

sys.path.insert(0,str(HERE.parent/'bound'))
from normalized import all_shapes,expand
from compare import val,on_tree


def reference(t,x=0):
    n,k,r,children = t
    out = list(range(x,x+r))
    x += r
    for child in children:
        out.append(reference(child,x))
        x += child[0]
    return k,tuple(out)


def records(tree,n):
    # The unordered partitions at all sites, with their individual labels.
    sites = []
    def visit(t):
        if isinstance(t,int):
            return {t}
        k,ch = t
        directions = [visit(v) for v in ch]
        seen = set.union(*directions)
        assert len(seen) == sum(map(len,directions))
        if len(seen)<n:
            directions.append(set(range(n))-seen)
        sites.append((k,sorted(tuple(sorted(d)) for d in directions)))
        return seen
    assert visit(tree) == set(range(n))
    return sorted(sites)


def trial(t,counts):
    n = t[0]
    sizes,types,graph = expand(t)
    data,_ = on_tree(sizes,types,graph)
    sites = [a for a,s in enumerate(sizes) for _ in range(s)]
    pairs = {(i,j):tuple(F(*v) for v in val(data,sites[i],sites[j])[:2])
             for i,j in combinations(range(n),2)}
    truth = records(reference(t),n)
    for reverse in (False,True):
        reader = Reader(n,pairs,reverse)
        tree = reader.recover()
        assert records(tree,n) == truth, (tree,truth)
        counts.update(reader.stats)
    counts["shapes"] += 1
    counts["pairs"] += len(pairs)
    counts["marked_triples"] += n*(n-1)*(n-2)//6


def seven():
    # Three Q sites joined by even parity at P. Bits below are zero indicators.
    groups = {}
    for a in product((0,1), repeat=3):
        for b in product((0,1), repeat=3):
            if max(x+y for x,y in zip(a,b)) <= 1 and (sum(a)+sum(b))%2==0:
                groups.setdefault(b,set()).add(a)
    rows = set.union(*groups.values())
    assert len(rows)==7 and (1,1,1) not in rows
    assert all(r[0]==0 for r in groups[1,0,0])
    return {"projected":len(rows),"unmarked_100":sorted(groups[1,0,0])}


if __name__ == '__main__':
    counts = Counter()
    for n in range(2,int(sys.argv[1])+1,2):
        for t in all_shapes(n):
            try:
                trial(t,counts)
            except Exception:
                print(t,flush=True)
                raise
        counts["through"] = n
        print(json.dumps(dict(counts,seven=seven()),sort_keys=True),flush=True)
