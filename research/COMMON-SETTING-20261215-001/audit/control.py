"""Sum independent boundary fillings for the particular four named changes."""

import argparse
from fractions import Fraction
from itertools import product
from time import perf_counter


def terminal_counts():
    # A leaf sends 1+parity(six) through the opposing link.
    z, o = 32, 30
    for _ in range(2):
        # At its four-place site, even nonzero is required; then oppose its output.
        z, o = 3*z*z*o + o**3, 3*z*o*o
    return z, o


def central(first, second):
    if not first and not second:
        return None
    return int(first != second)


def compare(large_count, same):
    terminals = terminal_counts()
    counts = {'exchange': [0,0,0], 'both_flips': [0,0,0]}
    loss = mass = 0
    # Keep the full touched triple and both loose pairs, the parity of its untouched
    # three triples, the entire untouched four-five parity and the deep terminal bit.
    for a, other_a, trip, rest, fives, u, v, deep, other_zeros in product(
            range(2), range(2), range(8), *([range(2)]*6)):
        def allowed(x, bits, left_large, right_large):
            if bits in (0, 7):
                return False
            triples = (bits.bit_count() % 2) ^ rest
            left_arm, right_arm = (triples, fives) if same else (fives, triples)
            lc = central(x ^ other_a, left_arm)
            rc = central(right_arm, deep)
            return (lc is not None and rc is not None
                    and int((lc ^ rc) == 0) + int(left_large == right_large) + other_zeros == 1)
        if not allowed(a, trip, u, v):
            continue
        # The other large-site parities have no zero or one zero in any valid base.
        # Each parity has two loose-pair orientations. The remaining mixed arms are
        # balanced and untouched. All these common factors cancel in loss/mass.
        weight = terminals[deep] * ((large_count - 1) if other_zeros else 1)
        mass += weight
        loss += weight * (a != (trip & 1) and not allowed(a^1, trip^1, u, v))
        p = allowed(a^1, trip, u^1, v)
        q = allowed(a, trip^1, u, v^1)
        if p and q:
            joint = allowed(a^1, trip^1, u^1, v^1)
            for key in counts:
                if key == 'exchange' and (a == u or trip & 1 == v):
                    continue
                counts[key][0] += weight
                counts[key][1 + (not joint)] += weight
    assert mass > 0
    flags = {k:tuple(x > 0 for x in v) for k,v in counts.items()}
    assert all(bits == (True, not same, same) for bits in flags.values())
    return str(Fraction(loss, mass)), flags


if __name__ == '__main__':
    args = argparse.ArgumentParser()
    args.add_argument('--pilot', action='store_true')
    opts = args.parse_args()
    start = perf_counter()
    print('terminal odds', Fraction(*terminal_counts()))
    for size in ([4] if opts.pilot else [20, 21]):
        for same in ([True] if opts.pilot else [True, False]):
            print(size, same, compare(size,same))
    print('elapsed seconds', round(perf_counter() - start, 4))
