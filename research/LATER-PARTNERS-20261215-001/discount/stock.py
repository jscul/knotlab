"""Upper price in G units, with general independent expiration."""
from collections import Counter
from fractions import Fraction as F
from functools import cache

SCALE = 10**8


def up(n, d=1):
    return -(-n // d)


def price_groups(rate, steps):
    nr, dr = rate.as_integer_ratio()
    maximum = max(F(6, 1)/rate, 60/(6+rate), 30*(6+rate)/(rate*(18+rate)))
    any_groups = up(SCALE * maximum)
    several = up(SCALE * 6*maximum/(6+rate))

    @cache
    def fee(groups, depth):
        weight = sum(groups) - 2*len(groups)
        raw = min(any_groups if len(groups) == 1 else several,
                  5*SCALE//2 if any(n != 4 for n in groups) else any_groups)
        if weight >= 38:
            return min(raw, up(SCALE * maximum * F(4,5)**(weight-20)))
        if depth == 0:
            return raw
        population = sum(groups)
        counts = Counter(groups)
        part = large = 0
        for size, count in counts.items():
            remaining = list(groups)
            remaining.remove(size)
            double_rate = count*size*(size-1)
            if remaining:
                part += double_rate * fee(tuple(remaining), depth-1)
            else:
                part += double_rate * (population+4)*SCALE
                large += double_rate*SCALE
            shortened = [size-1] if size>3 else []
            large += 2*size*count*fee(tuple(sorted(remaining+shortened+[6])), depth-1)
            for other, number in counts.items():
                if other < size or (other == size and number == 1):
                    continue
                rest = remaining.copy()
                rest.remove(other)
                if other > 3:
                    rest.append(other-1)
                pair_rate = count*size*other*(number-(other==size))*(1 if other==size else 2)
                part += pair_rate*fee(tuple(sorted(rest+shortened+[6])), depth-1)
        return min(raw, max(up(dr*part,(population-1)*(dr*population+nr)),
                            up(dr*large,dr*2*population+nr)))
    return lambda groups: fee(tuple(sorted(groups)), steps)
