#!/usr/bin/env python3
"""Exact independent prices of the frozen five- and four-payment records."""

import argparse
from fractions import Fraction
from itertools import permutations
import json
from pathlib import Path
import sys
from time import perf_counter


sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'census'))
from check import OPENING_TAPE, eligible, menu, opening, price_round


U = tuple(range(63,69))
PARENTS = (43,44)
PREPARATIONS = {'BB':(52,53),'AB':(41,51),'AA':(41,42)}
FIVE = dict(E=('U','U'),F=('U','U'),G=('E','E'),H=('U','E'),J=('F','G'))
FOUR = dict(E=('U','U'),F=('U','U'),G=('U','E'),H=('U','F'))


def born(start):
    return tuple(range(start,start+6))


def origins(first,last,issued_by):
    return tuple(sorted((issued_by.get(first,-1),issued_by.get(last,-1))))


def role_schedule(order,*,four=False,skip=0):
    groups = {'U':U}
    numbers = {'U':0}
    diagram = FOUR if four else FIVE
    steps = []
    for k,label in enumerate(order,1):
        if label == 'E':
            payers = U[:2]
        elif label == 'F':
            payers = U[2:4]
        elif four and label == 'G':
            payers = U[4],groups['E'][0]
        elif four and label == 'H':
            payers = U[5],groups['F'][0]
        elif label == 'G':
            payers = groups['E'][:2]
        elif label == 'H':
            payers = U[4],groups['E'][2]
        else:
            payers = groups['F'][0],groups['G'][0]
        event = tuple(sorted(numbers[g] for g in diagram[label]))
        groups[label] = born(69+6*(k-1+skip))
        numbers[label] = k
        steps.append((tuple(payers),groups[label],event))
    return steps


def apply(parts,played,new):
    part, = [p for p in parts if all(v in p.axis for v in played)]
    successor = part.payment(played,new[0])
    assert successor.table.missing
    nxt = tuple(w for w in parts if w is not part)+successor.parts()
    assert eligible(nxt) == eligible(parts)+4
    return nxt


def conditional(parts,named_pair,event,issued_by):
    whole,stop = price_round(parts)
    matching = []
    legal_slot = False
    for part,i,j,count,mass,support,_ in whole:
        a,b = part.pair(i,j)
        # Each unreordered physical group consists of a single observed origin.
        assert len({issued_by.get(v,-1) for v in part.groups[i]}) == 1
        assert len({issued_by.get(v,-1) for v in part.groups[j]}) == 1
        tag = origins(a,b,issued_by)
        if tag == event:
            matching.append((part,i,j,count,mass))
        if all(v in part.axis for v in named_pair) and tuple(
            sorted(part.axis[v] for v in named_pair)
        ) == (i,j):
            legal_slot = True
    probability = sum((row[4] for row in matching),Fraction())
    outsiders = sum((mass for part,i,j,count,mass,support,_ in whole
                     if origins(*part.pair(i,j),issued_by)!=event),Fraction())
    assert outsiders+probability+stop==1
    # There is no ambiguous old origin in the target. Each matching payment
    # uses the same two exact issued groups and differs only by their slots.
    assert -1 not in event
    assert len(matching) <= 1
    assert legal_slot == bool(matching)
    return dict(probability=probability,stop=stop,other=outsiders,
                matching_count=sum(r[3] for r in matching),
                all_pairs=sum(r[3] for r in whole))


def compute(parts,steps):
    issued_by = {n:0 for n in U}
    record = tuple(event for _,_,event in steps)
    reached = Fraction(1)
    other_total = stop_total = Fraction()
    rows = []
    for k,(named_pair,new,event) in enumerate(steps,1):
        assert all(any(v in p.axis for p in parts) for v in named_pair)
        assert origins(*named_pair,issued_by)==event
        local = conditional(parts,named_pair,event,issued_by)
        q = local['probability']
        other_total += reached*local['other']
        stop_total += reached*local['stop']
        upcoming = reached*q
        rows.append(dict(pair=named_pair,issue=new,parts=sorted(p.table.population for p in parts),
                         eligible=eligible(parts),prefix_mass=str(reached),**{
                             key:str(value) if isinstance(value,Fraction) else value
                             for key,value in local.items()
                         }))
        reached = upcoming
        if k == len(steps):
            parent = next((p for p in parts if all(v in p.axis for v in named_pair)),None)
            if parent is None:
                # The full product has fixed parity on each factor.
                assert not q
            else:
                assert bool(parent.payment(named_pair,new[0]).table.missing) == bool(q)
        if not q:
            assert k == len(steps)
            break
        if k < len(steps):
            parts = apply(parts,named_pair,new)
            issued_by.update({v:k for v in new})
    assert reached+other_total+stop_total == 1
    assert not stop_total
    return dict(record=record,mass=str(reached),proper_prefix=rows[-1]['prefix_mass'],
                first_departure=str(other_total),stop=str(stop_total),payments=rows)


def exact_pair_price(parts,pair):
    offers,stop = price_round(parts)
    assert not stop
    for p,i,j,count,mass,_,_ in offers:
        if all(n in p.axis for n in pair) and tuple(sorted(p.axis[n] for n in pair)) == (i,j):
            return mass/count
    return Fraction()


def preparations():
    start = opening()
    out = {}
    for label,mark in PREPARATIONS.items():
        first_price = exact_pair_price(start,mark)
        at_first = apply(start,mark,born(57))
        second_price = exact_pair_price(at_first,PARENTS)
        assert first_price==Fraction(1,180) and second_price==Fraction(1,286)
        end = apply(at_first,PARENTS,U)
        assert eligible(end)==48
        out[label] = end, first_price*second_price
    return out


def parity_support(parts,issue):
    parent, = [p for p in parts if all(n in p.axis for n in issue)]
    index = parent.axis[issue[0]]
    assert set(issue) == set(parent.groups[index])
    return sorted({row[index]%2 for row in parent.table.missing})


def outside_control(bb):
    checks = {}
    for name,pair,expected in [('erasure',(42,56),[0]),('nonerasure',(54,55),[0,1])]:
        outside = exact_pair_price(bb,pair)
        assert outside
        afterwards = apply(bb,pair,born(69))
        s = parity_support(afterwards,U)
        assert s==expected
        record = compute(afterwards,role_schedule('EFGH',four=True,skip=1))
        assert bool(Fraction(record['mass'])) == (s==[0,1])
        checks[name] = dict(pair=pair,pair_price=str(outside),U=s,four_payment_control=record)
    return checks


def run(pilot):
    openings = preparations()
    orders = [tuple(p)+('J',) for p in permutations('EFGH')
              if p.index('E') < min(p.index('G'),p.index('H'))]
    assert len(orders) == 8
    family = {}
    for order in orders[:1] if pilot else orders:
        steps = role_schedule(order)
        priced = {label:compute(parts,steps) for label,(parts,_) in openings.items()
                  if not pilot or label=='BB'}
        if not pilot:
            assert bool(Fraction(priced['BB']['mass'])) and bool(Fraction(priced['AA']['mass']))
            assert not Fraction(priced['AB']['mass'])
            assert all(Fraction(row['proper_prefix']) > 0 for row in priced.values())
        origin_record = priced['BB']['record']
        assert origin_record not in family
        family[origin_record] = dict(order=order,priced=priced)
    masses = {label:str(sum((Fraction(branch['priced'][label]['mass']) for branch in family.values()),Fraction()))
              for label in (('BB',) if pilot else openings)}
    if pilot:
        return dict(five=list(family.values()),total=masses)
    assert Fraction(masses['BB']) and not Fraction(masses['AB'])
    four = {label:compute(parts,role_schedule('EFGH',four=True)) for label,(parts,_) in openings.items()}
    assert Fraction(four['BB']['mass']) and Fraction(four['AA']['mass']) and not Fraction(four['AB']['mass'])
    assert all(Fraction(row['proper_prefix']) for row in four.values())
    assert all(four['BB']['record'] != record[:4] for record in family)
    union = {label:Fraction(masses[label])+Fraction(four[label]['mass']) for label in openings}
    return dict(five=list(family.values()),total=masses,four=four,
                disjoint_union={label:str(mass) for label,mass in union.items()},
                named_preparation_prices={label:str(p) for label,(_,p) in openings.items()},
                joint_named_preparation_and_event={
                    label:dict(five=str(p*Fraction(masses[label])),four=str(p*Fraction(four[label]['mass'])),
                               checked_union=str(p*union[label]))
                    for label,(_,p) in openings.items()
                },outside=outside_control(openings['BB'][0]))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--pilot',action='store_true')
    args = ap.parse_args()
    t0 = perf_counter()
    print(json.dumps(run(args.pilot),indent=2))
    print(f'seconds {perf_counter()-t0:.5f}',file=sys.stderr)
