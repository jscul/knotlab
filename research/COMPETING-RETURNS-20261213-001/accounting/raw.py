"""Upper bounds on actual payments, giving a separated pair full price."""
from fractions import Fraction as F
from math import comb
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE / folder) for folder in ("price", "structure")]
import count
import last
import sixteen


def guarded():
    # Same three-list averaging as count.py, now with pair price one.
    count.bound.cache_clear()
    count.guarded_bound.cache_clear()
    count.V = count.rewards(F(1))
    branches = ((30, ((-6, -1, 5), (4, 6), (6,))),
                (10, ((-6, -1, 3, 6), (6,), (6,))),
                (5, ((-6, 4, 6), (6,), (6,))))
    return sum(F(ways, 276) * count.guarded_bound(count.canonical(groups), 6)
               for ways, groups in branches)


def red():
    v = count.rewards(F(1))
    prices = {2: 1 + v[6]/2}
    for r in (3, 4, 5):
        d = comb(r, 2)
        after_double = v[r-2] + v[6]*(1 + F(r+4, 4))
        prices[r] = max(F(d, d+15+6*r)*after_double, F(r, r+6)*prices[r-1])
    assert list(prices.values()) == [F(15,14), F(5,14), F(4,21), F(25,154)]
    return prices


def show(name, price):
    print(f"{name}: {price} = {float(price):.12f}")


if __name__ == "__main__":
    g = red()
    six = sixteen.fresh((6,), 0, 6)
    detached = sixteen.sixteen(8)
    twelve = (11*last.price(6, 240, 8, 16) + 12*last.price(6, 240, 24, 16))/23
    bills = {
        "immediate": F(108,276), "guarded": guarded(),
        "remaining red": (60*g[4] + 48*g[5])/276,
        "separate six": 72*six/276, "separate sixteen": 36*detached/276,
        "original twelve": twelve,
    }
    for name, value in bills.items():
        show(name, value)
    show("total", sum(bills.values()))
    assert sum(bills.values()) < F(860096, 10**6)
    mixture = (5*detached + 6*sixteen.sixteen(12))/11
    revised = sum(bills.values()) + 36*(mixture-detached)/276
    show("total using both exterior deadlines", revised)
    assert revised < F(854427, 10**6)
