"""Upper bound for fresh, disjoint copies taken at different stopping times.

See accept.md. Use the same nine reservations as idle.py. The first
successor is real. All later copies are allowed for the upper bound.
The unit c is the cost if *all* names were still unclaimed, S times d.
"""
import argparse
import json
from idle import Q, up, invoice


def charge(n, *, immediate):
    c, u = 0, Q
    rates = [2, 6, 10, 14, 12, 16, 16, 20, 18]
    v = [0]*len(rates)
    costs = [0]*(n+1)
    for j in range(n, 1, -1):
        S = 18+4*j
        two, six, ten, bad, twelve, other, sixteen, twenty, eighteen = v
        # Choice to bank now. Losing the eighteen names in addition to
        # the reservations must release at least the fee earned.
        u = max(0 if immediate else u, Q-(18*c)//S-two-sixteen)
        copy = u+two+sixteen
        assert 18*c + S*(copy-Q) >= 0
        costs[j] = c + max(0, copy)
        if j == 2:
            break
        top = max(0, 36*copy+24*(six+twelve)+31*eighteen)
        give = [45*six, 45*ten, 39*bad, 0, 45*other, 0, 45*twenty, 0, 0]
        S -= 4
        c += up(top, 91)
        u = up((S-18)*u, S)
        v = [up(45*91*(S-r)*x+r*(91*y-45*top), 45*91*S)
             for x,y,r in zip(v,give,rates,strict=True)]
    return invoice(costs, up(22346422313*Q, 283391685720))


def run(stop, *, immediate):
    examples = {}
    for n in range(1,stop+1):
        x = charge(n, immediate=immediate)
        if n in (1,4,16,25,50,100,128,192,250,300,350,387):
            examples[n] = x
        if x >= Q:
            return dict(scale=Q, through=n-1, last=charge(n-1, immediate=immediate),
                        missed=[n,x], examples=examples)
    return dict(scale=Q, through=stop, last=x, examples=examples)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot',action='store_true')
    args = parser.parse_args()
    limit = 40 if args.pilot else 388
    print(json.dumps({k: run(limit, immediate=(k == 'at_birth'))
                      for k in ('while_unused', 'at_birth')}, indent=2))
