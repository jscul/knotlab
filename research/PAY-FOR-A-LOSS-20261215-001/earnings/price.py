"""Prices for an actual use according to the fourth still possible at its new source."""
import argparse
from functools import cache
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "replay"))
from loss_price import DoubleBudget


# A positive group is a prospective fourth for the source paying the bill.
# A negative group has the same physical form but is not its candidate.
# All monetary values are integers in units 1/SCALE, rounded upwards.
SCALE = 10 ** 7
ZERO = (0, 0, 0, 0)
KEY = (0, 5, 4, 3)
IN = {r: i for i, r in enumerate(KEY)}


def up(x):
    return -(-x.numerator // x.denominator)


@cache
def transitions(groups):
    # (multiplicity coefficient, number of outsiders needed,
    #  paid child index or -1, capacity change, new groups)
    out = []
    for i, x in enumerate(groups):
        r = abs(x)
        rest = groups[:i] + groups[i+1:]
        out.append((r*(r-1), 0, -1, 4, rest))
        def shorter(a):
            return ((a-1,) if a > 3 else (a+1,) if a < -3 else ())
        nxt = shorter(x) + (-6,)
        out.append((2*r, 1, 3 if x == 3 else -1, 2 if r == 3 else 4, tuple(sorted(rest+nxt))))
        for j in range(i+1, len(groups)):
            y = groups[j]
            s = abs(y)
            if x == 3 or y == 3:
                partner = s if x == 3 else r
                which = IN[partner-1] if partner > 3 else 0
            else:
                which = -1
            others = groups[:i] + groups[i+1:j] + groups[j+1:]
            out.append((2*r*s, 0, which, 4-2*(int(r == 3)+int(s == 3)),
                        tuple(sorted(others+nxt+shorter(y)))))
    return out


def prices(gate, weights):
    @cache
    def best(remaining, whole, maximum, groups):
        if remaining == 0 or not groups or groups[-1] < 0 or maximum + 4*(remaining-1) < gate:
            return 0
        if maximum < sum(map(abs, groups)):
            return 0
        return max(best(remaining, whole, maximum-2, groups), price(remaining, whole, maximum, groups))

    @cache
    def price(remaining, whole, size, groups):
        if remaining == 0 or not groups or groups[-1] < 0 or size + 4*(remaining-1) < gate:
            return 0
        free = size - sum(map(abs, groups))
        assert free >= 0 and size <= whole
        den = whole * (size-1)
        total = (whole-size)*(size-1)*price(remaining-1, whole+4, size, groups)
        if free >= 2:
            total += free*(free-1)*best(remaining-1, whole+4, size+4, groups)
        count = (whole-size)*(size-1) + free*(free-1)
        for number, outside, earns, change, new in transitions(groups):
            if outside:
                if not free:
                    continue
                number *= free
                if free < 4 and earns == 3:
                    earns = 0
            reward = weights[earns] if size >= gate and earns >= 0 else 0
            total += number * (reward + best(remaining-1, whole+4, size+change, new))
            count += number
        assert count == den
        return (total + den-1)//den
    return price


def entries(gate, end, mode):
    for s in range(max(gate, 6), end+1, 2):
        v = s + 4
        budget = DoubleBudget(v, gate, mode)
        for c in range(6, v, 2):
            rest = v-c
            for n in range(3):
                for group in combinations_with_replacement((3, 4, 5), n):
                    if 6 + sum(group) > c:
                        continue
                    cost = budget.initial(c, (*group, 6))
                    desc = (s,c,group)
                    if n <= 1:
                        a = cost + budget.first[2] + budget.rest[rest-2]
                        yield IN[group[0] if group else 0], desc, up(a*SCALE), int(n==1 and rest>2)
                    b = cost + (budget.first[rest] if n==2 else budget.rest[rest])
                    yield 4, desc, up(b*SCALE), 0
                    if n==2 and rest>=4:
                        yield 4, desc, up((cost+budget.rest[rest])*SCALE), 1


def update(gate, limit, grid, w):
    read = prices(gate, w)
    bills = [(-1, (), 0, 0, 0)]*5
    for role, state, double, additional in grid:
        start, c, group = state
        fourth = read(3, start+4, c, (-6, *group))
        bill = double + fourth - additional*SCALE
        bills[role] = max(bills[role], (bill, state, double, fourth, additional))
    # Infinite tail. For the first and second doubles there are respectively
    # two chances and one chance to get at least one more service.
    s = limit+2
    d = up(SCALE*(F(10,s+8)+F(20,s+12)))
    for i,k in enumerate([0,1,1,1,2]):
        a = up(w[-1]*k*sum(F(6,s+4*j) for j in range(1,4)))
        bills[i] = max(bills[i], (d+a,(s,0,()),d,a,0))
    read.cache_clear()
    return bills


def test(gate,end,mode):
    grid=list(entries(gate,end,mode))
    w=ZERO
    for t in range(1,45):
        bills=update(gate,end,grid,w)
        if all(b[0] < u for b,u in zip(bills,(*w, SCALE))):
            break
        if bills[-1][0] >= SCALE or bills[3][0]>=2*SCALE or t==44:
            break
        new=[]
        for u, row in zip(w,bills[:4]):
            new.append(max(u,row[0]+1000,new[-1] if new else 0))
        w=tuple(new)
    return dict(end=end, gate=gate, n=len(grid), iteration=t, weights=(*w,SCALE),
                maximum=bills, passes=all(b[0]<u for b,u in zip(bills, (*w,SCALE))))


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--end',type=int,required=True)
    a.add_argument('--mode', choices=['keep','walk'],default='keep')
    a.add_argument('--gate',type=int,nargs='+',required=True)
    a.add_argument('--out',type=Path,required=True)
    args=a.parse_args()
    result=[test(g,args.end,args.mode) for g in args.gate]
    args.out.write_text(json.dumps(dict(mode=args.mode,scale=SCALE,results=result),indent=1)+"\n")
    for row in result:
        print(row["gate"],row["passes"],row["weights"],row["iteration"],[(x[0],x[1]) for x in row["maximum"]])
