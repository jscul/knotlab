#!/usr/bin/env python3
"""Price a rank-nine collision by direct hidden incidence fillings."""

from collections import Counter, defaultdict, deque
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product
from math import comb, prod
from pathlib import Path
import argparse
import json


class HiddenRead:
    def __init__(self, state):
        self.live,self.blocks = state
        self.graph = [[] for _ in range(len(self.live)+len(self.blocks))]
        for q, block in enumerate(self.blocks,len(self.live)):
            for i in block:
                self.graph[i].append(q)
                self.graph[q].append(i)
        self.complement = tuple(
            sum((self.branch_size(v,i)%2) << a for a,v in enumerate(self.graph[i]))
            for i in range(len(self.live))
        )
        directions = [(tuple(block), tuple(w for w in range(1 << len(block))
                                          if w.bit_count()%2 == (len(block)-1)%2))
                      for block in self.blocks]
        fillings = []
        for assignment in product(*(rows for _,rows in directions)):
            values = [0]*len(self.live)
            for j,(bs,(ports,_)) in enumerate(zip(assignment,directions),len(self.live)):
                for k,i in enumerate(ports):
                    values[i] |= ((bs >> k) & 1) << self.graph[i].index(j)
            fillings.append(tuple(values))
        self.fillings = tuple(fillings)

    def branch_size(self, start, avoid):
        stack = [(start,avoid)]
        total = 0
        while stack:
            v,p = stack.pop()
            if v < len(self.live):
                total += self.live[v]
            stack.extend((u,v) for u in self.graph[v] if u != p)
        return total

    @lru_cache(maxsize=None)
    def local_path(self, i, j):
        flips = [0]*len(self.live)
        parents = {i:None}
        todo = deque([i])
        while todo:
            h = todo.popleft()
            if h == j:
                break
            for u in self.graph[h]:
                if u not in parents:
                    parents[u] = h
                    todo.append(u)
        while j != i:
            h = parents[j]
            if j < len(self.live):
                flips[j] ^= 1 << self.graph[j].index(h)
            if h < len(self.live):
                flips[h] ^= 1 << self.graph[h].index(j)
            j = h
        return tuple(flips)

    @lru_cache(maxsize=None)
    def local_table(self, i, conditions, on, off):
        full = (1 << self.live[i])-1

        def missing_here(b,w):
            return (b.bit_count()+w.bit_count())%2 == 0 and (
                (b,w) != (0,0) and (b,w) != (self.complement[i],full)
            )

        return tuple(sum(
            (on & w) == on and (off & w) == 0 and
            all(missing_here(b ^ db,w ^ dw) for db,dw in conditions)
            for w in range(full+1)
        ) for b in range(1 << len(self.graph[i])))

    def query(self, paired_flips=(), ones=(), zeros=(), count_all=False):
        restrictions = [[(0,0)] for _ in self.live]
        for (i,a),(j,b) in paired_flips:
            sides = self.local_path(i,j)
            for k in range(len(self.live)):
                bits = ((1 << a) if i == k else 0) ^ ((1 << b) if j == k else 0)
                if sides[k] or bits:
                    restrictions[k].append((sides[k],bits))
        tables = [self.local_table(i,tuple(sorted(restrictions[i])),
                                   sum(1 << a for k,a in ones if i == k),
                                   sum(1 << a for k,a in zeros if i == k))
                  for i in range(len(self.live))]
        if count_all:
            return sum(prod(table[b] for table,b in zip(tables,fill)) for fill in self.fillings)
        return any(all(table[b] for table,b in zip(tables,fill)) for fill in self.fillings)

    def values(self, only_first=None):
        rows = {}
        counts = Counter()
        acting = {}
        total_population = sum(self.live)
        tested = 0
        for i,j in combinations_with_replacement(range(len(self.live)),2):
            if not self.live[i] or not self.live[j] or i == j and self.live[i] < 2:
                continue
            if only_first is not None and tested >= only_first:
                break
            tested += 1
            x,y = (i,0),(j,int(i == j))
            # Each of the two ways to disagree is counted by explicitly fixing the chosen bits.
            u = self.query(ones=(x,),zeros=(y,),count_all=True)
            u += self.query(ones=(y,),zeros=(x,),count_all=True)
            rows[i,j] = (1 << (total_population-1))-u
            if not self.query(paired_flips=((x,y),)):
                continue
            children = 6
            for k,size in enumerate(self.live):
                used = {a for r,a in (x,y) if r == k}
                if len(used) < size:
                    z = (k,next(a for a in range(size) if a not in used))
                    if self.query(paired_flips=((x,y),(x,z),(y,z))):
                        children += size-len(used)
            counts[children] += comb(self.live[i],2) if i == j else self.live[i]*self.live[j]
            acting[i,j] = children
        return rows,counts,acting


def openings(tape):
    rows = [tuple(range(1,9))]
    for j,pay in enumerate(tape):
        rows = [tuple(a for a in g if a not in pay) for g in rows]
        rows.append(tuple(range(9+6*j,15+6*j)))
    return tuple(rows)


def all_odds(records):
    computed = {}
    for row in records:
        sides = []
        for tree,tape in zip(row['states'],row['tapes']):
            label = json.dumps(tree)
            if label not in computed:
                hidden = HiddenRead(tree)
                groups = openings(tape)
                assert tuple(map(len,groups)) == tuple(hidden.live)
                raw,_,acts = hidden.values()
                part_degree = Counter()
                menu = Fraction()
                masses = defaultdict(Fraction)
                for i,j in acts:
                    part_degree[i] += hidden.live[j]-int(i == j)
                    if i != j:
                        part_degree[j] += hidden.live[i]
                N = sum(hidden.live)
                for (i,j),after_size in acts.items():
                    num = comb(hidden.live[i],2) if i == j else hidden.live[i]*hidden.live[j]
                    p = (Fraction(1,N*part_degree[i]) + Fraction(1,N*part_degree[j]))*num
                    masses[after_size] += p
                    menu += p
                assert menu == 1
                odds = sum(mass*Fraction(30,(N+4)*(s-1)) for s,mass in masses.items())
                computed[label] = (groups,raw,masses,odds)
            sides.append(computed[label])
        gx,rx,_,_ = sides[0]
        gy,ry,_,_ = sides[1]
        fx = {a:k for k,g in enumerate(gx) for a in g}
        fy = {a:k for k,g in enumerate(gy) for a in g}
        mapping = {int(a):b for a,b in row['correspondence'].items()}
        assert all(rx[tuple(sorted((fx[a],fx[b])))] == ry[tuple(sorted((fy[mapping[a]],fy[mapping[b]])))]
                   for a,b in combinations(mapping,2))
        for (_,_,masses,odds),(want,part_sizes) in zip(sides,row['odds']):
            assert odds == Fraction(want)
            assert masses == {int(size):Fraction(mass) for size,mass in part_sizes.items()}
    print('independent incidence checks of all raw maps and D odds',len(records),'pairs',len(computed),'trees')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--pilot',action='store_true')
    p.add_argument('--all',action='store_true')
    args = p.parse_args()
    path = Path(__file__).with_name('collisions-nine.jsonl')
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    if args.all:
        all_odds([row for row in rows if row.get('collision')])
        return
    row = rows[25]
    assert row['rank'] == 9 and row['equal_sizes'] and row['sizes'] == [[44],[44]]
    x,y = (HiddenRead(state) for state in row['states'])
    raw_x,xh,_ = x.values(3 if args.pilot else None)
    raw_y,yh,_ = y.values(3 if args.pilot else None)
    if args.pilot:
        print('pilot',len(x.fillings),len(y.fillings),len(raw_x),len(raw_y))
        return
    f = row['class_map']
    assert len(raw_x) == len(raw_y) == 55
    assert all(raw_y[tuple(sorted((f[a],f[b])))] == value for (a,b),value in raw_x.items())
    assert tuple(x.live) == tuple(map(len,row['raw_classes'][0]))
    assert tuple(y.live) == tuple(map(len,row['raw_classes'][1]))
    odds = []
    for child_sizes, (_,cert) in zip((xh,yh),row['odds']):
        assert sum(child_sizes.values()) == 946
        assert {str(size): Fraction(num,946) for size,num in child_sizes.items()} == {
            size: Fraction(mass) for size,mass in cert.items()
        }
        odds.append(sum(Fraction(30*num,946*48*(size-1)) for size,num in child_sizes.items()))
    assert list(map(str,odds)) == [x[0] for x in row['odds']]
    print('independent incidence certificates',dict(sorted(xh.items())),dict(sorted(yh.items())),
          'D',list(map(str,odds)))


if __name__ == '__main__':
    main()
