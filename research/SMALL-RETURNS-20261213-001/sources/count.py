"""Upper envelopes using actual part sizes and the two six-name receipts."""
from fractions import Fraction as F
from functools import cache
from math import comb
import sys
from signatures import signatures

EXTERNAL_EXACT=10
INSIDE_EXACT=16


@cache
def partitions(n, smallest=2):
    if not n:
        return ((),)
    return tuple((i,) + rest for i in range(smallest, n + 1, 2)
                 for rest in partitions(n - i, i))


def distinct_groups(*remaining):
    return sum(x > 0 for x in remaining) >= 2


@cache
def external(c, b, k, new_six=False):
    cap = F(c, b - 4)
    if c == 2:
        # A redemption issues an independent mixed-even six.
        return F(2, 2+b) * fresh(b)
    if c == 4:
        cap = min(cap, F(10, 21))
    if new_six and c==8:
        cap=min(cap,(1+F(8,b-4))*slow_rank(6,b))
    if not k:
        return cap
    @cache
    def price(key):
        loss, _, new, others, remaining=key
        payment=loss+(external(new,b,k-1,True) if new>6 else fresh(b))+sum(external(i,b,k-1) for i in others)
        rank=sum(slow_rank(r,b) for r in remaining)+(1+F(c+4,b-4))*slow_rank(6,b)+loss-len(others)
        return min(payment,rank)
    if c<=EXTERNAL_EXACT or (new_six and c<=INSIDE_EXACT):
        worst=max(sum(freq*price(key) for key,freq in law) for law in signatures(c,2 if new_six else 0))
        return min(cap,F(c,(c+b)*comb(c,2))*worst)
    values = []
    for u in range(0, c-1, 2):
        for rest in partitions(c-2-u):
            cost = distinct_groups(u, *rest)
            cost += external(6+u, b, k-1,True) if u else fresh(b)
            cost += sum(external(i, b, k-1) for i in rest)
            values.append(cost)
    return min(cap, F(c,c+b)*max(values))


@cache
def slow_rank(n,b):
    slots=[F(1)]*3
    for r in range(3,n+1):
        slots.append(max(F((2*r-2*d)*slots[r-1]+d*slots[r-2],2*r+b-d)
                         for d in (0,r-r%2)))
    return slots[n]


@cache
def fresh(b):
    return min(F(3184058743,11481880410), (1+F(6,b-4))*slow_rank(6,b))


@cache
def sister(b, c, k, new_six=False):
    if c == 6:
        return F(0)
    if c == 8:
        return external(b,8,k,new_six)
    q = F(comb(c-6,2),comb(c,2))
    a = F(c,c-8)*q
    return a*external(b,8,k,new_six)+(1-a)*external(b,c,k,new_six)


@cache
def inside(c,k):
    if c <= 8:
        return F(0)
    cap = F(c-8,4)
    if not k:
        return cap
    @cache
    def price(key):
        loss,post,new,others,remaining=key
        if post==6:
            return loss
        cost=loss+inside(post,k-1)
        if new:
            cost+=sister(new,post,k-1,True) if new>6 else fresh(8)
        cost+=sum(sister(i,post,k-1) for i in others)
        rank=sum(slow_rank(r,8) for r in remaining)+(1+F(c-4,4))*slow_rank(6,8)+loss-len(others)-int(bool(new))
        return min(cost,rank)
    if c<=INSIDE_EXACT:
        worst=max(sum(freq*price(key) for key,freq in law) for law in signatures(c,True))
        return min(cap,worst/comb(c,2))
    values = []
    for u in range(0,c-7,2):
        for rest in partitions(c-8-u):
            post = 12+u
            x = distinct_groups(u,*rest) + inside(post,k-1)
            x += sum(sister(i,post,k-1) for i in rest)
            values.append(x)
        for v in range(0,c-7-u,2):
            for rest in partitions(c-8-u-v):
                post = 6+u
                x = distinct_groups(u,v,*rest)
                if post > 6:
                    x += inside(post,k-1)
                    x += sister(6+v,post,k-1,True) if v else fresh(8)
                    x += sum(sister(i,post,k-1) for i in rest)
                values.append(x)
    return min(cap,F(comb(c-6,2),comb(c,2))*max(values))


def source(n,k):
    rows = []
    for a in range(0,n-1,2):
        for rest in partitions(n-2-a):
            if distinct_groups(a,*rest):
                c = 6+a
                cost = inside(c,k) + sum(sister(i,c,k) for i in rest)
                rows.append((cost,c,rest))
    return sorted(rows,reverse=True)


def screened_source(n,k):
    prices = {(c,rest):price for price,c,rest in source(n,k)}
    best = {}
    for law in signatures(n,0):
        for (loss,_,c,rest,remaining),_ in law:
            if not loss:
                continue
            rank = sum(slow_rank(r,8) for r in remaining) + F(n-4,4)*slow_rank(6,8)-len(rest)
            value = min(prices[c,rest], rank)
            best[c,rest] = max(value,best.get((c,rest),F(0)))
    return sorted(((v,c,rest) for (c,rest),v in best.items()),reverse=True)


if __name__ == '__main__':
    depth = int(sys.argv[1]) if len(sys.argv)>1 else 3
    for n in range(8,17,2):
        top = source(n,depth)
        print(n,[(round(float(v),6),c,rest) for v,c,rest in top[:4]])
    for n in (8,10,12):
        print('screened',n, [(round(float(v),6),c,rest) for v,c,rest in screened_source(n,depth)[:4]])
    print('ext8',[(c,round(float(external(c,8,depth)),6)) for c in range(2,15,2)])
    print('int', [(c,round(float(inside(c,depth)),6)) for c in range(8,19,2)])
