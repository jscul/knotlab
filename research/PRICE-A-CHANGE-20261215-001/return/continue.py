"""Upper credit on the sixteen at every rank, in units of 10^-10.

The rate removed is 10/3. Modified from TWO-RETURNS-20261215-001/pair/pool.py. See continue.md for the physical predicates.
"""
from functools import cache
from sys import argv

SCALE = 10**10
RETAIN = 2
L_SIZES = (5, 9, 13, 1)


def bound(end, accept_survival=False, stop_when_spent=False):
    """Score C spent at end, or any survival at end for the tail."""
    @cache
    def credit(j, i, c, groups):
        if stop_when_spent and j >= stop_when_spent and c == 0:
            return SCALE
        if j == end:
            return SCALE * int(accept_survival or c == 0)
        b = L_SIZES[i]
        n = 16 + 4*j
        a = sum(groups) + max(c, 0)

        def after(mark, sizes):
            retained = tuple(sorted(sizes, reverse=True)[:RETAIN])
            return credit(j+1, i, mark, retained)

        def cross(*touched):
            rest = list(groups)
            for size in touched:
                rest.remove(size)
            return rest + [size-1 for size in touched if size > 3] + [6]

        # Start at the unchanged-summary value on all surviving payments.
        # Correct for each other class using its numerator over b+h.
        same = after(c, groups)
        private_l = same if i == 3 else credit(j+1, i+1, c, groups)
        fixed = b*(b-1)*(private_l-same)
        outside = 0  # correction per untracked H member
        marked = 0   # additional correction for a loose C member inside
        if c > 0:
            # Positive c means C is itself tracked as a mixed group.
            # A double leaves c-2 loose. A single at three leaves two loose.
            shortened = -2 if c == 3 else c-1
            fixed += c*(c-1)*(after(2-c, groups)-same)
            outside += 2*c*(after(shortened, cross())-same)
        for index, size in enumerate(groups):
            rest = list(groups)
            rest.remove(size)
            fixed += size*(size-1)*(after(c, rest)-same)
            for other in groups[:index]:
                fixed += 2*size*other*(after(c, cross(size, other))-same)
            hit = cross(size)
            if c > 0:
                fixed += 2*size*c*(after(shortened, hit)-same)
            outside += 2*size*(after(c, hit)-same)
            if c < 0:
                marked += 2*size*(after(c+1, hit)-after(c, hit))

        loose = max(-c, 0)
        one = after(c+1, groups)-same if loose else 0
        two = after(c+2, groups)-same if loose >= 2 else 0
        result = 0
        for u in range(loose+1):
            detached = loose-u
            low = max(2, a+u+(a+u)%2)
            high = n-b-1-detached-detached%2
            if low > high:
                continue
            bonus = 2*detached*one
            if detached > 1:
                bonus += detached*max(0, two-2*one)
            for h in (low, high):
                num = ((n-2)*same+bonus)*(h+b) - 2*b*h*same
                num += fixed + (h-a)*outside + u*marked
                num += u*(u-1)*two + 2*u*(h-a-u)*one
                # Divide by (n - 10/3)(h+b), rounded up.
                result = max(result, -((-3*num)//((3*n-10)*(h+b))))
        return min(SCALE, result)

    answer = credit(0, 0, 6, (4,))
    credit.cache_clear()
    return answer


if __name__ == "__main__":
    end = int(argv[1]) if len(argv)>1 else 64
    if len(argv) > 2:
        import sys
        sys.setrecursionlimit(4096)
        print('surviving', end, 'or spending from', argv[2], bound(end, True, int(argv[2])))
        sys.exit()
    early = [bound(j) for j in range(end)]
    late = bound(end, True)
    print("Scale", SCALE, "maximum before", end, max(early),
          "at", early.index(max(early)), "every later index", late)
    print(early)
