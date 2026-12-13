"""Check the arbitrary-depth reconstruction against the independent three-name criterion."""
import json
import math
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "bound"))
from normalized import BEFORE, C, P, Q, T, all_shapes, blocks, expand, refusal
from compare import on_tree, val
sys.path.insert(0, str(BEFORE / "orientation"))
from check import components, predict


def read(n, pairs):
    """Only the two measured entries on each named pair. One acting component."""
    names = range(n)
    h = {p: 2*(v.equal_overlap + v.unequal_overlap) for p,v in predict(names, pairs).items()}
    if n == 4 and all(x == F(2,3) for x in h.values()):
        return [tuple(names)], 0
    mixed_three = []
    classes = components(names, lambda x,y: val(pairs,x,y)[0] == 0)
    balanced, w = set(), {}
    for j,c in enumerate(classes):
        if len(c) == 1 or h[c[:2]] == 1:
            w[j] = F(1)
            balanced.add(j)
        else:
            s = len(c)
            if s == 3:
                mixed_three.append(c)
            if s % 2:
                balanced.add(j)
            w[j] = F(2**s - 4, 2**s - 2)
    groups = components(range(len(classes)), lambda i,j: (i in balanced or j in balanced)
                        and val(h, classes[i][0], classes[j][0]) == w[i]*w[j])
    parts = [tuple(x for a in g for x in classes[a]) for g in groups]
    bans = [tuple(x if x in c else n for x in names) for c in mixed_three]
    if len(groups) < 3:
        return bans, 0
    # Reduce to one probe per terminal, with its free flip calibration divided out.
    odds = []
    for g in groups:
        s = len(classes[g[0]])
        odds.append(F(1) if balanced.intersection(g) else F(2**(s-1), 2**(s-1)-2))
    u = range(len(groups))
    data = {}
    for i,j in combinations(u,2):
        a,b = groups[i][0],groups[j][0]
        data[i,j] = val(h,classes[a][0],classes[b][0]) / (w[a]*w[b])

    # Orient each division away from probe 0. Do not rely on any quartet ordering.
    universe = frozenset(u)
    good = []
    for mask in range(1,1 << (len(groups)-1)):
        s = frozenset(i for i in u if (mask << 1) >> i & 1)
        t = universe - s
        a,b = min(s),min(t)
        if all(val(data,x,y)*val(data,a,b) == val(data,x,b)*val(data,a,y)
               for x in s-{a} for y in t-{b}):
            good.append(s)
    splits = [s for s in good if all(not s&t or s<=t or t<=s for t in good)]
    joins = 0

    def reduce_site(kind, arms):
        # arm: set of terminals, probe, odds, free flip fraction, exposed kind
        s = frozenset().union(*(a[0] for a in arms))
        _,i,ai,wi,_ = arms[0]
        if kind == Q:
            colors = {}
            for k,direction in enumerate([a[0] for a in arms] + [universe-s]):
                for j in direction:
                    colors.update(dict.fromkeys(parts[j],k))
            bans.append(tuple(colors[x] for x in names))
            z = sum(a[2] for a in arms)
            return s,i,z,wi*(1+ai)/(1+z),kind
        z = math.prod((a[2]-1)/(a[2]+1) for a in arms)
        return s,i,(1+z)/(1-z),wi,kind

    def visit(s):
        nonlocal joins
        if len(s)==1:
            i = min(s)
            return s,i,odds[i],F(1),None
        children = [t for t in splits if t<s and not any(t<z<s for z in splits)]
        arms = [visit(t) for t in children]
        other = min(universe-s)
        kinds = {P:[],Q:[]}
        score = {}
        for arm in arms:
            t,i,a,w0,bottom = arm
            j = min(s-t)
            score[i] = val(data,i,j)*val(data,i,other)/(val(data,j,other)*w0*w0)
            kind = (Q if score[i]<1 else P) if bottom is None else (Q if bottom == P else P)
            kinds[kind].append(arm)
        if not kinds[P] or not kinds[Q]:
            return reduce_site(P if kinds[P] else Q, arms)
        joins += 1
        _,i,a,_,_ = kinds[Q][0]
        c = (1+a)**2/(4*score[i])
        total = sum(arm[2] for arm in kinds[Q])
        assert total <= c
        inside,outside = (Q,P) if total == c else (P,Q)
        assert len(kinds[inside])>=2
        return reduce_site(outside,kinds[outside]+[reduce_site(inside,kinds[inside])])

    visit(universe - {0})
    return bans,joins


def alternating(shape, parent=0):
    _,kind,_,children = shape
    return kind != T and (kind != C or parent+len(children)<=1) and all(alternating(c,1) for c in children)


def trial(t):
    # Separate oracle. Do not pass the tree, its roles, counts or divisions to read().
    sizes,types,graph = expand(t)
    data,_ = on_tree(sizes,types,graph)
    sites = [a for a,s in enumerate(sizes) for _ in range(s)]
    pairs = {(i,j):tuple(F(*v) for v in val(data,sites[i],sites[j])[:2])
             for i,j in combinations(range(t[0]),2)}
    predicted,merged = read(t[0],pairs)
    actual = blocks(t)
    for triple in combinations(range(t[0]),3):
        assert refusal(predicted,*triple) == refusal(actual,*triple), (t,triple,predicted,actual)
    return merged


def test(limit):
    counts = Counter()
    for n in range(2,limit+1,2):
        for t in all_shapes(n):
            if alternating(t):
                counts["shapes"] += 1
                counts["triples"] += math.comb(n,3)
                counts["restored"] += trial(t)
        counts["through"] = n
    # Balanced two-letter branches. Central parity has incident odds 3,5,7.
    if limit >= 14:
        arm = (2,P,2,())
        tree = (30,P,0,tuple((2*m,Q,0,(arm,)*m) for m in (3,5,7)))
        assert trial(tree)==1
        counts.update(tied_names=30,tied_triples=math.comb(30,3),tied_restored=1)
    # Numeric cancellation of three local ratios on P-Q-P-Q. No reachability premise.
    p = lambda a,b: F(1+a*b,a+b)
    a = p(39,41)
    b = p(4,2)
    c = p(a+1,4)
    ratios = ((2+b)/(1+a), (2+a)/(1+b), 3/(1+c))
    assert ratios == (F(1,6),F(44,5),F(15,22)) and math.prod(ratios)==1
    return dict(counts, ratios=list(map(str,ratios)))


if __name__=="__main__":
    print(json.dumps(test(int(sys.argv[1])), sort_keys=True))
