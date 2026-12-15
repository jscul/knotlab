"""Independent finite inverse. Existentially eliminate the actual spent bits."""
import sys
import json
from collections import Counter
from itertools import permutations, combinations, product
from math import prod, comb
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent /
                       'RELATION-GROWTH-20261215-001' / 'distance'))
from openings import physical_projection, pair_classes


def read(groups, sizes, missing):
    # Count unequal missing fillings for fixed members first, never taking a rate.
    flat = [i for i, g in enumerate(groups) for x in g]
    m = len(flat)
    count = {}
    for i, j, many in pair_classes(sizes):
        bins = Counter()
        for w in missing:
            other = prod(comb(s, q) for k, (s, q) in enumerate(zip(sizes, w)) if k not in {i,j})
            bins[w[i], w[j]] += other
        d = 0
        for (x, y), a in bins.items():
            if i == j:
                if 0 < x < sizes[i]:
                    d += 2*a*comb(sizes[i]-2,x-1)
            else:
                for e in (0,1):
                    if 0 <= x-e < sizes[i] and 0 <= y-1+e < sizes[j]:
                        d += a*comb(sizes[i]-1,x-e)*comb(sizes[j]-1,y-1+e)
        count[i,j] = count[j,i] = 2**(m-1) - d

    # Quotient only by transpositions detectable from C itself.
    def same(i,j):
        if i == j:
            return True
        return all(count[i,k] == count[j,k] for k, s in enumerate(sizes)
                   if s > (i == k)+(j == k))
    blocks = []
    for i,s in enumerate(sizes):
        if not s:
            continue
        b = next((g for g in blocks if same(i,g[0])),None)
        if b is None:
            blocks.append([i])
        else:
            b.append(i)
    totals = [sum(sizes[i] for i in b) for b in blocks]
    reduced = Counter(tuple(sum(w[i] for i in b) for b in blocks) for w in missing)
    # Certify *every* permutation inside each C block by checking whole fibres.
    for v,num in reduced.items():
        expected = 1
        for b,q in zip(blocks,v):
            if len(b)>1:
                expected *= sum(sum(a)==q for a in product(*(range(sizes[i]+1) for i in b)))
        assert num == expected, (blocks, v, num, expected)
    def label(i,j):
        if i!=j or len(blocks[i]) > 1:
            return count[blocks[i][0],blocks[j][-1]]
        return count.get((blocks[i][0],blocks[i][0]),-1)
    # All maps of blocks, with labelling chosen by C only.
    small = None
    seen = {}
    for p in permutations(range(len(blocks))):
        t = tuple(totals[i] for i in p)
        if small is not None and t > small[0]:
            continue
        key = t, tuple(label(i,j) for i in p for j in p)
        if small is None or key <= small:
            rel = frozenset(tuple(w[i] for i in p) for w in reduced)
            if key != small:
                seen = {}
                small = key
            seen[tuple(sorted(rel))] = p
    return small, min(seen), len(seen), blocks, seen


def eligible(i,j,sizes,missing):
    if i==j:
        return any(0 < w[i] < sizes[i] or w[:i]+(w[i]+2,)+w[i+1:] in missing for w in missing)
    return any(tuple(a + (k==i)*x + (k==j)*y for k,a in enumerate(w)) in missing
               for w in missing for x,y in product((-1,1),repeat=2))


def check(depth):
    pending = [((),1)]
    out=[]
    for rank in range(depth+1):
        records = {}
        for tape,mult in pending:
            groups, sizes, missing = physical_projection(tape)
            C, rel, num, blocks, maps = read(groups,sizes,missing)
            key = C,rel
            if key in records:
                assert records[key][0] == num
                records[key][1] += mult
            else:
                records[key] = [num,mult,(tape,groups,sizes,missing)]
        pending = []
        for rel,mult,(tape,groups,sizes,missing) in records.values():
            for i,j,cost in pair_classes(sizes):
                if eligible(i,j,sizes,missing):
                    a,b=groups[i][0],groups[j][int(i==j)]
                    pending.append((tape+((a,b),),cost*mult))
        by_table=Counter(k for k, rel in records)
        out.append(dict(rank=rank, tables=len(by_table), relations=len(records),
                        with_extra_permutations=sum(x[0] > 1 for x in records.values()),
                        multiple_relations=[[v[2][0] for (c,rel),v in records.items() if c==k]
                                            for k, num in by_table.items() if num > 1], labelled_histories=sum(x[1] for x in records.values()),
                        next_group_cases=len(pending),next_labelled_histories=sum(c for h,c in pending)))
    return out


if __name__ == '__main__':
    print(json.dumps(check(5),indent=2))
