"""Upper bounds on direct losses whose complete input menu has ten or twelve names."""

from fractions import Fraction as F
from functools import cache
from math import comb
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"sources"))
from signatures import project, restrict, signatures
from onepart import blocks, flip_pair, pair_types, signatures_at_cut


SCALE = 10**8
SIGNATURES = 12
PROTECTED = 16
intermediate = {}
ceiling = SCALE


def upper(num, den):
    return (num + den - 1) // den


@cache
def partitions(n, least=2):
    if n == 0:
        return ((),)
    return tuple((i,) + tail for i in range(least, n + 1, 2)
                 for tail in partitions(n-i, i))


def loses(groups):
    return sum(x > 0 for x in groups) >= 2


def reward(c, receipt, rest):
    if c in (10,12):
        return SCALE
    return intermediate.get((c,receipt,tuple(sorted(rest))),0)


def fresh(b):
    # At rate eight the raw rank includes losses in menus of every size.
    return min(upper(ceiling * 3184058743, 11481880410),
               upper(ceiling*(b+2)*rank(6,b),SCALE*(b-4)))


@cache
def rank(r,b):
    if r<=2:
        return SCALE
    return max(upper((2*r-2*d)*rank(r-1,b)+d*rank(r-2,b),2*r+b-d)
               for d in (0,2*(r//2)))


def future_rank(remaining,b,fresh_numerator,fresh_denominator,extra):
    units = sum(rank(r,b) for r in remaining) - extra*SCALE
    units += upper(fresh_numerator*rank(6,b),fresh_denominator)
    return upper(ceiling*units,SCALE)


@cache
def outside(c, b, depth):
    cap = upper(c*ceiling, b-4)
    if c == 2:
        return upper(2*fresh(b), 2+b)
    if c == 4:
        cap = min(cap,upper(10*ceiling,21))
    if not depth:
        return cap
    return min(cap, upper(c*after(c,b,depth),c+b))


@cache
def after(c,b,depth):
    if 4 <= c <= SIGNATURES:
        return exact_after(c,b,depth,0)
    return worst_after(c,b,depth)


@cache
def exact_after(c,b,depth,protected):
    maximum = 0
    for law in signatures(c,protected):
        score = 0
        for (lost,_,new,rest,remaining),ways in law:
            val = known(new,b,depth-1) if new>6 else fresh(b)
            val += sum(outside(t,b,depth-1) for t in rest)
            val = min(val, future_rank(remaining,b,c+b,b-4,len(rest)))
            score += ways*(val+(reward(c,new,rest) if lost else 0))
        maximum = max(maximum, score)
    return upper(maximum,comb(c,2))


@cache
def worst_after(c,b,depth):
    best = 0
    for added in range(0, c, 2):
        for other in partitions(c-2-added):
            score = reward(c,added+6,other) if loses((added,*other)) else 0
            score += known(added+6,b,depth-1) if added else fresh(b)
            score += sum(outside(i,b,depth-1) for i in other)
            best = max(best, score)
    return best


@cache
def known(c,b,depth):
    cap = outside(c,b,depth)
    if not depth:
        return cap
    if 8<=c<=PROTECTED:
        cap=min(cap,upper(c*exact_after(c,b,depth,2),c+b))
    ways = comb(c,2)
    inside_six = known(c+4,b,depth-1)
    crossing = 0
    for old in range(1,c-6,2):
        # Five survivors and the new six share a menu of even size.
        for rest in partitions(c-7-old):
            val = reward(c,11+old,rest) if rest else 0
            val += together(11+old,b,depth-1)
            val += sum(outside(t,b,depth-1) for t in rest)
            crossing = max(crossing,val)
    away = worst_after(c,b,depth) if c>=8 else 0
    score = 15*inside_six + 6*(c-6)*crossing + comb(c-6,2)*away
    return min(cap, upper(c*score,ways*(c+b)))


@cache
def together(c,b,depth):
    # A five and the fresh six meet the exterior only by their combined parity.
    cap = known(c,b,depth)
    if not depth:
        return cap
    if c==12:
        return min(cap, upper(12*known(16,b,depth-1),12+b))
    ways = comb(c,2)
    score = 55*known(c+4,b,depth-1) + (ways-55)*worst_after(c,b,depth)
    return min(cap,upper(c*score,ways*(c+b)))


@cache
def sister(t,c,depth):
    if c == 6:
        return 0
    if c == 8:
        return outside(t,8,depth)
    a = (c-6)*(c-7)
    den = (c-1)*(c-8)
    return upper(a*outside(t,8,depth)+(den-a)*outside(t,c,depth),den)


@cache
def inside(c,depth):
    if c <= 8:
        return 0
    cap = upper((c-8)*ceiling, 4)
    if not depth:
        return cap
    if c<=PROTECTED:
        maximum = 0
        for law in signatures(c,1):
            score = 0
            for (lost,old,new,rest,remaining),ways in law:
                val = 0
                if old > 6:
                    val += inside(old,depth-1)
                    if new:
                        val += sister(new,old,depth-1) if new>6 else fresh(8)
                    val += sum(sister(t,old,depth-1) for t in rest)
                    val = min(val, future_rank(remaining,8,c,4,len(rest)+bool(new)))
                bill = reward(c,new or old,(*rest,old) if new else rest) if lost else 0
                score += ways*(val+bill)
            maximum = max(maximum,score)
        return min(cap,upper(maximum,comb(c,2)))
    best = 0
    for i in range(0,c-7,2):
        # Both receipts in the new continuing menu.
        for rest in partitions(c-8-i):
            new = i+12
            score = reward(c,new,rest) if loses((i,*rest)) else 0
            score += inside(new,depth-1)+sum(sister(t,new,depth-1) for t in rest)
            best = max(score,best)
        # The old and new receipts in different menus.
        for j in range(0,c-7-i,2):
            for rest in partitions(c-8-i-j):
                new = i+6
                score = reward(c,j+6,(*rest,new)) if loses((i,j,*rest)) else 0
                if new > 6:
                    score += inside(new,depth-1)
                    score += sister(6+j,new,depth-1) if j else fresh(8)
                    score += sum(sister(t,new,depth-1) for t in rest)
                best = max(score,best)
    return min(cap,upper(comb(c-6,2)*best,comb(c,2)))


@cache
def screened_cuts(n):
    return signatures_at_cut(n)


@cache
def outside_eight(n,depth):
    """First common draw outside the sterile eight, retaining each omission row."""
    if not depth:
        return outside(n-4,8,0)
    c=n-4
    best=0
    for actual, sections, groups in screened_cuts(n):
        if not sections:
            continue
        score=0
        for a,b,ways in pair_types(groups):
            common=actual & flip_pair(actual,a,b,c)
            outputs=blocks(common,groups,a,b,c)
            others=[s & flip_pair(s,a,b,c) for s in sections]
            bill=0
            if len(outputs)>1:
                lost=any(s & flip_pair(s,x,y,c)
                         for i,(_,_,old) in enumerate(outputs)
                         for (_,_,prior) in outputs[:i]
                         for x in old for y in prior for s in others)
                if lost:
                    bill+=reward(c,outputs[0][1],[p[1] for p in outputs[1:]])
            actual_out=restrict(common,a,0,c)
            union=0
            for s in others:
                union|=s
            omitted_out=restrict(union,a,0,c)
            if omitted_out & ~actual_out:
                for i,(_,width,old) in enumerate(outputs):
                    keep={x-int(x>a) for x in old}
                    if i==0:
                        keep.add(b-int(b>a))
                    removed=set(range(c-1))-keep
                    if project(omitted_out,removed,c-1) & ~project(actual_out,removed,c-1):
                        if i:
                            bill+=outside(width,8,depth-1)
                        else:
                            bill+=known(width,8,depth-1) if width>6 else fresh(8)
            score+=ways*bill
        best=max(best,score)
    return upper(c*best,(c+8)*comb(c,2))


def source(n,depth):
    best = 0
    arg = None
    if n<=SIGNATURES:
        prices={}
        for law in signatures(n,0):
            for (lost,_,c,rest,remaining),_ in law:
                if not lost:
                    continue
                if (c,rest) not in prices:
                    prices[c,rest]=inside(c,depth)+sum(sister(t,c,depth) for t in rest)
                    if c==8 and rest==(n-4,):
                        prices[c,rest]=min(prices[c,rest],outside_eight(n,depth))
                score=min(prices[c,rest],future_rank(remaining,8,n-4,4,len(rest)))
                if score>best:
                    best,arg=score,(c,rest)
        return best,arg
    for i in range(0,n-1,2):
        c = i+6
        for rest in partitions(n-2-i):
            if not loses((i,*rest)):
                continue
            score = inside(c,depth)+sum(sister(t,c,depth) for t in rest)
            if score > best:
                best = score
                arg = c,rest
    return best,arg


def admit(sizes,depth):
    global ceiling
    new_costs = {}
    for n in sizes:
        for added in range(0,n-1,2):
            c=added+6
            for rest in partitions(n-2-added):
                if loses((added,*rest)):
                    new_costs[n,c,rest]=inside(c,depth)+sum(sister(i,c,depth) for i in rest)
    intermediate.update(new_costs)
    ceiling = max([SCALE,*new_costs.values()])
    for fn in (outside,after,exact_after,worst_after,known,together,sister,inside,outside_eight):
        fn.cache_clear()


if __name__ == "__main__":
    d, maximum, *sizes = map(int,sys.argv[1:])
    admit(sizes,d)
    for n in range(10,maximum+1,2):
        price, arg = source(n,d)
        print(n, F(price,SCALE), arg)
