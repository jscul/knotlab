#!/usr/bin/env python3
"""Named physical replay and two-letter counts from the incidence equations."""

import argparse
from collections import Counter, defaultdict, deque
from fractions import Fraction
from functools import cached_property
from itertools import combinations_with_replacement
import json
from math import comb, prod
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
sys.path.insert(0, str(RESEARCH/'TWO-COUNTS-20261212-001'/'tree'))
sys.path.insert(0, str(HERE.parent/'arms'))
from trees import I, ONE, SEED, adj, birth, local, multiply
from recipe import build, present, terminal_names


def ordered(a,b):
    return (a,b) if a <= b else (b,a)


class Physical:
    """Full incidence tree and its independent factors after fixing actual links."""

    def __init__(self,state):
        self.state = state
        self.graph = adj(state)
        self.counts = state[0] + (0,)*len(state[1])
        self.real = len(state[0])
        self.arity = tuple(len(neighbors)+self.counts[i] for i,neighbors in enumerate(self.graph))
        self.full = self.messages(self.graph,{})[0]

    def ports(self,v,neighbors,blocked,known,fixed):
        side = [ONE]*self.counts[v]
        side.extend(known[w,v] for w in neighbors if w not in blocked)
        side.extend(fixed[v,w] for w in self.graph[v] if (v,w) in fixed)
        return side

    def messages(self, graph, fixed):
        done = {}
        components = []
        parents = {}
        for root in range(len(graph)):
            if root in parents:
                continue
            parents[root] = None
            component = [root]
            for v in component:
                for w in graph[v]:
                    if w not in parents:
                        parents[w] = v
                        component.append(w)
            components.append(tuple(component))

            def count(v,w):
                sides = self.ports(v,graph[v],{w},done,fixed)
                p = sum(bit for _,_,bit in sides)%2
                done[v,w] = local(v < self.real,self.arity[v],tuple(sorted(sides)),(p,))
            for v in reversed(component[1:]):
                count(v,parents[v])
            for v in component[1:]:
                count(parents[v],v)
        return done,components

    def scalar(self,v,graph,known,fixed):
        sides = self.ports(v,graph[v],set(),known,fixed)
        even,odd = 1,0
        for a,b,_ in sides:
            even,odd = even*a+odd*b,even*b+odd*a
        if v >= self.real:
            return odd if (self.arity[v]-1)%2 else even
        forbidden_zero = prod(a for a,_,_ in sides)
        forbidden_other = prod(b if bit else a for a,b,bit in sides) if any(p for _,_,p in sides) else 0
        return even-forbidden_zero-forbidden_other

    @cached_property
    def fixed(self):
        cuts = {}
        for (v,w),(a,b,bit) in self.full.items():
            if v >= w:
                continue
            x,y,other = self.full[w,v]
            zero,one = a*x,b*y
            assert zero or one
            if zero == 0 or one == 0:
                assert bit == other == 0
                cuts[v,w] = cuts[w,v] = (bool(zero),bool(one),0)
        return cuts

    @cached_property
    def reduced(self):
        graph = [[w for w in g if (v,w) not in self.fixed] for v,g in enumerate(self.graph)]
        known,components = self.messages(graph,self.fixed)
        return graph,known,components

    @cached_property
    def mass(self):
        return self.scalar(0,self.graph,self.full,{})

    @cached_property
    def where(self):
        return {v:i for i,part in enumerate(self.reduced[2]) for v in part}

    @cached_property
    def part_sizes(self):
        return tuple(sum(self.counts[v] for v in part) for part in self.reduced[2])

    @cached_property
    def part_masses(self):
        graph,known,components = self.reduced
        masses = tuple(self.scalar(part[0],graph,known,self.fixed) for part in components)
        assert all(m > 0 for m in masses)
        assert all(m == 1 for m,s in zip(masses,self.part_sizes) if s == 0)
        assert prod(masses) == self.mass
        return masses

    def path(self,i,j,graph):
        arrived = {i:None}
        queue = deque([i])
        while queue:
            x = queue.popleft()
            if x == j:
                break
            for y in graph[x]:
                if y not in arrived:
                    arrived[y] = x
                    queue.append(y)
        assert j in arrived
        walk = []
        v = j
        while v is not None:
            walk.append(v)
            v = arrived[v]
        return walk[::-1]

    def pair(self,i,j,within=False):
        if within:
            graph,known,_ = self.reduced
            fixed = self.fixed
        else:
            graph,known,fixed = self.graph,self.full,{}
        walk = self.path(i,j,graph)
        ordinary = joint = I
        for k,v in enumerate(walk):
            a = walk[k-1] if k else None
            b = walk[k+1] if k+1 < len(walk) else None
            sides = self.ports(v,graph[v],{a,b},known,fixed)
            for endpoint in (a,b):
                if endpoint is None:
                    sides.remove(ONE)
            flags = tuple(known[w,v][2] if w is not None else 1 for w in (a,b))
            o,t = local(v < self.real,self.arity[v],tuple(sorted(sides)),flags)
            ordinary = multiply(ordinary,o)
            joint = multiply(joint,t)
        P,Q,q,p = ordinary
        E,O,o,e = joint
        assert (P,Q,E,O) == (p,q,e,o)
        return 2*(P+Q),2*Q,2*(Q-O),bool(E+O)

    def factor_code(self,part_index):
        """Typed incidence factor after substituting the fixed bits."""
        graph,_,parts = self.reduced
        part = parts[part_index]
        degrees = {v:len(graph[v]) for v in part}
        ends = [v for v in part if degrees[v] <= 1]
        remaining = len(part)
        while remaining > 2:
            rest = []
            remaining -= len(ends)
            for v in ends:
                for w in graph[v]:
                    degrees[w] -= 1
                    if degrees[w] == 1:
                        rest.append(w)
            ends = rest

        def rooted(v,p):
            zeros = sum(self.fixed[v,w][0] for w in self.graph[v] if (v,w) in self.fixed)
            ones = sum(self.fixed[v,w][1] for w in self.graph[v] if (v,w) in self.fixed)
            color = (int(v < self.real),self.counts[v],zeros,ones)
            return color,tuple(sorted(rooted(w,v) for w in graph[v] if w != p))
        if len(ends) == 1:
            return 0,rooted(ends[0],None)
        a,b = ends
        return 1,tuple(sorted((rooted(a,b),rooted(b,a))))


def original(cases,prefix=None):
    state = SEED
    roles = {p:0 for p in range(1,9)}
    pairs = cases['pairs'] if prefix is None else cases['pairs'][:prefix]
    for step,(a,b) in enumerate(pairs):
        assert a != b
        i,j = ordered(roles[a],roles[b])
        parent = Physical(state)
        mass,_,loss,offered = parent.pair(i,j)
        assert mass and offered and 2*loss < mass, (step+1,a,b)
        del roles[a]
        del roles[b]
        roles.update({new:step+1 for new in range(9+6*step,15+6*step)})
        state = birth(state,i,j)
    leaf = Physical(state)
    assert len(roles) == 8+4*len(pairs) and sum(leaf.counts) == len(roles)
    return leaf,roles


def arm(a,b):
    assert tuple(map(len,a['mixed'])) == tuple(map(len,b['mixed']))
    yield from zip(a['free'],b['free'],strict=True)
    for xs,ys in zip(a['mixed'],b['mixed'],strict=True):
        yield from zip(xs,ys,strict=True)


def correspondence(a,b):
    ga,gb = a['groups'],b['groups']
    mapping = {}
    for left,right in zip(ga['high'],gb['high'],strict=True):
        mapping.update(arm(left,right))
    for side,other in [('left','right'),('right','left')]:
        mapping.update(arm(ga[side]['balanced'],gb[other]['balanced']))
        mapping.update(zip(terminal_names(ga[side]['terminal']),terminal_names(gb[side]['terminal']),strict=True))

    def channels(history):
        buckets = defaultdict(list)
        for item in history['spectators']:
            key = item['parity'],len(item['free']),tuple(map(len,item['mixed']))
            buckets[key].append(item)
        return buckets
    ax,bx = channels(a),channels(b)
    assert ax.keys() == bx.keys()
    for k in ax:
        for left,right in zip(ax[k],bx[k],strict=True):
            mapping.update(arm(left,right))
    return mapping


def compare(a,b,roles_a,roles_b,mapping):
    assert set(mapping) == set(roles_a) and set(mapping.values()) == set(roles_b)
    grouped = defaultdict(lambda: defaultdict(list))
    factors = {}
    for x,y in mapping.items():
        i,j = roles_a[x],roles_b[y]
        left,right = a.where[i],b.where[j]
        assert factors.setdefault(left,right) == right
        grouped[left][i,j].append((x,y))
    assert len(set(factors.values())) == len(factors)
    assert sum(s > 0 for s in a.part_sizes) == len(factors) == sum(s > 0 for s in b.part_sizes)
    a_masses,b_masses = a.part_masses,b.part_masses
    assert a.mass == b.mass
    order = {Fraction(1,2):Fraction(1,2)}
    pairs = types = 0
    changed = None
    for left,cells in grouped.items():
        right = factors[left]
        assert a.part_sizes[left] == b.part_sizes[right]
        assert a_masses[left] == b_masses[right]
        seats = tuple(cells)
        labels = tuple(cells.values())
        for c,d in combinations_with_replacement(range(len(seats)),2):
            count = comb(len(labels[c]),2) if c == d else len(labels[c])*len(labels[d])
            if not count:
                continue
            i,j = seats[c]
            k,l = seats[d]
            m,u,h,ok = a.pair(i,k,within=True)
            n,v,g,yes = b.pair(j,l,within=True)
            assert m == n == a_masses[left] and ok and yes
            assert 2*h < m and 2*g < n
            assert u == v
            x,y = Fraction(h,m),Fraction(g,n)
            assert order.setdefault(x,y) == y
            if x != y and changed is None:
                changed = dict(pairs=[labels[c][0],labels[d][int(c==d)]],loss=[str(x),str(y)])
            pairs += count
            types += 1
    assert pairs == sum(comb(s,2) for s in a.part_sizes)
    levels = sorted(order)
    assert all(order[x] < order[y] for x,y in zip(levels,levels[1:]))
    population = len(roles_a)
    return dict(N=population,part_multiplicities=sorted(Counter(s for s in a.part_sizes if s).items()),
                legal_pairs=pairs,refused_pairs=comb(population,2)-pairs,
                within_factor_pair_types=types,order_levels=len(levels),
                loss_witness=changed,missing_mass=str(a.mass),
                loss_correspondence=[(str(x),str(order[x])) for x in levels])


def factor_payments(parent,index,limit=None):
    """Count first pairs by the size of their new acting part."""
    labels = [i for i in parent.reduced[2][index] if parent.counts[i]]
    transition = Counter()
    representatives = 0
    for i,j in combinations_with_replacement(labels,2):
        n,m = parent.counts[i],parent.counts[j]
        count = comb(n,2) if i == j else n*m
        if not count:
            continue
        child = Physical(birth(parent.state,*ordered(i,j)))
        size = child.part_sizes[child.where[parent.real]]
        assert size >= 6
        transition[size] += count
        representatives += 1
        if limit is not None and representatives >= limit:
            break
    if limit is None:
        assert sum(transition.values()) == comb(parent.part_sizes[index],2)
    return transition,representatives


def price(parent,cache):
    N = sum(parent.counts)
    by_size = defaultdict(Fraction)
    records = []
    measured_pairs = 0
    types = defaultdict(list)
    for factor,size in enumerate(parent.part_sizes):
        if size:
            types[parent.factor_code(factor)].append(factor)
    for code,parts in types.items():
        s = parent.part_sizes[parts[0]]
        assert all(parent.part_sizes[p] == s for p in parts)
        if code not in cache:
            hist,representatives = factor_payments(parent,parts[0])
            cache[code] = hist
            measured_pairs += representatives
        hist = cache[code]
        for k,num in hist.items():
            by_size[k] += len(parts)*Fraction(s*num,N*comb(s,2))
        d = sum(Fraction(30*num,(N+4)*(k-1)*comb(s,2)) for k,num in hist.items())
        records.append(dict(size=s,copies=len(parts),first_pair_counts=sorted(hist.items()),
                            conditional_part_probability=str(d)))
    assert sum(by_size.values()) == 1
    d = sum(30*w/((N+4)*(s-1)) for s,w in by_size.items())
    return dict(P_D=str(d),histogram=[(s,str(w)) for s,w in sorted(by_size.items())],
                types=sorted(records,key=lambda r:r['size']),measured_pairs=measured_pairs)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot',type=int)
    parser.add_argument('--high',type=int,nargs=2,default=(10,10))
    parser.add_argument('--price',action='store_true')
    parser.add_argument('--price-pilot',type=int)
    args = parser.parse_args()
    tt = ('T',)+(('T',6,6,6),)*3
    alpha = build(3,5,'loose',tt,args.high,True)
    beta = build(5,3,'loose',tt,args.high,True)
    assert alpha['rank'] == beta['rank']
    before = perf_counter()
    a,x = original(alpha,args.pilot)
    b,y = original(beta,args.pilot)
    if args.pilot is not None:
        print(json.dumps(dict(pilot=args.pilot,left=len(x),right=len(y),
                              part_lengths=sorted(s for s in a.part_sizes if s))))
    else:
        f = correspondence(alpha,beta)
        if tuple(args.high) == (10,10):
            receipt = json.loads((HERE.parent/'arms'/'histories.json').read_text())
            assert [alpha['pairs'],beta['pairs']] == [receipt['A']['pairs'],receipt['B']['pairs']]
            assert f == {int(k):v for k,v in receipt['correspondence'].items()}
        evidence = dict(rank=alpha['rank'],**compare(a,b,x,y,f))
        if args.price_pilot is not None:
            largest = a.part_sizes.index(max(a.part_sizes))
            tick = perf_counter()
            hist,checks = factor_payments(a,largest,args.price_pilot)
            evidence['price_pilot'] = dict(types=checks,histogram=sorted(hist.items()),
                                            elapsed_seconds=perf_counter()-tick)
        elif args.price:
            cache = {}
            left,right = price(a,cache),price(b,cache)
            evidence['price'] = [left,right]
            evidence['D_left_minus_right'] = str(Fraction(left['P_D'])-Fraction(right['P_D']))
        print(json.dumps(evidence),flush=True)
    print(f'seconds {perf_counter()-before:.4f}',file=sys.stderr)


if __name__ == '__main__':
    main()
