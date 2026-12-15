"""Upper account for private work in a three-input piece before a four is bought."""
from collections import Counter
from fractions import Fraction as F
from functools import cache
from stock import SCALE, up


def price_triple(rate, six, coupled, general, exposure, steps):
    nr, dr = rate.as_integer_ratio()
    paid = 2/(2+rate)
    post1 = up(paid*coupled)
    post3 = up(6/(6+rate) * max(six+paid*coupled,coupled+paid*six))

    @cache
    def charge(groups, k, n):
        fallback = post1 if k == 1 else post3
        if not n:
            return fallback
        a = sum(groups)
        counts = Counter(groups)
        def look(active, loose=k):
            keep = tuple(sorted(active,reverse=True)[:3])
            return charge(keep, loose, n-1)
        def four(active):
            # Selecting a subset of the confirmed groups is legitimate.
            take = sorted(active, reverse=True)[:4]
            value = min(coupled, up(general*exposure(take),SCALE))
            return value + (up(paid*six) if k==3 else 0)
        fixed_count = k*(k-1)
        fixed_value = fixed_count*(six+look(groups,1)) if k==3 else 0
        exterior_count = 2*k
        exterior_value = 2*k*four(list(groups)+[6])
        for size, count in counts.items():
            rest = list(groups)
            rest.remove(size)
            shortened = [size-1] if size>3 else []
            both = count*size*(size-1)
            fixed_count += both
            fixed_value += both*look(rest)
            single = 2*count*size
            fixed_count += single*k
            fixed_value += single*k*four(rest+shortened+[6])
            exterior_count += single
            exterior_value += single*look(rest+shortened+[6])
            for other, number in counts.items():
                if other < size or (other==size and number==1):
                    continue
                extra = rest.copy()
                extra.remove(other)
                if other>3:
                    extra.append(other-1)
                pair = count*size*other*(number-(other==size))*(1 if other==size else 2)
                fixed_count += pair
                fixed_value += pair*look(extra+shortened+[6])
        # The odd three-input piece has at least one free terminal letter.
        # The loose originals and all the tracked slots share the active part.
        minimum = max(k+1, k+a)
        minimum += minimum % 2
        near = up(dr*(fixed_value+(minimum-k-a)*exterior_value),
                  dr*(fixed_count+(minimum-k-a)*exterior_count)+nr*(minimum-1))
        far = up(dr*exterior_value, dr*exterior_count+nr)
        return min(fallback,max(near,far))
    return lambda groups,k: charge(tuple(sorted(groups,reverse=True)[:3]),k,steps)


def six_price(rate, six, coupled, general, exposure, triples):
    p=2/(2+rate)
    a=(6+rate)/6
    b=(10+rate)*a/10
    H3=14/(14+rate)/b
    den=153+17*rate/2
    c=six*((45*b+28*a)+(15*a+66))/den
    # Next uses of the 18 determine when a new original pair can still pay.
    c += (1+120*p)*six/den
    # First formation of a four. A 10-by-6 cross makes the new four now.
    # Of these 60 pairs, 24 in the old four leave the opposite five;
    # 36 in the first issue leave four, five, five.
    def protected(xs):
        return min(coupled,F(general*exposure(xs),SCALE))
    w1=protected((5,6))
    w2=protected((4,5,5,6))
    # A 2-by-16 cross leaves a singleton required for a later four.
    # The other 61 choices all postpone the four by at least one service.
    c += (24*w1+36*w2+32*p*coupled+61*22/(22+rate)*coupled)/den
    # First R touch with four virgins. Without an even Y there can be no
    # four, and the first touch must double. If Y is still viable and
    # flexible, it contributes at least four raw flippers in that same part.
    rr=(1+p)*six+coupled
    ry=triples((6,),3)
    reduced=max(4/(4+rate)*(1+p)*six,
                (12*rr+32*ry)/(44+7*rate),
                8*ry/(8+rate))
    loose=min(2*p*coupled+12*six/(28+5*rate),reduced)
    # After a second private service on the first issue the four others must
    # double at their first touch or that private two can never be fixed.
    y=(6*c + 16*triples((6,),3) + 24*triples((4,5,6),3)
       +45*(F(3,7)*b*six+loose))/91
    w456,w556=protected((4,6,6)),protected((5,5,6))
    e=six+triples((5,6),1)
    old=(30*c+36*(w556+p*six)+24*e+(3*six+coupled))/91
    cross=(15*(w456+p*six)+18*(w556+p*six)+3*e
           +10*triples((6,),3)+15*triples((5,),3)+30*triples((4,5,6),3))/91
    return H3*(F(24,455)*SCALE+(15*y+6*old+24*cross)/45)
