#!/usr/bin/env python3
"""Independent exact two-payment calculation from the original eight-name seed."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import cached_property, lru_cache
from itertools import combinations_with_replacement, product
import json
from math import comb, prod
import sys
from time import perf_counter


OPENING_TAPE = ((1,2),(3,9),(4,10),(5,11),(6,12),(7,8),(13,14),(39,40))
REQUIRE = tuple(sum(1 << k for k in range(4)
                    if (w+k.bit_count())%2 or w+k.bit_count() in (0,8))
                for w in range(7))


@dataclass(frozen=True)
class Table:
    sizes: tuple[int,...]
    missing: frozenset[tuple[int,...]]

    @cached_property
    def population(self):
        return sum(self.sizes)

    @cached_property
    def mass(self):
        return sum(prod(comb(n,w) for n,w in zip(self.sizes,row)) for row in self.missing)

    def pairs(self):
        for i,j in combinations_with_replacement(range(len(self.sizes)),2):
            m = comb(self.sizes[i],2) if i == j else self.sizes[i]*self.sizes[j]
            if m:
                yield i,j,m


def move(row,i,j,a,b):
    if i==j:
        return row[:i]+(row[i]+a+b,)+row[i+1:]
    return row[:i]+(row[i]+a,)+row[i+1:j]+(row[j]+b,)+row[j+1:]


def old_support(table,i,j):
    """The two complete hidden sections 01/10 and 00/11, independently."""
    opposite = equal = False
    for row in table.missing:
        if i == j:
            opposite |= 0 < row[i] < table.sizes[i]
            equal |= move(row,i,j,1,1) in table.missing
        else:
            opposite |= move(row,i,j,1,-1) in table.missing
            equal |= move(row,i,j,1,1) in table.missing
        if opposite and equal:
            break
    return opposite,equal


@lru_cache(maxsize=72)
def pay(table,i,j):
    """Construct the successor by checking each of the four hidden settings."""
    sizes = list(table.sizes)
    sizes[i] -= 1
    sizes[j] -= 1
    exterior_masks = defaultdict(int)
    for row in table.missing:
        for bits in range(4):
            short = move(row,i,j,-(bits>>1),-(bits&1))
            if 0 <= short[i] <= sizes[i] and 0 <= short[j] <= sizes[j]:
                exterior_masks[short] |= 1 << bits
    missing = frozenset(row+(w,) for row,mask in exterior_masks.items()
                        for w,allowed in enumerate(REQUIRE) if mask & allowed == allowed)
    support = old_support(table,i,j)
    assert {int(row[-1]%2) for row in missing} == {k for k,b in enumerate(support) if b}
    return Table(tuple(sizes)+(6,),missing)


def swap_changes(table,i,j):
    if i==j:
        return False
    for row in table.missing:
        if row[i] > 0 and row[j] < table.sizes[j] and move(row,i,j,-1,1) not in table.missing:
            return True
        if row[j] > 0 and row[i] < table.sizes[i] and move(row,i,j,1,-1) not in table.missing:
            return True
    return False


@lru_cache(maxsize=48)
def menu(table):
    degree = [0]*len(table.sizes)
    moves = []
    for i,j,m in table.pairs():
        support = old_support(table,i,j)
        if any(support):
            moves.append((i,j,m,support))
            degree[i] += table.sizes[j]-int(i==j)
            if i!=j:
                degree[j] += table.sizes[i]
    assert sum(n*d for n,d in zip(table.sizes,degree)) == 2*sum(n for _,_,n,_ in moves)
    return tuple(degree),tuple(moves)


@dataclass(frozen=True)
class Named:
    groups: tuple[tuple[int,...],...]
    table: Table

    @cached_property
    def axis(self):
        return {name:i for i,g in enumerate(self.groups) for name in g}

    def payment(self,pair,start):
        a,b = pair
        assert a != b and a in self.axis and b in self.axis
        i,j = sorted((self.axis[a],self.axis[b]))
        issued = tuple(range(start,start+6))
        assert not set(issued).intersection(self.axis)
        groups = tuple(tuple(n for n in row if n not in pair) for row in self.groups)+(issued,)
        return Named(groups,pay(self.table,i,j))

    def parts(self):
        degrees,moves = menu(self.table)
        neighbors = defaultdict(set)
        for i,j,_,_ in moves:
            neighbors[i].add(j)
            neighbors[j].add(i)
        rest = {i for i,r in enumerate(self.groups) if r}
        out = []
        while rest:
            first = min(rest)
            part = {first}|neighbors[first]
            assert part <= rest
            rest -= part
            axes = tuple(sorted(part))
            sizes = tuple(self.table.sizes[i] for i in axes)
            assert all(degrees[i] == sum(sizes)-1 for i in axes)
            rows = frozenset(tuple(row[i] for i in axes) for row in self.table.missing)
            assert len({sum(row)%2 for row in rows})==1
            out.append(Named(tuple(self.groups[i] for i in axes),Table(sizes,rows)))
        assert prod(len(p.table.missing) for p in out)==len(self.table.missing)
        return tuple(out)

    def pair(self,i,j):
        return self.groups[i][0],self.groups[j][int(i==j)]


def opening(tape=OPENING_TAPE):
    state = Named((tuple(range(1,9)),),Table((8,),frozenset((k,) for k in (2,4,6))))
    parts = (state,)
    for step,pair in enumerate(tape):
        acted, = [p for p in parts if all(a in p.axis for a in pair)]
        updated = acted.payment(pair,9+6*step)
        assert updated.table.missing
        parts = tuple(p for p in parts if p is not acted)+updated.parts()
        assert sum(p.table.population for p in parts) == 8+4*(step+1)
    return tuple(sorted(parts,key=lambda p:-p.table.population))


def eligible(parts):
    return sum(sum(n for n,d in zip(p.table.sizes,menu(p.table)[0]) if d) for p in parts)


def price_round(parts,issue=None):
    names = eligible(parts)
    if not names:
        return [],Fraction(1)
    outcomes = []
    for p in parts:
        deg,offers = menu(p.table)
        for i,j,count,support in offers:
            prob = count*(Fraction(1,names*deg[i])+Fraction(1,names*deg[j]))
            origins = sum(any(n in issue for n in p.groups[k]) for k in (i,j)) if issue is not None else 0
            outcomes.append((p,i,j,count,prob,support,origins))
    assert sum(row[4] for row in outcomes) == 1
    return outcomes,Fraction(0)


def census(parts,limit=None):
    branches,stop = price_round(parts)
    joint = Counter()
    seen_supports = Counter()
    evidence = []
    checked = set()
    named_histories = 0
    for p,i,j,count,chance,_,_ in branches[:limit]:
        pair = p.pair(i,j)
        x = swap_changes(p.table,i,j)
        new = p.payment(pair,57)
        now = tuple(v for v in parts if v is not p)+new.parts()
        assert sum(k.table.population for k in now) == 44 and eligible(now)==44
        second,dead = price_round(now,issue=set(range(57,63)))
        immediate = Counter()
        raw = Counter()
        subtotal = Counter()
        for q,a,b,t,pr,support,origins in second:
            # Recheck the full next projection at each distinct grouped choice.
            key = q.table,a,b
            if key not in checked:
                assert pay(q.table,a,b).missing
                checked.add(key)
            y = support == (True,False)
            small = ('both' if all(support) else 'even' if support[0] else 'odd')
            seen_supports[small] += count*t
            joint[f'{int(x)}{int(y)}'] += chance*pr
            immediate[small] += pr
            raw[origins] += t
            subtotal[f'{small}_{origins}'] += pr
            named_histories += count*t
        stop += chance*dead
        evidence.append(dict(first=pair,named_multiplicity=count,first_price=str(chance),X=x,
                             next_sizes=sorted(v.table.population for v in now),
                             next_support={a:str(b) for a,b in immediate.items()},
                             next_pair_by_first_issue_count=dict(raw),
                             conditional_support_by_origin={a:str(b) for a,b in subtotal.items()},
                             next_stop=str(dead)))
    if limit is None:
        assert sum(joint.values())+stop == 1
    return dict(joint={k:str(joint[k]) for k in ('00','01','10','11')},stop=str(stop),
                first_types=len(branches),first_named_pairs=sum(row[3] for row in branches),
                tested_second_types=len(checked),named_two_payment_histories=named_histories,
                support_types=seen_supports,branches=evidence)


def internal_report(state,issue):
    e,f,g,h = (tuple(range(start,start+6)) for start in (69,75,81,87))
    pairs = ((issue[0],issue[1]),(issue[2],issue[3]),(e[0],e[1]),(issue[4],e[2]))
    cuts = []
    for pair,output in zip(pairs,(e,f,g,h)):
        state = state.payment(pair,output[0])
        assert state.table.missing
        cuts.append(state)
    return [sum(any(old_support(st.table,*sorted((st.axis[a],st.axis[b])))) for a,b in product(f,g))
            for st in cuts[-2:]]


def certificate(parts):
    act, = [p for p in parts if 41 in p.axis]
    same = (43,44)
    result = []
    sections = []
    for label,q in [('cross',(41,51)),('BB',(52,53)),('AA',(41,42))]:
        x = swap_changes(act.table,*sorted(act.axis[k] for k in q))
        first = act.payment(q,57)
        assert first.table.missing and all(k in first.axis for k in same)
        second = first.payment(same,63)
        assert second.table.missing
        issue = tuple(range(63,69))
        support = sorted({row[-1]%2 for row in second.table.missing})
        assert x == (label=='cross')
        assert support == ([0] if x else [0,1])
        sizes = second.table.sizes[:-1]
        exterior = defaultdict(set)
        for row in second.table.missing:
            exterior[row[:-1]].add(row[-1])
        counts = Counter()
        for o,weights in exterior.items():
            t = min(weights)%2
            assert weights == {w for w in range(1,6) if w%2==t}
            counts[t] += prod(comb(n,w) for n,w in zip(sizes,o))
        # Compute on each actual entrance slice, with other groups kept implicit
        # only after their literally projected condition has been checked.
        by_parity = {}
        for t in support:
            source = Named((issue,),Table((6,),frozenset((w,) for w in range(1,6) if w%2==t)))
            by_parity[t] = internal_report(source,issue)
            assert by_parity[t]==[36,36*t]
        side = [n for n in second.axis if n<63]
        sections.append((second.groups[:-1],exterior))
        result.append(dict(first=q,second=same,X=x,U_support=support,exterior_counts=counts,
                           living_exterior=sorted(side),F_G_by_parity=by_parity))
    common = set.intersection(*(set(row['living_exterior']) for row in result))
    matched = []
    for row,(groups,exterior) in zip(result,sections,strict=True):
        # Fix every common survivor, and use the same remaining slots on all
        # sides. Fresh issues are recognized by their common labels.
        row['matched_exterior_order'] = sorted(common)+sorted(set(row['living_exterior'])-common)
        position = {n:i for i,n in enumerate(row['matched_exterior_order'])}
        slots = tuple(sum(1 << position[n] for n in g) for g in groups)
        supported = {}
        for word in range(1 << 12):
            outside = tuple((word & group).bit_count() for group in slots)
            if outside in exterior:
                supported[word] = min(exterior[outside])%2
        matched.append(supported)
    shared = {}
    for a,b in ((0,1),(0,2),(1,2)):
        left,right = matched[a],matched[b]
        common = left.keys() & right.keys()
        assert all(left[w]==right[w] for w in common)
        shared[f'{a}-{b}'] = dict(Counter(left[w] for w in common))
    return result,shared


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--pilot',action='store_true')
    args = p.parse_args()
    begin = perf_counter()
    parts = opening()
    assert [p.table.population for p in parts]==[24,10,6]
    result = census(parts,limit=1 if args.pilot else None)
    if not args.pilot:
        witnesses,shared = certificate(parts)
        result.update(tape=OPENING_TAPE,parts=[dict(names=p.groups,mass=p.table.mass) for p in parts],
                      certificates=witnesses,shared_supported_exteriors=shared)
    print(json.dumps(result,indent=2))
    print(f'seconds {perf_counter()-begin:.5f}',file=sys.stderr)


if __name__=='__main__':
    main()
