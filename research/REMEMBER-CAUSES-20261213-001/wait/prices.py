"""Exact finite differences for the two-service estimate. No history search."""
from fractions import Fraction as F
from math import comb


def pairs(n):
    return comb(n, 2)


alpha = {2: F(1), 3: F(3, 7), 4: F(3, 14)}
offset = {2: F(5), 3: F(2), 4: F(5, 4)}
full = F(9693, 50000)
small = F(152, 1000)
target = F(99, 100)


def age(r, m):
    return alpha[r] * (m - 4) - offset[r]


def one(r, m, u, v):
    assert r + 6 + u + v == m
    return ((pairs(u) + pairs(v)) * age(r, m + 4)
            + r * (u + v) * age(r - 1, m + 4)) / pairs(m)


def two(m, u, v, guarded):
    assert m == 10 + u + v
    triple_quiet = 3 * v - 6 if guarded else 0
    triple_hit = 12 if guarded else 0
    return (
        pairs(u) * one(4, m + 4, u + 4, v)
        + (pairs(v) - triple_quiet) * one(4, m + 4, u, v + 4)
        + triple_quiet * age(4, m + 4)
        + 4 * u * one(3, m + 4, u + 5, v)
        + (4 * v - triple_hit) * one(3, m + 4, u, v + 5)
        + triple_hit * age(3, m + 4)
    ) / pairs(m)


def slack(n, all_positions=False):
    m = 16 + 4*n
    denom = pairs(m)*pairs(m + 4)
    old = F('50.4') - F('24.84')*n + F('3.744')*n*n
    five = small*((m - 4)*F(5, 42) - F('.82'))
    immediate = ((360*comb(n, 2) + 540*n) * small*(m + 4)
                 + 384*comb(n, 4)*(F('.32')*n + F('1.68')))
    old_slack = (old + 24*n - 48*n*five)*denom - 48*immediate
    old_tip_price = F('2.75') + F('1.41')*n + F('.168')*n*n
    direct = F(135767 + 53931*n, 50000)
    tip, interior = F(0), F(0)
    for i in range(1, n + 1):
        u, v = 4*i + 1, 4*(n - i) + 5
        tip += two(m, u, v, False)
        if i < n:
            copies = n - i if all_positions else 1
            interior += copies*two(m, u, v, True)
    tip_price = (direct + full*tip)/target
    new_slack = (old_slack +
                 (72*(old_tip_price - tip_price) - 48*full*interior)*denom)
    return new_slack, denom


def certify():
    # Each two-service numerator has degree at most five in (i, n).
    # Summing over i raises the degree by at most one.
    vals = []
    for n in range(1, 9):
        limit, den = slack(n)
        vals.append(limit - F(5, 2)*n*n*den)
    for order in range(7):
        assert vals[0] > 0, order
        vals = [b - a for a, b in zip(vals, vals[1:])]
    assert vals == [0]
    assert all(slack(n, all_positions=True)[0] > 0 for n in range(1, 5))
    assert slack(5, all_positions=True)[0] < 0
    print('Nearest at every width: slack > (5/2)L^2. All at widths 1 through 4.')


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('widths', type=int, nargs='*')
    args = parser.parse_args()
    certify()
    for n in args.widths:
        limit, denominator = slack(n)
        all_limit, _ = slack(n, all_positions=True)
        print(n, 'nearest', round(float(limit/denominator), 3),
              'all', round(float(all_limit/denominator), 3))
