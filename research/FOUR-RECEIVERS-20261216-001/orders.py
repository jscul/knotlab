"""Ticket A, the coordinator's check of a point raised by the advisor before the turnover test.

Run from the repository root:
    prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/orders.py
Writes orders.json beside this file.

Claim under test: independent payments commute in the table, but their free-draw prices need
not.  The six earlier payments are V's two doubles and the four S,T crosses.  Keep the crosses
in order and place the two doubles at any two of the six positions (15 placements).  For each
placement, replay the opening and the six payments with the study's own code (prepare.py) and
multiply the named prices of payments 11 to 16.  Checks:
1. the two registered orders (doubles at positions 1,2 and 3,4) have the same price at every
   one of the six payments;
2. the ratio of each placement's chance to the registered one;
3. on the order with both doubles last, the prices of payments 15 and 16 and the sizes of
   the parts, which show that the fourth cross sets the two leftover pairs of S and T apart.
Orders other than the two registered ones are supplied here in memory and are not registered.
"""
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import json
import resource
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prepare as P  # noqa: E402

OUT = Path(__file__).with_name('orders.json')


def replay(order):
    P.EARLIER[99] = list(order)
    try:
        d = P.preparation(99)
        r = P.Run(None, next_birth=1)
        r.run(d['plan'].steps[:16])
    finally:
        del P.EARLIER[99]
    assert len(r.rows) == 16 and all(row['paid'] for row in r.rows)
    return [dict(payment=j + 1, pair=list(row['pair']), label=row['label'], named=row['named'],
                 eligible=row['eligible'], part=row['part'], sizes=sorted(row['sizes']),
                 complete=row['complete']) for j, row in enumerate(r.rows)][10:16]


def chance(rows):
    c = Fraction(1)
    for row in rows:
        c *= Fraction(row['named'])
    return c


def main():
    t0 = time.time()
    out = {}
    placements = {}
    for i, j in combinations(range(6), 2):
        rest = iter((2, 3, 4, 5))
        order = [0 if k == i else 1 if k == j else next(rest) for k in range(6)]
        placements[(i + 1, j + 1)] = (order, replay(order))
    base = chance(placements[(1, 2)][1])
    first, second, third = placements[(1, 2)][1], placements[(3, 4)][1], placements[(5, 6)][1]
    assert P.EARLIER[1] == placements[(1, 2)][0] and P.EARLIER[2] == placements[(3, 4)][0]
    assert P.EARLIER[3] == placements[(5, 6)][0]
    assert [r['named'] for r in first] == [r['named'] for r in second]
    assert all(r['complete'] for _, rows in placements.values() for r in rows)
    out['registered orders'] = dict(
        same_named_price_at_each_of_payments_11_to_16=True,
        named_prices=[r['named'] for r in first],
        chance_of_payments_11_to_16=str(base),
        payment_11_pair_first_history=first[0]['label'],
        payment_11_pair_second_history=second[0]['label'])
    out['placements of the two doubles among the six earlier payments'] = [
        dict(positions=list(k), order=placements[k][0],
             named_prices=[r['named'] for r in placements[k][1]],
             ratio_to_the_registered_chance=str(chance(placements[k][1]) / base))
        for k in sorted(placements)]
    ratios = [chance(rows) / base for _, rows in placements.values()]
    out['summary'] = {str(x): ratios.count(x) for x in sorted(set(ratios))}
    out['both doubles last (not registered)'] = dict(
        rows=third,
        payments_15_and_16=[third[4]['named'], third[5]['named']],
        registered_payments_15_and_16=[first[4]['named'], first[5]['named']],
        parts_of_two_before_payment_14=third[3]['sizes'].count(2),
        parts_of_two_before_payment_15=third[4]['sizes'].count(2))
    assert out['summary'] == {'1': 10, '37/33': 4, '37/29': 1}
    out['every part a complete menu at these payments, on all 15 placements'] = True
    out['compute'] = dict(seconds=round(time.time() - t0, 2),
                          peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + '\n')
    print(json.dumps({k: out[k] for k in ('registered orders', 'summary', 'both doubles last (not registered)', 'compute')}, indent=1)[:6000])


if __name__ == '__main__':
    main()
