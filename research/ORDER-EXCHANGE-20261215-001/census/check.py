#!/usr/bin/env python3
"""Finite census for the raw disagreement table and the complete loss order."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cached_property, lru_cache
from hashlib import blake2b
from itertools import combinations_with_replacement
import json
from math import comb
from pathlib import Path
from struct import pack
import sys


RESEARCH = Path(__file__).resolve().parents[2]
PRIOR = RESEARCH / 'PAIR-FORECAST-20261215-001' / 'census'
sys.path.insert(0, str(RESEARCH / 'TWO-COUNTS-20261212-001' / 'tree'))
from trees import SEED, birth, legal, measure, tree_code


def ordered(a, b):
    return (a,b) if a <= b else (b,a)


def state_tuple(record):
    sizes,blocks = record
    return tuple(sizes),tuple(map(tuple,blocks))


def make_tape(history):
    groups = [list(range(1,9))]
    paid = []
    for n,(i,j) in enumerate(history):
        paid.append((groups[i].pop(0),groups[j].pop(0)))
        groups.append(list(range(9+6*n,15+6*n)))
    return groups,paid


@lru_cache(maxsize=512)
def values(state):
    return measure(state)


@dataclass
class Reading:
    state: tuple
    mode: str = 'order'

    def __post_init__(self):
        self.sizes = self.state[0]
        self.stats, self.missing = values(self.state)

    @cached_property
    def markers(self):
        return tuple(i for i,n in enumerate(self.sizes) if n)

    @cached_property
    def color(self):
        # Scaling exact fractions by the same denominator within one state
        # is used only to sort them into ties and consecutive levels.
        loss = {p: d[0]*(self.missing//d[1]) for p,(d,_,_) in self.stats.items()}
        lookup = {v:j for j,v in enumerate(sorted(set(loss.values())))}
        out = {}
        for p,(d,u,_) in self.stats.items():
            raw = u[0]*(self.missing//u[1])
            if self.mode == 'order':
                extras = (lookup[loss[p]],)
            elif self.mode == 'numeric':
                extras = d
            elif self.mode == 'both':
                extras = d+u
            elif self.mode == 'zero':
                extras = (int(d[0] == 0),)
            else:
                assert self.mode == 'raw'
                extras = ()
            out[p] = (raw,)+extras
        return out

    def multiplicity(self, a,b):
        return comb(self.sizes[a],2) if a == b else self.sizes[a]*self.sizes[b]

    @cached_property
    def histogram(self):
        out = Counter()
        for p,color in self.color.items():
            out[color] += self.multiplicity(*p)
        assert sum(out.values()) == comb(sum(self.sizes),2)
        return tuple(sorted(out.items()))

    @cached_property
    def ordered_sizes(self):
        counts = Counter()
        for k,n in self.histogram:
            counts[k[1]] += n
        return tuple(n for level,n in sorted(counts.items()))

    def digest(self):
        """A necessary bucket only. No digest equality certifies any match."""
        h = blake2b(digest_size=16)
        for (count,rank),mult in self.histogram:
            h.update(pack('>QHI',count,rank,mult))
        return h.digest()

    def twins(self, a,b):
        for c in self.markers:
            if c in (a,b) and self.sizes[c] == 1:
                continue
            if self.color[ordered(a,c)] != self.color[ordered(b,c)]:
                return False
        return True

    @cached_property
    def groups(self):
        partition = []
        for i in self.markers:
            for part in partition:
                if self.twins(i,part[0]):
                    part.append(i)
                    break
            else:
                partition.append([i])
        return tuple(map(tuple,partition))

    @cached_property
    def sizes_q(self):
        return tuple(sum(self.sizes[i] for i in g) for g in self.groups)

    def first_indices(self,a,b):
        i,j = self.groups[a][0],self.groups[b][0]
        if a == b and self.sizes[i] == 1:
            assert len(self.groups[a]) >= 2
            j = self.groups[a][1]
        return ordered(i,j)

    @cached_property
    def matrix(self):
        return tuple(tuple(
            self.color[self.first_indices(i,j)] if i != j or self.sizes_q[i] > 1 else (-1,)
            for j in range(len(self.groups))) for i in range(len(self.groups)))

    @cached_property
    def keys(self):
        labels = tuple((n,self.matrix[i][i]) for i,n in enumerate(self.sizes_q))
        return tuple((labels[i],tuple(sorted((labels[j],self.matrix[i][j])
                                             for j in range(len(labels)) if i != j)))
                     for i in range(len(labels)))

    @cached_property
    def parts(self):
        parts = []
        rest = set(self.markers)
        while rest:
            i = min(rest)
            group = {i}|{j for j in rest if j != i and legal(self.stats[ordered(i,j)])}
            parts.append(sum(self.sizes[j] for j in group))
            rest -= group
        return tuple(sorted(parts))


def find_map(a,b):
    if a.histogram != b.histogram or sorted(a.keys) != sorted(b.keys):
        return None
    options = [tuple(j for j,label in enumerate(b.keys) if label == v) for v in a.keys]
    order = sorted(range(len(options)),key=lambda i:len(options[i]))
    mapped = [-1]*len(options)

    def complete(depth,unused):
        if not unused:
            return tuple(mapped)
        i = order[depth]
        for j in options[i]:
            if (unused & (1 << j)) and all(
                a.matrix[i][v] == b.matrix[j][mapped[v]] for v in order[:depth]
            ):
                mapped[i] = j
                result = complete(depth+1,unused ^ (1 << j))
                if result is not None:
                    return result
                mapped[i] = -1
        return None

    return complete(0,(1 << len(options))-1)


def relation_agrees(a,b,f):
    """Call only for the primary observation, whose within-class maps are genuine."""
    return a.missing == b.missing and all(
        a.stats[a.first_indices(i,j)][:2] == b.stats[b.first_indices(f[i],f[j])][:2]
        for i,j in combinations_with_replacement(range(len(f)),2)
        if i != j or a.sizes_q[i] > 1
    )


def detailed_witness(a,b,orders,other_orders,f):
    names_a, ta = make_tape(orders)
    names_b, tb = make_tape(other_orders)
    left = [tuple(n for knot in group for n in names_a[knot]) for group in a.groups]
    right = [tuple(n for knot in group for n in names_b[knot]) for group in b.groups]
    return dict(states=[a.state,b.state],tapes=[ta,tb],sizes=[a.parts,b.parts],
                missing_counts=[a.missing,b.missing],groups=[left,right],mapping=f,
                order_multiplicities=[a.ordered_sizes,b.ordered_sizes])


def control():
    rows = [(i,rc) for i,ln in enumerate((PRIOR/'collisions-nine.jsonl').read_text().splitlines(),1)
            if (rc:=json.loads(ln)).get('collision')]
    rows.sort(key=lambda item: not item[1]['equal_sizes'])
    for line,rc in rows:
        x,y = map(state_tuple,rc['states'])
        a,b = Reading(x),Reading(y)
        orders_agree = a.ordered_sizes == b.ordered_sizes
        same_hist = a.histogram == b.histogram
        compatible = find_map(a,b)
        assert find_map(Reading(x,'raw'),Reading(y,'raw')) is not None
        numerical = find_map(Reading(x,'numeric'),Reading(y,'numeric'))
        both = find_map(Reading(x,'both'),Reading(y,'both'))
        zero = find_map(Reading(x,'zero'),Reading(y,'zero'))
        assert both is None
        distinct = compatible is not None and not relation_agrees(a,b,compatible)
        print(json.dumps(dict(prior_line=line,equal_B=rc['equal_sizes'],ordered_multiplicities_equal=orders_agree,
                              histogram_equal=same_hist,order_map=compatible,numeric_map=numerical,
                              zero_compatible=zero is not None,distinct_relation=distinct,
                              loss_level_counts=[len(a.ordered_sizes),len(b.ordered_sizes)],
                              order_multiplicities=[a.ordered_sizes,b.ordered_sizes])),flush=True)
    wanted = {3:'symmetry_successors_nonisomorphic_raw',4:'symmetry_successor_offers',5:'symmetry_offer'}
    for text in (PRIOR/'through-five.jsonl').read_text().splitlines():
        record = json.loads(text)
        rank = record.get('rank')
        if rank not in wanted:
            continue
        w = record['witnesses'][wanted[rank]]
        a,b = [Reading(state_tuple(s)) for s in w['trees']]
        names_a,names_b = map(tuple,w['names'])
        roles = [{n:i for i,g in enumerate(groups) for n in g} for groups in (names_a,names_b)]
        f = {int(i):j for i,j in w['correspondence'].items()}
        fails = next((dict(left=[x,y],right=[f[x],f[y]],left_color=ac,right_color=bc)
                      for x in f for y in f if x < y
                      for ac in [a.color[ordered(roles[0][x],roles[0][y])]]
                      for bc in [b.color[ordered(roles[1][f[x]],roles[1][f[y]])]] if ac != bc), None)
        assert fails is not None
        print(json.dumps(dict(previous_symmetry_rank=rank,excluded_map=fails)),flush=True)


@lru_cache(maxsize=512)
def previous(state):
    return Reading(state)


def level(front,expand):
    buckets = defaultdict(list)
    tallies = Counter()
    next_front = {}
    for t,(state,history) in enumerate(front):
        cur = Reading(state)
        tallies['trees'] += 1
        for (i,j),measurements in cur.stats.items():
            if legal(measurements):
                tallies['legal_supplier_pairs'] += 1
                tallies['legal_named_pairs'] += cur.multiplicity(i,j)
                if expand:
                    child = birth(state,i,j)
                    code = tree_code(child)
                    if code not in next_front:
                        next_front[code] = (child,history+((i,j),))
        found = False
        bucket = buckets[cur.digest()]
        for entry in bucket:
            k = entry[0]
            other = previous(front[k][0])
            match = find_map(cur,other)
            if match is None:
                continue
            found = True
            tallies['further_tree_same_observation'] += 1
            exact = False
            for h in entry:
                target = previous(front[h][0])
                f = match if h == k else find_map(cur,target)
                assert f is not None
                if relation_agrees(cur,target,f):
                    exact = True
                else:
                    equal = cur.parts == target.parts
                    tallies['different_relations_same_observation'] += 1
                    tallies['different_relations_same_observation_and_B'] += equal
                    print(json.dumps(dict(collision=True,rank=len(history),equal_B=equal,
                        witness=detailed_witness(cur,target,history,front[h][1],f))),flush=True)
            if not exact:
                entry.append(t)
                tallies['relation_orbits'] += 1
                if all(cur.parts != previous(front[h][0]).parts for h in entry[:-1]):
                    tallies['observation_with_B_orbits'] += 1
            break
        if not found:
            bucket.append([t])
            tallies['observation_orbits'] += 1
            tallies['relation_orbits'] += 1
            tallies['observation_with_B_orbits'] += 1
    return tallies,list(next_front.values())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('rank',type=int,nargs='?')
    parser.add_argument('--controls',action='store_true')
    args = parser.parse_args()
    if args.controls:
        control()
    if args.rank is not None:
        front = [(SEED,())]
        for rank in range(args.rank+1):
            tallies,front = level(front,rank < args.rank)
            print(json.dumps(dict(rank=rank,counts=dict(tallies))),flush=True)


if __name__ == '__main__':
    main()
