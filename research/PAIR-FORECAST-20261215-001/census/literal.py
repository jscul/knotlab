#!/usr/bin/env python3
"""Independent projections of the three first marked-failure witnesses."""

from collections import Counter
from itertools import combinations, product
from math import comb, prod
from pathlib import Path
import json


def choose(n, k):
    return comb(n,k) if 0 <= k <= n else 0


def primitive(k):
    return k in (0,8) or k % 2 == 1


class WordTable:
    def __init__(self, groups, missing):
        self.groups = groups
        self.sizes = tuple(map(len,groups))
        self.missing = missing
        self.role = {name:i for i,group in enumerate(groups) for name in group}

    def extend(self, pair):
        i,j = (self.role[a] for a in pair)
        groups = tuple(tuple(x for x in group if x not in pair) for group in self.groups)
        first = 9 + 6 * (len(groups) - 1)
        fresh = tuple(range(first,first+6))
        missing = set()
        for remainder in product(*(range(len(group)+1) for group in groups)):
            attachable = set()
            for a,b in product((0,1),repeat=2):
                old = list(remainder)
                old[i] += a
                old[j] += b
                if tuple(old) not in self.missing:
                    attachable.add(a+b)
            for k in range(7):
                if not any(primitive(k+q) for q in attachable):
                    missing.add(remainder+(k,))
        return WordTable(groups+(fresh,),missing)

    def pair_stats(self):
        by_role = {}
        for i,j in combinations(range(len(self.groups)),2):
            if self.sizes[i] and self.sizes[j]:
                by_role[i,j] = self.count(i,j)
        for i,s in enumerate(self.sizes):
            if s >= 2:
                by_role[i,i] = self.count(i,i)
        return {(a,b):by_role[tuple(sorted((self.role[a],self.role[b])))]
                for a,b in combinations(sorted(self.role),2)}

    def count(self, i, j):
        size_i, size_j = self.sizes[i], self.sizes[j]
        value = 0
        for row in self.missing:
            a,b = row[i],row[j]
            if i == j:
                count = 2 * choose(size_i-2,a-1)
            else:
                count = (choose(size_i-1,a-1)*choose(size_j-1,b)
                         + choose(size_i-1,a)*choose(size_j-1,b-1))
            value += count * prod(comb(s,row[k]) for k,s in enumerate(self.sizes) if k not in (i,j))
        return (1 << (len(self.role)-1)) - value


def run_tape(tape):
    cur = WordTable((tuple(range(1,9)),),{(2,),(4,),(6,)})
    for p in tape:
        cur = cur.extend(p)
        assert cur.missing
    return cur


def slots(s,t):
    return tuple(sorted((s,t)))


def check(n, w):
    rows = [run_tape(tape) for tape in w['tapes']]
    live = [st.pair_stats() for st in rows]
    bijection = {int(k):v for k,v in w['correspondence'].items()}
    assert all(live[1][slots(bijection[a],bijection[b])] == v for (a,b),v in live[0].items())
    d = w['distinctions']
    if n == 3:
        a,b,c,e,*_ = d['successors_nonisomorphic_raw']
        successors = rows[0].extend((a,b)),rows[1].extend((c,e))
        assert all(s.missing for s in successors)
        h,g = map(lambda s: Counter(s.pair_stats().values()),successors)
        assert h != g
        print(n,'nonisomorphic successor histograms', sorted((h-g).items()),sorted((g-h).items()))
    elif n == 4:
        a,b,c,e,p,q,r,s,yes,no = d['successor_offers']
        successors = rows[0].extend((a,b)),rows[1].extend((c,e))
        assert all(t.missing for t in successors)
        result = bool(successors[0].extend((p,q)).missing), bool(successors[1].extend((r,s)).missing)
        assert result == (yes,no)
        print(n,'current raw tables match; next offers',result)
    elif n == 5:
        a,b,c,e,yes,no = d['offer']
        result = bool(rows[0].extend((a,b)).missing), bool(rows[1].extend((c,e)).missing)
        assert result == (yes,no)
        print(n,'current raw tables match; current offers',result)


def main():
    wanted = {3:'symmetry_successors_nonisomorphic_raw',4:'symmetry_successor_offers',5:'symmetry_offer'}
    for line in Path(__file__).with_name('through-five.jsonl').read_text().splitlines():
        row = json.loads(line)
        n = row.get('rank')
        if n in wanted:
            check(n,row['witnesses'][wanted[n]])
    a = run_tape(((1,2),(3,9),(4,10),(5,11)))
    b = run_tape(((1,2),(3,9),(4,15),(10,21)))
    h,g = (Counter(t.pair_stats().values()) for t in (a,b))
    assert h != g
    print('weaker size-and-offer control for the paper openings',sum(h.values()),sum(g.values()),
          'C histograms differ')


if __name__ == '__main__':
    main()
