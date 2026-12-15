"""Uniform expected number with mixed fourth and short admissions."""
from fractions import Fraction as F
from itertools import product, combinations_with_replacement
from pathlib import Path
from runpy import run_path

check = run_path(str(Path(__file__).resolve().parents[1] / 'audit/first_turns.py'))


def race():
    win = {(0, r): F(1) for r in (3, 4, 5)}
    for k, r in product(range(1, 7), (3, 4, 5)):
        vals = []
        for b in range(0, 2*min(k, r)+1, 2):
            for d in {0, min(r-r%2, r-b//2)}:
                for e in {0, min(k-k%2, k-b//2)}:
                    numer = ((2*r-2*d-b)*win.get((k, r-1), 0)
                             + (2*k-2*e-b)*win[k-1, r]
                             + b*win.get((k-1, r-1), 0)
                             + e*win.get((k-2, r), 0))
                    vals.append(numer/(2*r+2*k-d-e-b))
        win[k, r] = max(vals)
    return [win[6, r] for r in (3, 4, 5)]


if __name__ == '__main__':
    rates = race()
    print("race", rates)
    assert rates == [F(1, 10), F(6, 35), F(5, 21)]
    for v in (10, 12, 14, 16, 18):
        short = (max(check['discounted_bill'](v, c, 12, F(1))
                     for c in range(6, v, 2)) if v <= 12
                 else check['three_coupon_bill'](v, 12))
        long = max(sum(rates[r-3] for r in q)
                   for l in range(3)
                   for q in combinations_with_replacement((3, 4, 5), l)
                   if sum(q)+8 <= v)
        print(v, short, long, float(short+long))
        assert short + long < F(233, 250)
    assert F(2,5)+sum([F(5,21)]*2) < F(233,250)
