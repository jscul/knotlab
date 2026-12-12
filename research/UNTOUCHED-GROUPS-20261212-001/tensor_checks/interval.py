"""Exact finite check of the projection bounds by assembling all local occupancies."""
from collections import defaultdict
from projections import bounds


def one():
    # Exhaust every subset of the four possible flips, indexed by a pair of bits.
    possible = set()
    for mask in range(16):
        s = {k for k in range(4) if mask & (1 << k)}
        a, b = (sum(x ^ v in s for x in s) // 2 for v in (1, 2))
        possible.add((len(s), a, b, int(len(s) == 4)))
    return possible


def verify(states, scale):
    feasible = defaultdict(set)
    for m, a, b, q in states:
        feasible[scale*m, scale*a, scale*b].add(scale*q)
    for counts, values in feasible.items():
        lo, hi = bounds(*counts)
        assert values == {k for k in range(lo, hi+1) if k % scale == 0}
    return len(feasible)


def main(limit):
    states = {(0,0,0,0)}
    choices = one()
    for k in range(1, 1+limit):
        states = {(m+w, a+x, b+y, q+z) for m,a,b,q in states for w,x,y,z in choices}
        if not (k & (k-1)) and k >= 2:
            # An n-letter parity class has 2^(n-3) orbits. In a complement-
            # symmetric table, take one from each pair of distinct orbits.
            n = k.bit_length() + 2
            print(n, "letters", verify(states, 1), "feasible (m,a,b) triples")
            if (n+1) % 2 == 0:
                print(n+1, "letters with complement", verify(states, 2), "triples")


if __name__ == '__main__':
    import sys
    main(4 if '--pilot' in sys.argv else 16)
