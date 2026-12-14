"""Upper costs of all still unused crossings matching birth 35.

Integers in 10^-12 units. At each substitution raise every coefficient
of a nonnegative quantity. The maximum over the possible first-target
time is charged by its unconditional tail, never by independent trials.
"""
import argparse
import json

Q = 10**12


def up(n, d):
    return -((-n)//d)


def conditional(horizon):
    """At the first observed successor, ignore all later ancestry tests."""
    rates = [2, 6, 10, 14, 12, 16, 16, 20, 18]
    v = [0] * len(rates)
    u, c = Q, 0
    bound = [0]*(horizon+1)
    for j in range(horizon, 1, -1):
        two, six, ten, bad, twelve, other, sixteen, twenty, eighteen = v
        bound[j] = c + max(0, u + two + sixteen)
        if j == 2:
            break
        S = 18 + 4*(j-1)
        assert S >= max(rates)
        top = max(0, 36*(u+two+sixteen) + 24*(six+twelve) + 31*eighteen)
        # The 10 becomes an unready 14 on 39/45 services. Otherwise free.
        next45 = [45*six, 45*ten, 39*bad, 0, 45*other, 0, 45*twenty, 0, 0]
        # The cost of a service on an unreserved name is at most top/91.
        c += up(top, 91)
        u = up((S-18)*u, S)
        v = [up(45*91*(S-r)*old + r*(91*z-45*top), 45*91*S)
             for old, z, r in zip(v, next45, rates, strict=True)]
    return bound


def invoice(bounds, p):
    # p in units of 1/Q. Leaving the deadline alive for j-1 services
    # costs 35/((2j+3)*(2j+5)). A zero after that limit is not assumed.
    prev = total = 0
    for j, w in enumerate(bounds):
        if w > prev:
            tail = min(p, up(35*Q, (2*j+3)*(2*j+5)))
            total += (w-prev)*tail
            prev = w
    return up(total, Q)


def test(limit, caps):
    result = {}
    for j in range(1, limit+1):
        bounds = conditional(j)
        for p in caps:
            row = result.setdefault(p, {"greatest_subunit": 0, "through": 0, "examples": {}})
            if 'first_unpaid' in row:
                continue
            price = invoice(bounds, p)
            if j in [4, 16, 25, 50, 100, 192, 200, 250, 300, 350, 400, 500, 1000]:
                row["examples"][j] = price
            if price >= Q:
                row["first_unpaid"] = [j, price]
                continue
            row["through"] = j
            row["greatest_subunit"] = max(price, row["greatest_subunit"])
        if all('first_unpaid' in row for row in result.values()):
            break
    return {"scale": Q, "bounds": result}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    # Each share is an outward rounding of a proved ceiling.
    print(json.dumps(test(50 if args.pilot else 2000, [Q//10, up(22346422313*Q, 283391685720)]), indent=2))
