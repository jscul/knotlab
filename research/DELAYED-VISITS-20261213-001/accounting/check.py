"""Verify all three certificates with exact integers and rational numbers.

The four columns of the saved rows after size are F, I, U, V in units of
10^-11. Terminal entries use price(), not the unused U,V placeholders.
"""
import json
from fractions import Fraction as Q
from functools import cache
from math import comb
from pathlib import Path

S = 10**11
T = 32


@cache
def partitions(n, least=2):
    if n == 0:
        return ((),)
    return tuple((x, *rest) for x in range(least, n + 1, 2)
                 for rest in partitions(n-x, x))


def verify(cert):
    small, full, exact = cert["limit"], cert["full"], cert["exact"]
    a, b, k = (cert[x] for x in ("slope", "offset", "large"))
    rho = Q(cert["rho_per_thousand"], 1000)
    assert 0 < rho < 1 and min(a,b,k) > 0 and small < full < T
    rows = {n: tuple(v) for n, *v in cert["rows"]}
    assert set(rows) == set(range(2, T, 2))
    assert all(len(r) == 4 and min(r) >= 0 for r in rows.values())

    @cache
    def live(n, inside=False):
        return rows[n][int(inside)] if n < T else a*n-b

    def terminal(n):
        return (n == 10) if exact else (n <= small)

    @cache
    def price(n, inside=False):
        assert n <= small
        if exact and n == 10:
            return cert["ten_inside"] if inside else S
        return live(n, inside)/rho + S//10000

    @cache
    def pending(n, inside=False):
        if terminal(n):
            return price(n, inside)
        if n >= T:
            return n*S//10
        return rows[n][2+int(inside)]

    @cache
    def issue(n, inside=False):
        if n <= small:
            return price(n, inside)
        if n <= full:
            return pending(n, inside)
        return k*Q(3,10) if inside else k

    # Terminal prices recur, and the two linear tails apply from T on.
    assert live(T) > 0
    for n in range(2,T+1,2):
        for internal in ([False,True] if n >= 6 else [False]):
            if n <= small:
                p = price(n,internal)
                assert 0 < p <= n*S//10
                assert live(n,internal) <= rho*p
        assert live(n) + issue(n) <= a*n
        if n >= 6:
            assert live(n,True) <= live(n)
            assert T*(live(n) + issue(n,True)) <= T*a*(n+4) - (T+8)*b
    if not exact and small == 10:
        # A second account begins immediately, even on branches missing a visit.
        assert rho*Q(101,100) == Q(3737,4000)
        assert 512*Q(3737,4000)**100 < 1
        for n in range(12,T+1,2):
            for own in (False,True):
                reserve = live(n,own)/rho
                assert reserve >= S//10000
                ratio = 100*reserve/issue(n,own)
                assert 1 <= ratio <= 60*n
                if n <= 20:
                    assert ratio <= 512
        assert 100*a <= 60*rho*issue(T,True)
    if exact:
        for own, threshold in [(False,2),(True,20)]:
            assert (10*issue(22,own)*(26+4*(threshold-1))
                    < 22*26*S <= 10*issue(22,own)*(26+4*threshold))
    # Pending mass at large n uses the direct mass bound, not recursion
    # through a smaller tabulated value.
    external = internal = 0
    for n in range(2,T,2):
        normal, special = [], []
        for y in range(6,n+5,2):
            for rest in partitions(n+4-y):
                external += 1
                all_parts = (y,*rest)
                if not terminal(n):
                    assert n*sum(pending(c) for c in all_parts) <= (n+8)*pending(n)
                cost = sum(live(c) for c in all_parts)
                if (y > 6) + len(rest) >= 2:
                    cost += issue(y,True) + sum(issue(c) for c in rest)
                if n >= 16 and y == 8 and rest == (n-4,):
                    special.append(cost)
                else:
                    normal.append(cost)
        worst = max(normal)
        if special:
            assert len(special) == 1
            worst += Q(6*n//5,comb(n,2))*max(0,special[0]-worst)
        assert n*worst <= (n+8)*live(n), (full,n,float((n+8)*live(n)-n*worst),special)
        if n < 10:
            continue
        # Keep the old six and the new six intact. They may share a part.
        for room in range(0,n-7,2):
            for other in [None,*range(0,n-7-room,2)]:
                shared = other is None
                z = (12 if shared else 6) + room
                y = 0 if shared else 6+other
                for rest in partitions(n+4-z-y):
                    internal += 1
                    parts = ((y,) if y else ()) + rest
                    safe = Q(comb(n-6,2),comb(n,2))
                    if not terminal(n) and z > 6:
                        later = pending(z,True) + sum(pending(c) for c in parts)
                        assert safe*later <= pending(n,True)
                    cost = 0 if z == 6 else live(z,True)+sum(live(c) for c in parts)
                    if (room > 0) + (y > 6) + len(rest) >= 2:
                        cost += issue(z,shared) + (issue(y,True) if y else 0)
                        cost += sum(issue(c) for c in rest)
                    assert safe*cost <= live(n,True)
    print("exact" if exact else "at most", small, "through", full,
          "factor", rho, "cases", external, internal,
          "terminal minimum", min(price(n,i) for n in range(2,small+1,2)
                                  for i in range(1+(n>=6)))/S)


if __name__ == "__main__":
    assert __debug__, "run without -O"
    data = json.loads(Path(__file__).with_name("prices.json").read_text())
    assert [(r["exact"], r["limit"], r["full"]) for r in data] == [
        (True,10,20), (False,10,18), (False,12,14)]
    for row in data:
        verify(row)
