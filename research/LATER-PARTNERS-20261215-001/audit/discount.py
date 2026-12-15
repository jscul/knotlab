"""Independent group-index recurrence for the private-six bill."""

from fractions import Fraction as F
from functools import cache
from itertools import combinations
from math import ceil
from sys import argv

UNIT = 10**8


def ceiling(num, den):
    return -(-num // den)


@cache
def menus(groups):
    """Ordered-pair counts with each in-part competitor individually retained."""
    same, different, outside = [], [], []
    for i, size in enumerate(groups):
        rest = list(groups)
        rest.pop(i)
        same.append((size * (size-1), tuple(rest)))
        if size >= 4:
            rest.append(size-1)
        outside.append((2*size, tuple(sorted(rest + [6]))))
    for i, j in combinations(range(len(groups)), 2):
        rest = [v for k,v in enumerate(groups) if k not in (i,j)]
        rest += [groups[k]-1 for k in (i,j) if groups[k]>=4]
        different.append((2*groups[i]*groups[j], tuple(sorted(rest + [6]))))
    return same, different, outside


def independent(rate, t, u, g, stock_depth, triple_depth):
    n, d = rate.as_integer_ratio()
    T,U,G = [int(x*UNIT) for x in (t,u,g)]
    p = F(2)/(2+rate)
    single = max(F(6)/rate, 60/(6+rate), 30*(6+rate)/(rate*(18+rate)))
    several = 6*single/(6+rate)

    @cache
    def stock(groups, depth):
        weight = sum(groups) - 2*len(groups)
        raw = ceil((single if len(groups)==1 else several)*UNIT)
        if any(z != 4 for z in groups):
            raw = min(raw, 5*UNIT//2)
        if weight >= 38:
            return min(raw, ceil(UNIT*single*F(4,5)**(weight-20)))
        if depth == 0:
            return raw
        a = sum(groups)
        same, different, outside = menus(groups)
        low_num, slope = 0, 0
        for count, new in same + different:
            if new:
                low_num += count * stock(new,depth-1)
            else:
                low_num += count*(a+4)*UNIT
                slope += count*UNIT
        slope += sum(count*stock(new,depth-1) for count,new in outside)
        return min(raw,max(ceiling(d*low_num,(a-1)*(d*a+n)),
                           ceiling(d*slope,2*d*a+n)))

    def protection(groups):
        return min(U,F(G,UNIT)*stock(tuple(sorted(groups)[-4:]),stock_depth))

    @cache
    def triple(groups, k, depth):
        fallback = ceil(p*U) if k==1 else ceil(6*max(U+p*T,T+p*U)/(6+rate))
        if depth == 0:
            return fallback
        a = sum(groups)
        low_host = max(k+1,k+a)
        low_host += low_host % 2
        slack = low_host-k-a
        def cont(new, remaining=k):
            return triple(new[-3:],remaining,depth-1)
        def new_four(new):
            return ceil(protection(new)) + (ceil(p*T) if k==3 else 0)
        intercept = k*(k-1)*(T+cont(groups,1)) if k==3 else 0
        slope = 2*k*new_four(groups+(6,))
        same, different, outside = menus(groups)
        intercept += sum(count*cont(new) for count,new in same+different)
        for count,new in outside:
            intercept += k*count*new_four(new)
            slope += count*cont(new)
        fixed = (k+a)*(k+a-1)
        changing = 2*(k+a)
        low = ceiling(d*(intercept+slack*slope),
                      d*(fixed+slack*changing)+n*(low_host-1))
        limit = ceiling(d*slope,d*changing+n)
        return min(fallback,max(low,limit))

    def V(k,*groups):
        return triple(tuple(sorted(groups)),k,triple_depth)

    # Denominators are whole-family first, second, third and fourth services.
    A = 1+rate/6
    B = A*(1+rate/10)
    H = 1/(B*(1+rate/14))
    D = 153+17*rate/2
    eighteen = ((45*B+43*A+66+1+120*p)*T
                +24*protection((5,6))+36*protection((4,5,5,6))
                +32*p*U+61*22*U/(22+rate))/D
    reserve = min(2*p*U+12*T/(28+5*rate),
                  max(4*(1+p)*T/(4+rate),
                      (12*((1+p)*T+U)+32*V(3,6))/(44+7*rate),
                      8*V(3,6)/(8+rate)))
    opened = T+V(1,5,6)
    # Enumerate absolute unordered pairs in each of the three actual 14s.
    def after(second,i,j):
        if second == "receipt":
            if j < 4:
                return eighteen
            if i < 4:
                return V(3,6) if j < 8 else V(3,4,5,6)
            return F(3,7)*B*T+reserve
        if second == "old":
            if j < 2:
                return 3*T+U
            if i < 2:
                return opened
            if (i-2)//6 == (j-2)//6:
                return eighteen
            return protection((5,5,6))+p*T
        if j < 3:
            return opened
        if i < 3:
            return p*T+(protection((4,6,6)) if j<8 else protection((5,5,6)))
        if j < 8:
            return V(3,6)
        if i >= 8:
            return V(3,5)
        return V(3,4,5,6)

    amounts = [sum(after(kind,i,j) for i,j in combinations(range(14),2))/91
               for kind in ("receipt","old","cross")]
    six = H*(F(24,455)+sum(v*z for v,z in zip(amounts,(15,6,24)))/(45*UNIT))
    exception = F(12)/(126+13*rate)
    total = exception+p/2*max(1+u,t+12*(1+u)/(12+rate))
    internal = p/2*max(u,t+12*u/(12+rate))
    print("rate, general, T needed, internal",rate,total,six,internal)
    print("decimal general, T, K", *(float(z) for z in (total,six,internal)))
    print("triple V3(6), V3(4,5,6), V3(5), V1(5,6)",
          V(3,6),V(3,4,5,6),V(3,5),V(1,5,6))
    assert total <= g
    if stock_depth==44:
        assert six <= t
    stock.cache_clear()
    triple.cache_clear()
    menus.cache_clear()


if __name__ == "__main__":
    rates = {"2": ("2",".2",".315",".412"), "1.4": ("1.4","1","1.4","1.010"),
             "1.2": ("1.2","8","10.7","5.91")}
    independent(*(F(v) for v in rates[argv[1]]), *(int(j) for j in argv[2:]))
