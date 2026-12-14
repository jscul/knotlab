"""First reached arrival and later whole-family price for the guarded cross."""

import argparse
from fractions import Fraction as F
import json
from math import prod
from pathlib import Path


LOCAL = Path(__file__).resolve().parent
UNIT = 10**12


def gate():
    q = F(128,455)
    def survival(lag):
        total = F(0)
        for b, c in ((16,F(24,19)), (8,F(23,171)), (20,-F(68,171))):
            common = prod(F(s,s+b) for s in (6,10,14))*(q+(1-q)*F(18,18+b))
            total += c*common*(F(2,2+b) if lag else 1)
        return total
    return {"two": survival(True), "six": survival(False), "sixteen": F(114281,1590680)}


def ceiling(num, den):
    return -(-num//den)


def bound(horizon, row, p):
    a = row["width"]
    v = a+4
    votes = {int(size): count for size,count in row["reservations"].items()}
    sizes = set(votes)
    for s in votes:
        sizes.update(range(s,a,4))
    b, total = row["marked pairs"]
    own = row["daughters"]
    assert all(s in sizes and s < a for s in own)
    prices = [0]*(horizon+1)
    z, hsum = UNIT, 0
    w = dict.fromkeys(sizes,0)
    for j in range(horizon,2,-1):
        prices[j] = hsum + max(0,z+sum(w[s] for s in own))
        S = v+4*(j-1)
        h = max(0,ceiling(b*z+sum(m*w[s] for s,m in votes.items()),total))
        z = ceiling((S-v)*z,S)
        w = {s: ceiling((S-s)*value+s*((w[s+4] if s+4<a else 0)-h),S)
             for s,value in w.items()}
        hsum += h
    cost = F(0)
    previous = 0
    quarters = v//4
    assert v == 4*quarters
    for j in range(3,horizon+1):
        if prices[j] > previous:
            tail = min(p,F((quarters-2)*(quarters-1),(j+quarters-3)*(j+quarters-2)))
            cost += F(prices[j]-previous,UNIT)*tail
            previous = prices[j]
    return cost


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--four", action="store_true", help="the four-six source numbered 125")
    args = parser.parse_args()
    fees = gate()
    if args.four:
        fees = {"first six":fees["six"],"second six":fees["six"],"sixteen":fees["sixteen"]}
        row = {"width":24,"marked pairs":[216,276],"daughters":[6,6,16],
               "reservations":{6:432,16:216,28:60}}
    else:
        row = json.loads((LOCAL/"guard_cross_table.json").read_text())["guardCross20"]
    p = sum(fees.values())
    probes = []
    max_price = F(0)
    limit = 24 if args.pilot else 1024
    unpaid = None
    for n in range(3,limit+1):
        cost = bound(n,row,p)
        if cost >= 1:
            unpaid = (n,cost)
            break
        max_price = max(max_price,cost)
        if n in (13,24,33,77,78,100,200):
            probes.append([n,cost])
    print(json.dumps({"first per family":fees,"any first":p,"through":n-int(unpaid is not None),
                      "largest upper through":max_price,"unpriced":unpaid,"checks":probes},indent=2,default=str))


if __name__ == "__main__":
    main()
