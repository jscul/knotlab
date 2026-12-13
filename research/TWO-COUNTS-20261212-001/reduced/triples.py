"""Test the three-name permission implication against literal four-row intersections."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'orientation'))
import check as count
ev = count.tables()


def read(names, entries):
    """Use only the two measured tables on a single menu."""
    h, marks = {}, set()
    for (x,y), predicted in count.predict(names,entries).items():
        h[x,y] = h[y,x] = 2*(predicted.equal_overlap + predicted.unequal_overlap)
        d,u = entries[x,y]
        if predicted.counted == 1 and d==0 and 3*u==2:
            marks.update([x,y])
    answer = set()
    for x in sorted(marks):
        parts = count.components(set(names)-{x}, lambda k,l: 2*h[k,l] != 3*h[x,k]*h[x,l])
        answer.add(frozenset([frozenset([x])]+list(map(frozenset,parts))))
    return answer


def sites(t):
    """Direct partition from the tree. Leaf order matches that of literal evaluation."""
    universe = frozenset(range(t[0]))
    found = set()
    def visit(site,start):
        size,kind,loose,children = site
        sub = frozenset(range(start,start+size))
        arms = [frozenset([k]) for k in range(start,start+loose)]
        if sub != universe:
            arms.append(universe-sub)
        start += loose
        for child in children:
            arms.append(visit(child,start))
            start += child[0]
        if kind==ev.C and len(arms)==4 and all(len(a)%2==1 for a in arms):
            found.add(frozenset(arms))
        return sub
    visit(t,0)
    return found


def test(shape, stats):
    n = shape[0]
    names = tuple(range(n))
    data = {p:x[:2] for p,x in count.oracle(ev,shape).items()}
    parts = read(names,data)
    assert parts==sites(shape),(shape,parts,sites(shape))
    stats['shapes']+=1
    stats['four_sites']+=len(parts)
    divisions = [{x:i for i,arm in enumerate(v) for x in arm} for v in parts]
    H = ev.missing(shape,names)
    full,bits = ev.masks(n)
    def flip(a,i):
        return ((a & (full ^ bits[i])) << (1<<i)) | ((a & bits[i]) >> (1<<i))
    once = [flip(H,k) for k in names]
    pairs = {(i,j):H & flip(once[i],j) for i,j in combinations(names,2)}
    nonzero = {pair for pair,(d,u) in data.items() if 2*u!=1}
    for i,j,k in combinations(names,3):
        failure = not (pairs[i,j] & pairs[i,k] & pairs[j,k])
        found = any(m[i]!=m[j] and m[i]!=m[k] and m[j]!=m[k] for m in divisions)
        contrast = (i,j) in nonzero or (i,k) in nonzero or (j,k) in nonzero
        assert not found or failure,(shape,i,j,k)
        assert not contrast or found==failure,(shape,i,j,k)
        stats['triples']+=1
        stats[('some_correlation' if contrast else 'all_zero')+
              ('_four' if found else '_other_failure' if failure else '_permission')]+=1


if __name__=='__main__':
    for n in range(2,int(sys.argv[1])+1,2):
        stats = Counter()
        for shape in ev.all_shapes(n):
            test(shape,stats)
        print(json.dumps(dict(n=n,**stats)),flush=True)
