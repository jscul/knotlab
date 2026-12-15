"""Literal missing words for the five matching four-arm descriptions and one update."""

import argparse
from fractions import Fraction
from functools import reduce
from itertools import combinations
import json
from operator import xor
from time import perf_counter


def masks(n):
    width = 1 << n
    full = (1 << width) - 1
    bits = []
    for i in range(n):
        half = 1 << i
        period = 1 << (2 * half)
        bits.append((full // (period - 1)) * (((1 << half) - 1) << half))
    return full, bits


def missing(arms, decorated=False):
    n = sum(map(len,arms))
    full,bits = masks(n)
    parity = [reduce(xor,(bits[i] for i in a)) for a in arms]
    permitted = full
    if decorated:
        five = arms[-1][-5:]
        # Three direct letters and a mixed five at the last arm's parity site.
        # Joining its two incidences introduces the one in its port equation.
        parity[-1] ^= full
        has_one = 0
        all_one = full
        for i in five:
            has_one |= bits[i]
            all_one &= bits[i]
        permitted &= has_one & (full ^ all_one)
    q,t = 0,0
    for four in range(16):
        count = four.bit_count()
        if count not in (2,3,4):
            continue
        row = permitted
        for i,p in enumerate(parity):
            row &= p if four & (1 << i) else full ^ p
        if count == 3:
            q |= row
        elif count in (2,4):
            t |= row
    return q,t


def flip(table,i,full,bits):
    half = 1 << i
    return ((table & bits[i]) >> half) | ((table & (full ^ bits[i])) << half)


def readings(table,n):
    full,bits = masks(n)
    mass = table.bit_count()
    pairs = {}
    for i,j in combinations(range(n),2):
        opposed = bits[i] ^ bits[j]
        exchanged = flip(flip(table,i,full,bits),j,full,bits)
        lost = (table & opposed & (full ^ exchanged)).bit_count()
        disagree = (table & opposed).bit_count()
        pairs[i,j] = Fraction(lost,mass), Fraction(disagree,mass)
    return pairs


def rank(table):
    values = sorted({d for d,_ in table.values()})
    return {(i,j):(values.index(d),u) for (i,j),(d,u) in table.items()}


def one_case(sizes,decorated=False):
    cuts = [sum(sizes[:i]) for i in range(5)]
    arms = [list(range(a,b)) for a,b in zip(cuts,cuts[1:])]
    q,t = missing(arms,decorated)
    dq,dt = (readings(h,sum(sizes)) for h in (q,t))
    same = rank(dq) == rank(dt)
    assert same == (min(sizes) >= 4)
    masses = [h.bit_count() for h in (q,t)]
    assert 7*masses[0] == 4*masses[1]
    between = (arms[0][0],arms[1][0])
    assert [v[between][0] for v in (dq,dt)] == [Fraction(1,4),Fraction(1,14)]
    if min(sizes) == 2:
        assert [v[0,1][1] for v in (dq,dt)] == [Fraction(3,4),Fraction(4,7)]
    return {'sizes':sizes,'mixed_five':decorated,'masses':masses,'all_indexed_labels_match':same,
            'levels':[[str(d) for d in sorted(set(x for x,_ in h.values()))] for h in (dq,dt)]}


def update(table):
    # The two marked names paid are bits 14 and 15 in this ordering.
    width = 1 << 14
    rest = (1 << width) - 1
    quart = [(table >> (width*k)) & rest for k in range(4)]
    both = [quart[0] & quart[3],quart[1] & quart[2]]
    result = 0
    for six in range(1,63):
        result |= both[1 ^ (six.bit_count() % 2)] << (width*six)
    return result


def check_payment():
    # Old Z=6 belongs to a third arm; the new six occupy indices 14 through 19.
    arms = [[14,0,1,2],[15,3,4,5],[6,7,8,9],[10,11,12,13]]
    old_q,old_t = missing(arms)
    full,bits = masks(20)
    cases = []
    for table in (old_q,old_t):
        after = update(table)
        both = after & flip(flip(after,6,full,bits),14,full,bits)
        cases.append({'missing_after':after.bit_count(),'paired_missing_for_third_arm_and_fresh':both.bit_count()})
    assert cases[0]['paired_missing_for_third_arm_and_fresh'] == 0
    assert cases[1]['paired_missing_for_third_arm_and_fresh'] > 0
    return cases


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot',action='store_true')
    args = parser.parse_args()
    start = perf_counter()
    cases = [one_case([2,4,4,4])]
    if not args.pilot:
        for sizes in ([4,4,4,4],[4,4,4,6],[4,4,4,8],[4,4,6,6]):
            cases.append(one_case(sizes))
        cases.append(one_case([4,4,4,8],True))
    print(json.dumps({'cases':cases,'payment':None if args.pilot else check_payment(),
                      'seconds':perf_counter()-start},indent=2))
