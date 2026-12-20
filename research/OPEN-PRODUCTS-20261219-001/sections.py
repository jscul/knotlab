"""Whole-word check of ordinary products, up to permutations within each issue."""
import argparse
from itertools import product
from collections import Counter


def patterns(n):
    choices = [(i, j, required)
               for i, j in product(range(n+1), repeat=2) if i+j
               for required in range(1 + ((i+j) % 2 == 0))]

    def fill(a, b, start, parts):
        if a == b == 0:
            yield parts
        for p in range(start, len(choices)):
            i, j, req = choices[p]
            if i > a:
                break
            if j <= b:
                yield from fill(a-i, b-j, p, parts+((i, j, req),))
    yield from fill(n, n, 0, ())


def check(n, pilot):
    # X odd, Y odd, both at the same exterior, or only at separate ones.
    signs = [set() for _ in range(4)]
    mask = (1 << n) - 1
    for x, y in product(range(1, mask), repeat=2):
        signs[2*(x.bit_count() % 2) + y.bit_count() % 2].add(x | y << n)
    full = (1 << (1 << (2*n)))-1
    zero, xy, yx, one = [sum(1 << w for w in group) for group in signs]
    sections = [xy | yx, zero, one, zero | one]
    parity = {}

    def even(block):
        if block not in parity:
            low = block & -block
            if block == low:
                # Start with low ones, repeat the pattern doubling the period.
                v = (1 << low) - 1
                d = 2 * low
                while d < 1 << (2*n):
                    v |= v << d
                    d *= 2
            else:
                v = full ^ even(low) ^ even(block ^ low)
            parity[block] = v
        return parity[block]

    kinds = Counter()
    trials = 0
    for k, blocks in enumerate(patterns(n)):
        if pilot and k % pilot:
            continue
        a, b = 0, n
        masks = []
        for i, j, required in blocks:
            f = even(((1 << i)-1) << a | ((1 << j)-1) << b)
            masks.append((f, required))
            a += i
            b += j

        def visit(i, w):
            nonlocal trials
            if i == len(masks):
                trials += 1
                for j, sec in enumerate(sections):
                    if not found[j] and w & sec == w:
                        found[j] = True
                return
            f, required = masks[i]
            visit(i+1, w & f)
            if not required:
                visit(i+1, w & (full ^ f))
        found = [False] * 4
        visit(0, full)
        r, zz, oo, rich = found
        assert not zz or r
        assert not (r or zz or oo) or rich
        kinds[int(r), int(r or oo), int(rich)] += 1
    print(dict(width=n, stride=pilot or 1, tests=sum(kinds.values()),
               products=trials, success_small_prepared_rich=dict(sorted(kinds.items()))))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('width', type=int, choices=[4, 6, 8])
    p.add_argument('--stride', type=int, default=1)
    args = p.parse_args()
    check(args.width, args.stride)
