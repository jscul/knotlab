#!/usr/bin/env python3
"""Price the joint internal record by exact products over two entrance parities."""

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import cached_property, lru_cache
from itertools import combinations_with_replacement, product
import json
from math import comb, prod
from pathlib import Path
import sys
from time import perf_counter


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(RESEARCH/'FREE-PERMISSION-20261215-001'/'census'))
from check import Named, Table, menu, old_support, opening


Q = {'AA':(41,42),'BB':(52,53)}
P = (43,44)
C = tuple(range(57,63))
U = tuple(range(63,69))


def change(row,i,step):
    return row[:i]+(row[i]+step,)+row[i+1:]


@lru_cache(maxsize=256)
def one_flip(a,b,i):
    return any(change(row,i,delta) in b.missing for row in a.missing for delta in (-1,1))


def pair_weight(sizes,i,j):
    return comb(sizes[i],2) if i==j else sizes[i]*sizes[j]


@dataclass(frozen=True)
class Active:
    """Exterior weight rows and independently retained C and U tables at each parity."""

    exterior: tuple[tuple[int,...],...]
    sectors: frozenset[tuple[int,...]]
    families: tuple[tuple[Named,Named],tuple[Named,Named]]

    @cached_property
    def groups(self):
        return self.exterior+self.families[0][0].groups+self.families[1][0].groups

    @cached_property
    def sizes(self):
        return tuple(map(len,self.groups))

    @cached_property
    def index(self):
        return {n:i for i,g in enumerate(self.groups) for n in g}

    @cached_property
    def label(self):
        return (tuple((-1,i) for i in range(len(self.exterior)))+
                tuple((f,i) for f,grp in enumerate(self.families) for i in range(len(grp[0].groups))))

    def offered(self,a,b):
        x,i = self.label[a]
        y,j = self.label[b]
        if x == y:
            if x != -1:
                return any(any(old_support(self.families[x][t].table,i,j))
                           for t in {row[len(self.exterior)+x] for row in self.sectors})
            for row in self.sectors:
                if i==j and (0 < row[i] < self.sizes[a] or change(row,i,2) in self.sectors):
                    return True
                if i!=j and any(change(change(row,i,di),j,dj) in self.sectors
                                 for di,dj in product((-1,1),repeat=2)):
                    return True
            return False
        for row in self.sectors:
            modified = row
            for family,role in ((x,i),(y,j)):
                if family == -1:
                    continue
                pos = len(self.exterior)+family
                bit = row[pos]
                fs = self.families[family]
                if not one_flip(fs[bit].table,fs[1-bit].table,role):
                    break
                modified = change(modified,pos,1-2*bit)
            else:
                if x == -1:
                    if any(change(modified,i,d) in self.sectors for d in (-1,1)):
                        return True
                elif modified in self.sectors:
                    return True
        return False

    @cached_property
    def menu(self):
        degrees = [0]*len(self.groups)
        pairs = []
        for a,b in combinations_with_replacement(range(len(self.groups)),2):
            count = pair_weight(self.sizes,a,b)
            if not count or not self.offered(a,b):
                continue
            pairs.append((a,b,count))
            degrees[a] += self.sizes[b]-int(a==b)
            if a != b:
                degrees[b] += self.sizes[a]
        assert sum(n*d for n,d in zip(self.sizes,degrees)) == 2*sum(m for _,_,m in pairs)
        return tuple(degrees),tuple(pairs)

    def spend(self,pair,issued):
        labels = [self.label[self.index[n]] for n in pair]
        f = labels[0][0]
        assert f == labels[1][0] and f in (0,1)
        fam = list(self.families)
        fam[f] = tuple(p.payment(pair,issued[0]) for p in fam[f])
        for t,descendant in enumerate(fam[f]):
            assert all(sum(row)%2 == (t+len(descendant.groups)-1)%2 for row in descendant.table.missing)
        sectors = frozenset(s for s in self.sectors if fam[f][s[len(self.exterior)+f]].table.missing)
        return Active(self.exterior,sectors,tuple(fam))

    def literal(self):
        """Small checks only. Expand the exact product of weight rows."""
        n = len(self.exterior)
        expanded = set()
        for row in self.sectors:
            a,b = row[-2:]
            expanded.update(row[:n]+r+s for r,s in product(
                self.families[0][a].table.missing,self.families[1][b].table.missing))
        return Named(self.groups,Table(self.sizes,frozenset(expanded)))


def split_source(source):
    groups = source.groups[:-2]
    assert source.groups[-2:] == (C,U)
    sectors = frozenset(row[:-2]+tuple(w%2 for w in row[-2:]) for row in source.table.missing)
    families = tuple(
        tuple(Named((issue,),Table((6,),frozenset((w,) for w in range(1,6) if w%2==t))) for t in (0,1))
        for issue in (C,U)
    )
    state = Active(groups,sectors,families)
    assert state.literal() == source
    return state


def equal_fillings(pre,pairs):
    marks = tuple(n for pair in pairs for n in pair)
    roles = [pre.axis[n] for n in marks]
    remaining = [len(g)-roles.count(i) for i,g in enumerate(pre.groups)]
    allowed = 0
    for exterior in product(*(range(n+1) for n in remaining)):
        success = True
        for fillings in product((0,1),repeat=len(pairs)):
            weights = list(exterior)
            for role,bit in zip(roles,(b for a in fillings for b in (a,a))):
                weights[role] += bit
            if tuple(weights) not in pre.table.missing:
                success = False
                break
        if success:
            allowed += prod(comb(n,k) for n,k in zip(remaining,exterior))
    return allowed


def named_price(parts,pair):
    n = sum(sum(s for s,d in zip(p.table.sizes,menu(p.table)[0]) if d) for p in parts)
    p, = [a for a in parts if all(v in a.axis for v in pair)]
    a,b = sorted(p.axis[v] for v in pair)
    assert any(i==a and j==b for i,j,_,_ in menu(p.table)[1])
    d = menu(p.table)[0]
    return (Fraction(1,d[a])+Fraction(1,d[b]))/n


def prepared(label):
    parts = opening()
    before, = [p for p in parts if 41 in p.axis]
    spectators = tuple(p for p in parts if p is not before)
    q = Q[label]
    checks = [equal_fillings(before,p) for p in ((q,),(P,),(q,P))]
    assert all(checks[:2]) and bool(checks[2]) == (label=='BB')
    q_price = named_price(parts,q)
    then = before.payment(q,57)
    assert all(v in then.axis for v in P)
    p_price = named_price(spectators+then.parts(),P)
    source = then.payment(P,63)
    assert source.table.missing
    state = split_source(source)
    all_settings = [n*prod(t.table.mass for t in spectators) for n in checks]
    return state,spectators,dict(local_equal_exteriors=checks,complete_equal_exteriors=all_settings,
                                q_price=str(q_price),p_price=str(p_price),
                                both_price=str(q_price*p_price),
                                parity_sectors={str(p):sum(k[-2:]==p for k in state.sectors)
                                                for p in product((0,1),repeat=2)})


def tape(which):
    """Fixed labels serve as issue-slot identifiers, even in the order control."""
    source,base = (C,69) if which=='C' else (U,93)
    e,f,g,h = (tuple(range(base+6*i,base+6*i+6)) for i in range(4))
    pairs = (source[:2],source[2:4],(source[4],e[0]),(source[5],f[0]))
    return tuple(zip(pairs,(e,f,g,h),strict=True))


def transitions(state,spectators,expected,tag):
    deg,pairs = state.menu
    others = [(p,menu(p.table)) for p in spectators]
    total = sum(n for n,d in zip(state.sizes,deg) if d)
    total += sum(sum(n for n,d in zip(p.table.sizes,m[0]) if d) for p,m in others)
    assert total == sum(state.sizes)+sum(p.table.population for p in spectators)
    eligible_pairs = sum(x[2] for x in pairs)+sum(x[2] for _,m in others for x in m[1])
    selected = []
    degrees = Counter()
    mass = Fraction()
    for groups,degree,choices,is_active in [(state.groups,deg,pairs,True)]+[
        (p.groups,dd,tuple(x[:3] for x in ms),False) for p,(dd,ms) in others
    ]:
        for g,d in zip(groups,degree,strict=True):
            degrees[d] += len(g)
        for a,b,number in choices:
            probability = number*(Fraction(1,degree[a])+Fraction(1,degree[b]))/total
            roles = tuple(sorted(tag.get(groups[k][0],-1) for k in (a,b)))
            if roles==expected:
                assert is_active
                assert all(len({tag.get(n,-1) for n in groups[k]})==1 for k in (a,b))
                selected.append((a,b,number,probability))
            mass += probability
    assert mass == 1
    assert sum(n*d for d,n in degrees.items()) == 2*eligible_pairs
    assert len(selected) <= 1
    return selected,total,eligible_pairs,dict(sorted(degrees.items()))


def price(state,spectators,steps,*,check_literal=False):
    tag = {**{n:0 for n in C},**{n:1 for n in U}}
    m = Fraction(1)
    departure = Fraction()
    receipts = []
    for j,(pair,issue) in enumerate(steps):
        mapped = tuple(sorted(tag[n] for n in pair))
        a,b = sorted(state.index[n] for n in pair)
        candidates,n,pairs,degrees = transitions(state,spectators,mapped,tag)
        if check_literal and j < 2:
            direct = state.literal()
            degree,offers = menu(direct.table)
            assert state.menu == (degree,tuple(p[:3] for p in offers))
        if candidates:
            x,y,count,chance = candidates[0]
            assert (a,b)==(x,y)
        else:
            count,chance = 0,Fraction()
        following = state.spend(pair,issue)
        assert bool(chance)==bool(following.sectors)
        receipts.append(dict(pair=pair,origin=mapped,issue=issue,eligible=n,partners=(
                         state.menu[0][a],state.menu[0][b]),all_pairs=pairs,all_degrees=degrees,matching_slots=count,
            chance=str(chance),prefix=str(m),sectors_before=len(state.sectors),
            sectors_after=len(following.sectors)))
        departure += m*(1-chance)
        m *= chance
        if not chance:
            assert j==len(steps)-1
            break
        tag.update({n:j+2 for n in issue})
        state = following
    assert departure+m==1
    return dict(price=str(m),prefix=receipts[-1]['prefix'],first_departure=str(departure),
                stopped='0',steps=receipts)


def run(pilot):
    c,u = tape('C'),tape('U')
    if pilot:
        state,other,_ = prepared('BB')
        return price(state,other,c[:2],check_literal=True)
    data = {}
    alt = ((C[5],c[0][1][1]),c[3][1])
    for label in ('AA','BB'):
        s,o,prior = prepared(label)
        both = price(s,o,c+u,check_literal=True)
        cases = dict(C_only=price(s,o,c), U_only=price(s,o,u),
                     both=both,
                     withhold_C_fourth=price(s,o,c[:3]+u),
                     delay_C_fourth=price(s,o,c[:3]+u[:3]+c[3:]+u[3:]),
                     replace_C_fourth=price(s,o,c[:3]+(alt,)+u))
        assert all(Fraction(cases[k]['price']) for k in ('C_only','U_only','withhold_C_fourth','replace_C_fourth'))
        assert bool(Fraction(cases['both']['price'])) == (label=='BB')
        assert bool(Fraction(cases['delay_C_fourth']['price'])) == (label=='BB')
        assert all(Fraction(r['prefix'])>0 for r in cases.values())
        assert cases['both']['steps'][-1]['pair']==cases['delay_C_fourth']['steps'][-1]['pair']
        data[label] = dict(preparation=prior,records=cases,
                          named_preparation_and_record=str(Fraction(prior['both_price'])*Fraction(both['price'])))
    return data


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--pilot',action='store_true')
    args = cli.parse_args()
    start = perf_counter()
    print(json.dumps(run(args.pilot),indent=2))
    print(f'seconds {perf_counter()-start:.5f}',file=sys.stderr)
