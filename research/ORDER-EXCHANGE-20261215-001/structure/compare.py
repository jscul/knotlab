"""Match complete weak orders and exact disagreement fractions on reduced components."""

import argparse
from collections import Counter
from functools import lru_cache
from itertools import combinations, islice
import json
from math import comb
from pathlib import Path
from resource import getrusage, RUSAGE_SELF
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parents[2]
BOUND = ROOT/'OLD-MEETS-NEW-20261212-001'/'bound'
sys.path.insert(0,str(BOUND))
from normalized import all_shapes, expand
from trees import on_tree


@lru_cache(maxsize=80)
def measurement(shape):
    sizes, kinds, links = expand(shape)
    values, mass = on_tree(sizes, kinds, links)
    def as_count(d):
        q, r = divmod(mass*d[0],d[1])
        assert not r
        return q
    losses = sorted({v[0] for v in values.values()}, key=as_count)
    order = {v:r for r,v in enumerate(losses)}
    labels = {ij:(order[x[0]], *x[1]) for ij,x in values.items()}
    hist = Counter()
    for (i,j),label in labels.items():
        hist[label] += comb(sizes[i],2) if i == j else sizes[i]*sizes[j]
    assert sum(hist.values()) == comb(shape[0],2)
    return sizes,labels,mass,tuple(losses),tuple(sorted(hist.items()))


def full(sizes, labels):
    sites = [g for g,s in enumerate(sizes) for _ in range(s)]
    return tuple(tuple(None if i == j else labels[min(a,b),max(a,b)]
                       for j,b in enumerate(sites)) for i,a in enumerate(sites))


def quotient(matrix):
    """Collapse actual transposition symmetries of the observed matrix, without a zero test."""
    groups = []
    n = len(matrix)
    for i in range(n):
        for g in groups:
            j = g[0]
            if all(matrix[i][k] == matrix[j][k] for k in range(n) if k not in (i,j)):
                g.append(i)
                break
        else:
            groups.append([i])
    table = tuple(tuple((matrix[g[0]][h[-1]] if g is not h or len(g)>1 else (-1,0,0))
                        for h in groups) for g in groups)
    bases = [(len(g),table[i][i]) for i,g in enumerate(groups)]
    keys = [(bases[i],tuple(sorted((b,table[i][j]) for j,b in enumerate(bases) if i != j)))
            for i in range(len(groups))]
    return groups,table,keys


def matching(lhs,rhs):
    ga,a,ka = quotient(lhs)
    gb,b,kb = quotient(rhs)
    if sorted(ka) != sorted(kb):
        return None
    options = [[j for j,k in enumerate(kb) if k == key] for key in ka]
    order = sorted(range(len(ga)), key=lambda i:len(options[i]))
    assigned = {}
    def visit(step,used):
        if step == len(order):
            out = [None]*len(lhs)
            for i,j in assigned.items():
                for x,y in zip(ga[i],gb[j],strict=True):
                    out[x] = y
            assert all(lhs[i][j] == rhs[out[i]][out[j]] for i,j in combinations(range(len(lhs)),2))
            return out
        i = order[step]
        for j in options[i]:
            if j not in used and all(a[i][u] == b[j][v] for u,v in assigned.items()):
                assigned[i] = j
                result = visit(step+1, used|{j})
                if result is not None:
                    return result
                del assigned[i]
        return None
    return visit(0,set())


def controls():
    # Identical multiplicities and vertex rows. Complete comparison still rejects.
    def graph(red):
        return tuple(tuple(None if i==j else (int(tuple(sorted((i,j))) in red),1,2)
                           for j in range(6)) for i in range(6))
    cycle = {tuple(sorted((i,(i+1)%6))) for i in range(6)}
    triangles = set(combinations(range(3),2)) | set(combinations(range(3,6),2))
    assert matching(graph(cycle),graph(triangles)) is None
    assert matching(graph(cycle), graph(cycle))
    # A relabeling with positive lowest loss and one with zero have the same weak order.
    d1 = [(3,8),(7,16)]
    d2 = [(0,1),(1,3)]
    assert d1 != d2
    colored = graph(cycle)
    def rerank(losses):
        values = [[None if z is None else losses[z[0]] for z in row] for row in colored]
        keys = sorted(losses,key=lambda x:x[0]/x[1])
        return tuple(tuple(None if z is None else (keys.index(z),1,2) for z in row) for row in values)
    assert matching(rerank(d1),rerank(d2))


def run(n, limit, stop):
    buckets = {}
    counts = Counter()
    witnesses = []
    samples = all_shapes(n)
    if limit:
        samples = islice(samples,limit)
    for shape in samples:
        sizes,labels,mass,losses,hist = measurement(shape)
        counts['descriptions'] += 1
        bucket = buckets.setdefault(hash(hist),[])
        for old in bucket:
            s2,l2,m2,ds,h2 = measurement(old)
            if h2 != hist:
                continue
            counts['equal_histogram_pairs'] += 1
            f = matching(full(s2,l2),full(sizes,labels))
            if f is None:
                continue
            counts['indexed_matches'] += 1
            counts['equal_mass_matches'] += mass == m2
            counts['different_exact_losses'] += losses != ds
            counts['equal_mass_different_losses'] += losses != ds and mass == m2
            if len(witnesses) < 15 and losses != ds:
                witnesses.append({'left':old,'right':shape,'map':f,'mass':[m2,mass],
                                  'ordered_loss_levels':[ds,losses]})
            if stop and mass == m2 and losses != ds:
                return counts,witnesses,False
        bucket.append(shape)
    return counts,witnesses,not limit


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('first',type=int)
    parser.add_argument('last',type=int)
    parser.add_argument('--limit',type=int)
    parser.add_argument('--stop-at-equal-mass',action='store_true')
    args = parser.parse_args()
    controls()
    for n in range(args.first,args.last+1,2):
        t = perf_counter()
        counts,witnesses,complete = run(n,args.limit,args.stop_at_equal_mass)
        print(json.dumps({'size':n,'counts':dict(counts),'complete':complete,'witnesses':witnesses,
                          'seconds':perf_counter()-t,'max_rss_KiB':getrusage(RUSAGE_SELF).ru_maxrss}),
              flush=True)
        if not complete and args.stop_at_equal_mass:
            break
