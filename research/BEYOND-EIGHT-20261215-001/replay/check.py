#!/usr/bin/env python3
"""Literal O_r joins and an independent S,I-only grouping replay."""

import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
import json
from math import comb, prod
import sys
from time import perf_counter


class Projection:
    def __init__(self,r):
        self.r = r
        self.groups = [tuple(range(1,r+1))]
        self.H = {(w,) for w in range(2,r,2)}
        self.tape = []
        self.fresh_requirements = tuple(
            sum(1 << (2*a+b) for a,b in product(range(2),repeat=2)
                if self.allows(w+a+b))
            for w in range(r-1)
        )

    def allows(self,weight):
        return weight in (0,self.r) or weight % 2 == 1

    def pay(self,pair):
        a,b = pair
        where = self.role
        i,j = where[a],where[b]
        short = [tuple(x for x in group if x not in pair) for group in self.groups]
        caps = tuple(map(len,short))
        sections = {}
        for old in self.H:
            for first,second in product(range(2),repeat=2):
                row = list(old)
                row[i] -= first
                row[j] -= second
                if 0 <= row[i] <= caps[i] and 0 <= row[j] <= caps[j]:
                    key = tuple(row)
                    sections[key] = sections.get(key,0) | 1 << (2*first+second)
        self.H = {row+(w,) for row,mask in sections.items()
                  for w,needed in enumerate(self.fresh_requirements) if needed & mask == needed}
        assert self.H, pair
        assert len({sum(row)%2 for row in self.H}) == 1
        start = self.r+1+len(self.tape)*(self.r-2)
        self.groups = short+[tuple(range(start,start+self.r-2))]
        self.tape.append(pair)

    @property
    def role(self):
        return {name:i for i,group in enumerate(self.groups) for name in group}

    @property
    def sizes(self):
        return tuple(map(len,self.groups))


class Questions:
    def __init__(self,projection):
        self.role = projection.role
        self.sizes = projection.sizes
        stride = 1
        strides = []
        for cap in self.sizes:
            strides.append(stride)
            stride *= cap+1
        self.strides = tuple(strides)
        self.total = stride
        packed = bytearray((stride+7)//8)
        for row in projection.H:
            i = sum(w*s for w,s in zip(row,strides))
            packed[i//8] |= 1 << (i%8)
        self.words = int.from_bytes(packed,'little')
        self.all_ones = (1 << stride)-1

    @lru_cache(maxsize=128)
    def exterior_mask(self,roles):
        mask = self.all_ones
        for i,m in Counter(roles).items():
            stride = self.strides[i]
            period = stride*(self.sizes[i]+1)
            upper = stride*(self.sizes[i]+1-m)
            mask &= (self.all_ones//((1 << period)-1))*((1 << upper)-1)
        return mask

    @lru_cache(maxsize=64)
    def shifted(self,offset):
        return self.words >> offset

    @lru_cache(maxsize=None)
    def query(self,roles,p,q):
        """Check some fixed exterior and some base filling of the marked names."""
        offsets = tuple(sum(self.strides[g] for i,g in enumerate(roles) if b & (1 << i))
                        for b in range(1 << len(roles)))
        mask = self.exterior_mask(roles)
        for base in range(len(offsets)):
            witness = mask & self.shifted(offsets[base]) & self.shifted(offsets[base ^ p])
            if q:
                witness &= self.shifted(offsets[base ^ q]) & ~self.shifted(offsets[base ^ p ^ q])
            if witness:
                return True
        return False

    def S(self,pair):
        a,b = sorted(pair)
        return self.query((self.role[a],self.role[b]),3,0)

    def I(self,first,second):
        involved = tuple(sorted(set(first)|set(second)))
        roles = tuple(self.role[n] for n in involved)
        p,q = sorted(sum(1 << involved.index(x) for x in pair) for pair in (first,second))
        return self.query(roles,p,q)


def components(names,test):
    groups = {a:{a} for a in names}
    for a,b in combinations(names,2):
        if groups[a] is not groups[b] and test(a,b):
            groups[a].update(groups[b])
            for x in groups[b]:
                groups[x] = groups[a]
    return sorted({tuple(sorted(g)) for g in groups.values()})


def decode(names,questions):
    """Use only S and I for all grouping and types, with one chosen reference."""
    parts = components(names,lambda a,b:questions.S((a,b)))
    sites = []
    for part in parts:
        assert all(questions.S((a,b)) for a,b in combinations(part,2))
        reference = part[0]

        def visit(desc):
            if len(desc) == 1:
                return

            def linked(i,j):
                for k in desc:
                    if k in (i,j):
                        continue
                    if (not questions.I((i,j),(k,reference))
                        and questions.I((i,k),(j,reference))
                        and questions.I((i,reference),(j,k))):
                        return True
                return False

            children = components(desc,linked)
            assert len(children) >= 2, desc
            directions = [tuple(sorted(set(part)-set(desc))),*children]
            a,b = children[0][0],children[1][0]
            if not questions.I((a,reference),(b,reference)):
                kind = 'P'
            elif any(len(branch)%2 for branch in directions):
                kind = 'C'
            elif len(children) >= 3 and questions.I((a,b),(children[2][0],reference)):
                kind = f'T{len(directions)}'
            else:
                kind = 'Q'
            sites.append((kind,tuple(sorted(directions))))
            for child in children:
                visit(child)
        if len(part) > 2:
            visit(part[1:])
    return parts,sorted(sites)


def predicted_sites(case,r,ids):
    mixed = ids if case != 'within' or r == 6 else ids[1:]
    full = set().union(*map(set,ids))
    out = []
    for group in mixed:
        kind = 'P' if case == 'within' and group == ids[0] else 'C'
        dirs = [(name,) for name in group]+[tuple(sorted(full-set(group)))]
        out.append((kind,tuple(sorted(dirs))))
    if case == 'exhausted':
        out.append((f'T{r//2}',tuple(sorted(ids))))
    elif case == 'cross':
        out.append(('P',tuple(sorted(ids))))
    elif r == 6:
        out.append(('Q',tuple(sorted(ids))))
    else:
        out.append(('C',tuple(sorted([(name,) for name in ids[0]]+ids[1:]))))
    return sorted(out)


def check_missing(case,projection):
    axes = tuple(i for i,s in enumerate(projection.sizes) if s)
    sizes = tuple(projection.sizes[i] for i in axes)
    reduced = {tuple(row[i] for i in axes) for row in projection.H}

    def mixed(w,i):
        return 0 < w[i] < sizes[i]

    def expected(w):
        if case == 'exhausted':
            y = sum(1-w[i]%2 for i in range(len(w)))
            return y>0 and y%2==0 and all(mixed(w,i) for i in range(len(w)))
        if case == 'cross':
            return sum(w)%2==0 and all(mixed(w,i) for i in range(3))
        return sum(w)%2==0 and mixed(w,1) and mixed(w,2) and (mixed(w,0) or w[2]%2==0)

    assert all(map(expected,reduced))
    assert sum(expected(w) for w in product(*(range(s+1) for s in sizes))) == len(reduced)
    return len(reduced)


def numeric(projection,a,b,mass):
    roles = projection.role
    i,j = roles[a],roles[b]
    size = projection.sizes
    ways = [tuple(comb(n,w) for w in range(n+1)) for n in size]
    support = Counter()
    for row in projection.H:
        base = prod(ways[k][w] for k,w in enumerate(row) if k not in (i,j))
        if i==j:
            if 0 < row[i] < size[i]:
                support['unequal'] += 2*base*comb(size[i]-2,row[i]-1)
            continue
        for x,y in ((0,1),(1,0)):
            wi,wj = row[i]-x,row[j]-y
            if 0 <= wi < size[i] and 0 <= wj < size[j]:
                count = base*comb(size[i]-1,wi)*comb(size[j]-1,wj)
                support['unequal'] += count
                flipped = list(row)
                flipped[i] += y-x
                flipped[j] += x-y
                if tuple(flipped) not in projection.H:
                    support['loss'] += count
    return dict(pair=(a,b),d=str(Fraction(support['loss'],mass)),loss=support['loss'],
                C=(1 << (sum(size)-1))-support['unequal'])


def test(r,case):
    projection = Projection(r)
    steps = {'within':[(1,2),(3,4)],'cross':[(1,2),(3,r+1)],
             'exhausted':[(a,a+1) for a in range(1,r,2)]}[case]
    for pair in steps:
        projection.pay(pair)
    weight_rows = check_missing(case,projection)
    m = sum(prod(comb(n,w) for n,w in zip(projection.sizes,row)) for row in projection.H)
    ids = [g for g in projection.groups if g]
    q = Questions(projection)
    names = sorted(projection.role)
    partitions,sites = decode(names,q)
    assert partitions == [tuple(names)] and sites == predicted_sites(case,r,ids)
    arithmetic = [numeric(projection,*ids[0][:2],m),numeric(projection,ids[0][0],ids[1][0],m)]
    summary = dict(arity=r,case=case,steps=steps,N=len(names),weight_rows=weight_rows,missing=m,
                   S_true=comb(len(names),2),groups=ids,sites=sites,numerical=arithmetic)
    if case=='exhausted':
        reps = [g[0] for g in ids]
        n3,n4 = 0,0
        for triple in combinations(reps,3):
            for c in triple:
                a,b = (t for t in triple if t != c)
                assert q.I((a,c),(b,c)), triple
                n3 += 1
        for a,b,c,d in combinations(reps,4):
            assert q.I((a,b),(c,d)) and q.I((a,c),(b,d)) and q.I((a,d),(b,c)), (a,b,c,d)
            n4 += 3
        even,odd = (1 << (r-3))-2, 1 << (r-3)
        assert m == ((even+odd)**(r//2)+(odd-even)**(r//2))//2-odd**(r//2)
        assert arithmetic[0]['d']=='0' and arithmetic[1]['C']==(1 << (len(names)-1))-m//2
        summary.update(overlap_I_across_three=n3,disjoint_I_across_four=n4)
    else:
        a,b = ids[0][:2]
        c,d = (ids[1][0],ids[2][0]) if case=='cross' or r==6 else ids[1][:2]
        across = ids[0][0],ids[1][0],ids[2][0]
        branch = ids[0][0],ids[0][1],ids[1][0]
        overlap = []
        for (x,y,z),wanted in ((across,case=='within'),(branch,case=='cross' or r==10)):
            observed = q.I((x,z),(y,z))
            assert observed == wanted
            overlap.append(((x,y,z),observed))
        quartet = tuple(q.I(p,q0) for p,q0 in (((a,b),(c,d)),((a,c),(b,d)),((a,d),(b,c))))
        assert quartet == (False,True,True)
        summary.update(overlap_I_samples=overlap,quartet_I_sample=((a,b,c,d),quartet))
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('case',nargs='?',default='all',
                        choices=['all','six-ten','6w','6c','10w','10c','10e','12e'])
    args = parser.parse_args()
    cases = {'6w':(6,'within'),'6c':(6,'cross'),'10w':(10,'within'),'10c':(10,'cross'),
             '10e':(10,'exhausted'),'12e':(12,'exhausted')}
    chosen = cases if args.case=='all' else [c for c in cases if c!='12e'] if args.case=='six-ten' else [args.case]
    start = perf_counter()
    for key in chosen:
        result = test(*cases[key])
        print(json.dumps(result),flush=True)
        Questions.query.cache_clear()
        Questions.shifted.cache_clear()
        Questions.exterior_mask.cache_clear()
    print(f'seconds {perf_counter()-start:.4f}',file=sys.stderr)


if __name__ == '__main__':
    main()
