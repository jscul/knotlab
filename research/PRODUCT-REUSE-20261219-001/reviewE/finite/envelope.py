"""Independent Bellman envelope from pairs of position classes; dyadic interval arithmetic."""

import argparse
import json
import resource
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement
from math import comb


ORIGINAL, OUTSIDE = -1, -2
SIZE = {**{f'm{j}':j for j in range(3,7)}, **{f'h{j}':j+6 for j in range(2,5)},
        **{f'p{j}':j for j in (12,13,14,18,22)}, 'weak13':13}
ORDER = {'m6':10, 'm5':9, 'm4':8, 'h4':7, 'h3':6, 'h2':5, 'm3':4,
         'p12':3, 'p13':2, 'p14':1, 'p18':1, 'p22':1, 'weak13':0}
SCALE = 2**48


def pieces(packet):
    if packet.startswith('h'):
        return [('old', SIZE[packet]-6), ('six', 6)]
    if packet == 'weak13':
        return [('weak', 2), ('strong', 11)]
    return [('weak' if packet == 'm3' else 'strong', SIZE[packet])]


def left_after_external(packet, place):
    if packet.startswith('m'):
        return ('m'+str(SIZE[packet]-1),) if SIZE[packet] >= 4 else ()
    if packet.startswith('h'):
        s = SIZE[packet]-6
        if place == 'old':
            return ('h'+str(s-1),) if s >= 3 else ()
        return ('m5', 'm'+str(s)) if s >= 3 else ('m5',)
    return ()


def internal(packet, a, b, count):
    if packet.startswith('m'):
        s = SIZE[packet]
        return [(count, ('h'+str(s-2),) if s >= 4 else ())]
    if packet.startswith('h'):
        if a == b or packet == 'h4':
            return [(count, ('p'+str(SIZE[packet]+4),))]
        return [(count, ('weak13',) if packet == 'h3' else ())]
    if packet == 'p14':
        return [(count, ('p18',))]
    if packet == 'p18':
        assert count == 153
        return [(81, ('p22',)), (72, ())]
    return [(count, ())]


def build(cap, use_even_parts=True):
    index = {}
    states = []
    endpoints = []

    def name(r, packets):
        if not packets:
            if r < 4:
                return 1
            r, packets = 3, ('m6',)
        keep = tuple(sorted(packets, key=ORDER.get, reverse=True)[:cap])
        state = r, keep
        if state not in index:
            index[state] = len(states)+2
            states.append(state)
        return index[state]

    initial = [name(n,g) for n,g in ((4,('m6',)), (1,('m6',)), (1,('m6','m5')),
                                       (3,('m6',)), (3,('m6','m5')))]
    for r, packets in states:
        sections = [(ORIGINAL, 'R', r)]
        for i, packet in enumerate(packets):
            sections.extend((i, kind, n) for kind,n in pieces(packet))
        sections.append((OUTSIDE, 'O', 1))
        only, one_outside = Counter(), Counter()
        for left, right in combinations_with_replacement(sections, 2):
            i, a, u = left
            j, b, v = right
            w = comb(u,2) if left == right else u*v
            if not w:
                continue
            out = one_outside if j == OUTSIDE else only
            remain = tuple(t for k,t in enumerate(packets) if k not in (i,j))
            if i == j == ORIGINAL:
                out[name(1, packets) if r == 3 else 0] += w
            elif i == ORIGINAL:
                if r == 4:
                    rest = () if j == OUTSIDE else left_after_external(packets[j],b)
                    out[name(3,remain+rest+('m6',))] += w
                else:
                    out[int(j != OUTSIDE and b == 'weak' and len(packets) == 1)] += w
            elif i == j:
                for n, children in internal(packets[i],a,b,w):
                    out[name(r,remain+children)] += n
            else:
                # Keep untouched parcels before new ones at equal priority. For
                # two old parcels, number their remainders in reverse index order.
                jleft = () if j == OUTSIDE else left_after_external(packets[j],b)
                ileft = left_after_external(packets[i],a)
                out[name(r,remain+jleft+ileft+('m6',))] += w
        n = sum(s[2] for s in sections)-1
        assert sum(only.values()) == comb(n,2) and sum(one_outside.values()) == n
        first = only+one_outside if use_even_parts and n%2 else only
        endpoints.append([(tuple(d.items()),sum(d.values())) for d in (first, one_outside)])
    return initial, endpoints


def project(matrix, prev, up):
    value = [0,SCALE]
    for ends in matrix:
        (a,d),(b,e) = ends
        x = sum(n * prev[i] for i,n in a)
        y = sum(n * prev[i] for i,n in b)
        num, den = (x,d) if x*e >= y*d else (y,e)
        value.append((num + (den-1 if up else 0))//den)
    return value


def mean(row):
    p4, p1, p15 = (Fraction(i,SCALE) for i in row[:3])
    first_zero = Fraction(6,45*91)*(1+24*(1-p15))
    next_zero = Fraction(270*33,45*91*153)*(1-p1)
    return 1+Fraction(17,588)+p4-first_zero-next_zero


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--cap', type=int, default=3)
    parser.add_argument('--horizons', type=int, nargs='+', required=True)
    parser.add_argument('--ignore-even-parts', action='store_true')
    args=parser.parse_args()
    begin=time.monotonic()
    initial, matrix=build(args.cap, not args.ignore_even_parts)
    build_seconds=time.monotonic()-begin
    low=high=[0]+[SCALE]*(len(matrix)+1)
    answers={}
    first_strict=None
    for h in range(1,max(args.horizons)+1):
        low=project(matrix,low,False)
        high=project(matrix,high,True)
        if first_strict is None and mean([high[i] for i in initial]) < 1:
            first_strict=h
        if h in args.horizons:
            m,n = [[arr[i] for i in initial] for arr in (low,high)]
            answers[h]=dict(lower_units=m,upper_units=n,mean_lower=str(mean(m)),mean_upper=str(mean(n)),
                            mean_decimal_approx=float(mean(n)))
    print(json.dumps(dict(cap=args.cap,states=len(matrix),scale=SCALE,values=answers,
                          uses_even_parts=not args.ignore_even_parts, first_strict=first_strict,
                          build_seconds=round(build_seconds,4), seconds=round(time.monotonic()-begin,4),
                          peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),indent=2))
