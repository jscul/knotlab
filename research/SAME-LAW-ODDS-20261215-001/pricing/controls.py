"""Registered controls for the exact anonymous record pricing."""

import argparse
from fractions import Fraction
from itertools import combinations
import json
from time import perf_counter
import sys

from price import Opening, Rule, STOP, event_D, forecast, opening_from_history, price_records, probability


F8 = (0,2,6,8)
O8 = (2,4,6)
O6 = (2,4)
DRAW_HISTORY = ((1,2),(3,7),(4,5))


def receipt(records):
    return [dict(tape=tape,probability=str(mass))
            for tape,mass in sorted(records.items(),key=lambda item:repr(item[0]))]


def short_lived():
    records = price_records(8,F8,[(1,2)])
    d = probability(records,event_D)
    stop = probability(records,lambda t: t == ((0,0),STOP))
    assert d == Fraction(36,66) and stop == Fraction(30,66)
    assert len(records) == 2 and records[((0,0),(1,1),STOP)] == d
    try:
        opening_from_history(8,F8,[(1,2),(3,4),(5,6)])
    except ValueError as error:
        assert 'payment 3 is refused' in str(error)
    else:
        raise AssertionError('A payment after a stop was accepted')
    # Preserve total mass while falsifying an actual event.
    damaged = dict(records)
    damaged[((0,0),STOP)] += Fraction(1,66)
    damaged[((0,0),(1,1),STOP)] -= Fraction(1,66)
    assert sum(damaged.values()) == 1 and probability(damaged,event_D) != Fraction(36,66)
    return dict(D=str(d),stop_before_second=str(stop),distribution=receipt(records))


def seed_pair():
    out = []
    for f,expected in [(F8,Fraction(5,44)),(O8,Fraction(5,176))]:
        records = price_records(8,f,continuation=(8,O8))
        d = probability(records,event_D)
        untouched_second = probability(records,lambda t: len(t)>=2 and t[1] == (0,0))
        later = probability(records,lambda t: len(t)>=3 and t[1:] == ((0,0),(2,2)))
        assert d == untouched_second == Fraction(15,66)
        assert later == expected
        out.append(dict(missing_weights=f,D=str(d),second_uses_neither=str(untouched_second),
                        event_through_three=str(later),distribution=receipt(records)))
    return out


def weighting():
    out = []
    for draw,expected in [('name',Fraction(562,3087)),('pair',Fraction(694,4335))]:
        records = price_records(6,O6,DRAW_HISTORY,draw=draw)
        d = probability(records,event_D)
        assert d == expected
        out.append(dict(draw=draw,D=str(d),distribution=receipt(records)))
    return out


def same_opening_other_grouping():
    original = opening_from_history(6,O6,DRAW_HISTORY)
    first = next(i for i,s in enumerate(original.sizes) if s>=2)
    n = original.sizes[first]
    words = set()
    for old in original.missing:
        for a in range(2):
            b = old[first]-a
            if 0 <= b < n:
                words.add(old[:first]+(a,b)+old[first+1:])
    split = Opening(original.sizes[:first]+(1,n-1)+original.sizes[first+1:],frozenset(words))
    i = tuple(reversed(range(len(split.sizes))))
    reordered = Opening(tuple(split.sizes[k] for k in i),
                        frozenset(tuple(row[k] for k in i) for row in split.missing))
    rule = Rule(6,O6)
    for draw in ('name','pair'):
        assert forecast(original,rule,draw=draw) == forecast(reordered,rule,draw=draw)
    return dict(original_sizes=original.sizes,split_and_reordered_sizes=reordered.sizes,
                name_first_and_pair_uniform_agree_with_unsplit=True)


def pure_parity_and_no_move():
    supports = []
    distributions = []
    pairs = [1 << a | 1 << b for a,b in combinations(range(4),2)]
    for parity in (0,1):
        missing = {w for w in range(16) if w.bit_count()%2 == parity}
        S = [any(w ^ p in missing for w in missing) for p in pairs]
        I = [any(w ^ p in missing and w ^ q in missing and w ^ p ^ q not in missing
                 for w in missing) for p,q in combinations(pairs,2)]
        supports.append((S,I))
        distributions.append(price_records(4,range(parity,5,2)))
    assert supports[0] == supports[1] == ([True]*6,[False]*15)
    assert distributions[0] == distributions[1]
    no_move = price_records(4,(2,))
    assert no_move == {(STOP,):Fraction(1)}
    return dict(pure_parity_supports=(6,0),both_laws=receipt(distributions[0]),
                O4_from_seed=receipt(no_move))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot',action='store_true')
    args = parser.parse_args()
    start = perf_counter()
    if args.pilot:
        records = price_records(6,O6,DRAW_HISTORY,horizon=2)
        print(json.dumps(dict(pilot='O6 name-first two-payment record',records=len(records),
                              D=str(probability(records,event_D))),indent=2))
    else:
        print(json.dumps(dict(short_lived=short_lived(),two_seeds=seed_pair(),weighting=weighting(),
                              regrouping=same_opening_other_grouping(),boundary=pure_parity_and_no_move()),
                         indent=2))
    print(f'seconds {perf_counter()-start:.5f}',file=sys.stderr)


if __name__ == '__main__':
    main()
