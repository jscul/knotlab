#!/usr/bin/env python3
"""Literal grouped projection and exact two-payment prices of the balanced products."""

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import combinations_with_replacement, product
import json
from math import comb, prod
from pathlib import Path
import sys
from time import perf_counter


RESEARCH = Path(__file__).resolve().parents[2]
PRIOR = RESEARCH/'COUNT-DEPENDENCE-20261215-001'/'review'
sys.path.insert(0,str(PRIOR))
from assemble import history


@dataclass(frozen=True)
class Table:
    sizes: tuple[int,...]
    missing: frozenset[tuple[int,...]]

    @property
    def population(self):
        return sum(self.sizes)


def make(sizes, predicate):
    rows = frozenset(w for w in product(*(range(n+1) for n in sizes)) if predicate(w))
    assert rows
    return Table(tuple(sizes),rows)


def mixed(w,n):
    return 0 < w < n


def rest(sizes):
    return make(sizes,lambda w: sum(w)%2 == 1 and all(mixed(a,b) for a,b in zip(w,sizes)))


def templates():
    def low(w):
        return sum(w)%2 == 0 and all(mixed(a,b) for a,b in zip(w,(3,5,6)))

    def middle(w):
        a,b,c = w
        return (a+b+c)%2 == 0 and mixed(b,6) and mixed(c,6) and (mixed(a,2) or c%2==0)

    def high(w):
        a,b,c = w
        return (a+b+c)%2 == 0 and mixed(a,4) and mixed(c,6) and (mixed(b,4) or c%2==0)

    return dict(low=make((3,5,6),low),middle=make((2,6,6),middle),high=make((4,4,6),high),
                R0=rest((6,6,6,6)),R1=rest((4,6,6,6)))


def type_pairs(sizes):
    for i,j in combinations_with_replacement(range(len(sizes)),2):
        count = comb(sizes[i],2) if i == j else sizes[i]*sizes[j]
        if count:
            yield i,j,count


def stable(table,i,j):
    sizes,rows = table.sizes,table.missing
    if i == j:
        for row in rows:
            w = row[i]
            if 0 < w < sizes[i]:
                return True
            if w+2 <= sizes[i] and row[:i]+(w+2,)+row[i+1:] in rows:
                return True
        return False
    for row in rows:
        for x,y in product((-1,1),repeat=2):
            a,b = row[i]+x,row[j]+y
            if 0 <= a <= sizes[i] and 0 <= b <= sizes[j]:
                flipped = row[:i]+(a,)+row[i+1:j]+(b,)+row[j+1:]
                if flipped in rows:
                    return True
    return False


@lru_cache(maxsize=256)
def menu(table):
    degrees = [0]*len(table.sizes)
    offered = []
    for i,j,count in type_pairs(table.sizes):
        if stable(table,i,j):
            offered.append((i,j,count))
            degrees[i] += table.sizes[j]-int(i==j)
            if i != j:
                degrees[j] += table.sizes[i]
    assert sum(n*d for n,d in zip(table.sizes,degrees)) == 2*sum(m for _,_,m in offered)
    return tuple(offered),tuple(degrees)


@lru_cache(maxsize=256)
def project(table,i,j):
    """Try the four hidden assignments at every exterior weight tuple."""
    remain = list(table.sizes)
    remain[i] -= 1
    remain[j] -= 1
    rows = set()
    for exterior in product(*(range(n+1) for n in remain)):
        allowed_old = set()
        for a,b in product((0,1),repeat=2):
            before = list(exterior)
            before[i] += a
            before[j] += b
            if tuple(before) not in table.missing:
                allowed_old.add(a+b)
        if len(allowed_old) == 3:
            continue
        for fresh in range(1,6):
            # On a mixed six, an old hidden weight is allowed by the
            # fresh copy exactly when their sum is odd.
            if all((fresh+w)%2 == 0 for w in allowed_old):
                rows.add(exterior+(fresh,))
    assert bool(rows) == stable(table,i,j)
    return Table(tuple(remain)+(6,),frozenset(rows))


def word_count(table):
    return sum(prod(comb(n,w) for n,w in zip(table.sizes,row)) for row in table.missing)


@lru_cache(maxsize=256)
def factors(table):
    offered,degrees = menu(table)
    rest = {i for i,n in enumerate(table.sizes) if n}
    parts = []
    while rest:
        i = min(rest)
        part = {i}
        for a,b,_ in offered:
            if a == i:
                part.add(b)
            if b == i:
                part.add(a)
        assert part <= rest
        rest -= part
        axes = tuple(sorted(part))
        sizes = tuple(table.sizes[k] for k in axes)
        rows = frozenset(tuple(row[k] for k in axes) for row in table.missing)
        assert all(degrees[k] == sum(sizes)-1 for k in axes)
        assert len({sum(w)%2 for w in rows}) == 1
        parts.append((axes,Table(sizes,rows)))
    # This tests Cartesian equality, since every source row already belongs
    # to the product of all of its projections.
    assert prod(len(t.missing) for _,t in parts) == len(table.missing)
    return tuple(parts)


def digest(tape):
    return sha256(json.dumps(tape,separators=(',',':')).encode()).hexdigest()


def replay(tape,prefix):
    """Check each named payment and retain all independent factors."""
    seed = make((8,),lambda w: w[0] in (2,4,6))
    living = {name:0 for name in range(1,9)}
    current = {0:(seed,(tuple(range(1,9)),))}
    next_factor = 1
    saved = None
    for at,(x,y) in enumerate(tape,1):
        assert x != y and x in living and y in living and living[x] == living[y]
        table,labels = current.pop(living[x])
        i = next(a for a,group in enumerate(labels) if x in group)
        j = next(a for a,group in enumerate(labels) if y in group)
        i,j = sorted((i,j))
        after = project(table,i,j)
        assert after.missing
        short = tuple(tuple(n for n in group if n not in (x,y)) for group in labels)
        issued = tuple(range(9+6*(at-1),9+6*at))
        assert not set(issued).intersection(living)
        short += (issued,)
        del living[x],living[y]
        for axes,child in factors(after):
            new_labels = tuple(short[a] for a in axes)
            current[next_factor] = child,new_labels
            living.update({n:next_factor for group in new_labels for n in group})
            next_factor += 1
        assert len(living) == 8+4*at
        if at == prefix:
            saved = dict(current)
    assert sorted(n for _,ls in current.values() for group in ls for n in group) == sorted(living)
    return saved,current


def group_prices(table):
    offers,degrees = menu(table)
    return offers,degrees,sum(n for n,d in zip(table.sizes,degrees) if d),sum(m for _,_,m in offers)


def local_prices(name,table,limit=None):
    offers,degree,N,n_pairs = group_prices(table)
    assert N == table.population and n_pairs == comb(N,2)
    result = []
    for i,j,count in offers[:limit]:
        after = project(table,i,j)
        children = factors(after)
        outside = after.population
        moves,deg,e,legal = group_prices(after)
        fresh = len(after.sizes)-1
        assert e == outside and deg[fresh] >= 5
        assert {a for a,b,_ in moves if a==b==fresh} == {fresh}
        result.append(dict(part=name,payers=[i,j],count=count,original_degree=[degree[i],degree[j]],
            successor_sizes=sorted(t.population for _,t in children),child_axis_sizes=after.sizes,
            child_degrees=deg,child_size=outside,child_eligible=e,child_pairs=legal,child_moves=moves))
    return result


def price(parts,checks,draw):
    tables = templates()
    total = sum(tables[part].population*count for part,count in parts.items())
    original_pairs = sum(comb(tables[name].population,2)*n for name,n in parts.items())
    acc = Counter()
    terms = []
    for name,copies in parts.items():
        s = tables[name].population
        for check in checks[name]:
            n = total-s+check['child_size']
            eligible = total-s+check['child_eligible']
            pairs = original_pairs-comb(s,2)+check['child_pairs']
            d_first,d_second = check['original_degree']
            if draw == 'name':
                event_price = copies*check['count']*(Fraction(1,total*d_first)+Fraction(1,total*d_second))
                other_mass = Fraction(total-s,eligible) if eligible else Fraction()
            else:
                event_price = Fraction(copies*check['count'],original_pairs)
                other_mass = Fraction(original_pairs-comb(s,2),pairs) if pairs else Fraction()
            first = Counter()
            deg = check['child_degrees']
            fresh = len(deg)-1
            for i,j,count in check['child_moves']:
                if draw == 'name':
                    p = count*(Fraction(1,eligible*deg[i])+Fraction(1,eligible*deg[j]))
                else:
                    p = Fraction(count,pairs)
                first[int(i==fresh)+int(j==fresh)] += p
            first[0] += other_mass
            if not eligible:
                first['stop'] = Fraction(1)
            assert sum(first.values()) == 1
            if draw == 'name':
                assert eligible == n == total+4
                assert first[2] == Fraction(30,n*deg[fresh])
                assert 2*first[2]+first[1] == Fraction(12,n)
            acc['total_first'] += event_price
            for number in (0,1,2,'stop'):
                acc[number] += event_price*first[number]
            terms.append(dict(part=name,payers=check['payers'],first=str(event_price),
                              fresh_two=str(first[2]),fresh_one=str(first[1])))
    assert acc['total_first'] == 1
    assert sum(acc[k] for k in (0,1,2,'stop')) == 1
    return dict(population=total,legal_pairs=original_pairs,P_D=str(acc[2]),fresh_one=str(acc[1]),
                fresh_zero=str(acc[0]),stop=str(acc['stop']),terms=terms)


def check_tapes(tables):
    frozen = json.loads((PRIOR/'assembled.json').read_text())
    receipts = []
    for last,want in zip((False,True),frozen,strict=True):
        a,cut,pa = history(['middle']*139,last)
        b,k,pb = history(['low']*27+['high']*112,last)
        assert cut == k == want['preparation'] and a[:cut] == b[:cut] and pa[:-139] == pb[:-139]
        assert len(a) == len(b) == want['meetings'] and digest(a) == want['left_sha256']
        assert digest(b) == want['right_sha256']
        observed = []
        for tape,expected in ((a,Counter(middle=139,R0=1,R1=137)),(b,Counter(low=27,high=112,R0=1,R1=137))):
            waiting,ending = replay(tape,cut)
            e = make((6,),lambda w: w[0] in (2,4))
            assert Counter(t for t,_ in waiting.values()) == Counter({e:139,tables['R0']:1,tables['R1']:137})
            assert Counter(t for t,_ in ending.values()) == Counter({tables[n]:k for n,k in expected.items()})
            assert len(ending) == want['parts'] and sum(t.population for t,_ in ending.values()) == want['living']
            remainder = {ls for t,ls in ending.values() if t in (tables['R0'],tables['R1'])}
            assert remainder == {ls for t,ls in waiting.values() if t in (tables['R0'],tables['R1'])}
            observed.append(remainder)
        assert observed[0] == observed[1]
        assert sum(len(group) for ls in observed[0] for group in ls) == want['common_remainder']
        receipts.append(dict(want,order='last waiting' if last else 'first waiting',literal=True))
    return receipts


def run():
    tables = templates()
    checks = {label:local_prices(label,t) for label,t in tables.items()}
    masses = {label:word_count(t) for label,t in tables.items()}
    assert all(masses[label] == count for label,count in [('low',5580),('middle',5640),('high',6432)])
    left = dict(middle=139,R0=1,R1=137)
    right = dict(low=27,high=112,R0=1,R1=137)
    prices = [price(parts,checks,'name') for parts in (left,right)]
    assert all(r['population']==4984 and r['legal_pairs']==44572 and r['stop']=='0' for r in prices)
    diff = Fraction(prices[0]['P_D'])-Fraction(prices[1]['P_D'])
    h = {key:sum(Fraction(c['count'],91*c['child_degrees'][-1]) for c in checks[key])
         for key in ('middle','low','high')}
    reduced = Fraction(14*30,4984*4988)*(139*h['middle']-27*h['low']-112*h['high'])
    assert reduced == diff
    pair_uniform = [price(parts,checks,'pair') for parts in (left,right)]
    omitted = [price(parts,checks,'name') for parts in (dict(middle=139),dict(low=27,high=112))]
    truncated = [sum(Fraction(q['first'])*Fraction(q['fresh_two']) for q in pr['terms']
                     if q['part'] not in ('R0','R1')) for pr in prices]
    assert truncated[0]-truncated[1] == diff
    return dict(missing_counts=masses,local=checks,name_first=prices,left_minus_right=str(diff),
                local_inverse_degree_means={n:str(x) for n,x in h.items()},proposed_reduction=str(reduced),
                uniform_pair=pair_uniform,
                uniform_pair_difference=str(Fraction(pair_uniform[0]['P_D'])-Fraction(pair_uniform[1]['P_D'])),
                missing_remainder=omitted,missing_remainder_difference=str(Fraction(omitted[0]['P_D'])-Fraction(omitted[1]['P_D'])),
                missing_remainder_terms_only=list(map(str,truncated)),tapes=check_tapes(tables))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pilot',action='store_true')
    args = ap.parse_args()
    started = perf_counter()
    if args.pilot:
        table = templates()['middle']
        result = local_prices('middle',table,limit=2)
    else:
        result = run()
    print(json.dumps(result,indent=2))
    print(f'seconds {perf_counter()-started:.5f}',file=sys.stderr)


if __name__ == '__main__':
    main()
