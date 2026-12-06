"""Integer lower bounds for balanced deletion in the two physical cubic rosters.

The holder incidence is verified separately in check.py. At first label t-m,
the slice has N_m=(m+1)(m+2)/2 holders. If x holders have the first color,
at least f_m(x)=min{q>=0 : q(q+1)/2 >= min(x,N_m-x)} shared names in that
slice are cut. Reflection across b+c=m extends its coloring to a square.
At most one color has a full row, since each full row reflects to a full
column. A color with no full rows that occupies r rows occupies r columns,
all mixed. It has at most r^2 entries and r fixed entries in the square,
hence at most r(r+1)/2 holders in the slice. There are at least 2r changes
in the square. Each cut in the slice appears exactly twice, so q>=r.

Between consecutive slices with y and x holders of the first color, every
one of the smaller slice's positions is matched and m+1 positions in the
larger slice are unmatched. At least max(0, y-x, x-y-(m+1)) shared names
are cut there. F_m(s,x) is the least sum of these slice and matching lower
bounds with s holders of the first color through slice m and x in slice m.
Start with F_0(0,0)=F_0(1,1)=0, assigning infinity to other pairs. Then

  F_m(s+x,x) = f_m(x) + min_y [F_{m-1}(s,y) + max(0,y-x,x-y-(m+1))].

Every holder with survivors has one survivor color. Any holder with no
survivors can be colored either way. Each holder introduced three names.
If h is the smaller holder count and M is the total, the other group must
lose at least 3(M-h)-2M=M-3h of its introduced names to meet the cap.
The lower bound is min_{0<=h<=floor(M/2)} max(M-3h,min_x F_t(h,x)).
"""

from collections import deque
import json
from math import comb, isqrt


def slice_lower(size, first):
    minority = min(first, size - first)
    q = (isqrt(8 * minority + 1) - 1) // 2
    return q + (q * (q + 1) // 2 < minority)


def matching_lower(previous, extra, infinity):
    """Minimize previous[y] plus the distance of y from [x-extra,x]."""
    distance = previous + [infinity] * extra
    for x in range(1, len(distance)):
        if distance[x - 1] + 1 < distance[x]:
            distance[x] = distance[x - 1] + 1
    for x in range(len(distance) - 2, -1, -1):
        if distance[x + 1] + 1 < distance[x]:
            distance[x] = distance[x + 1] + 1

    # distance[z] now equals min_y(previous[y] + |y-z|), clipped at infinity.
    # Each index enters and leaves the moving interval at most once.
    active = deque()
    lower = []
    for x, value in enumerate(distance):
        while active and active[0] < x - extra:
            active.popleft()
        while active and distance[active[-1]] >= value:
            active.pop()
        active.append(x)
        lower.append(distance[active[0]])
    return lower


def lower_bound(rounds, *, check_transfer=False):
    total = comb(rounds + 3, 3)
    half = total // 2
    infinity = 3 * total + 1
    # Every coloring cuts at most the total number of physical names, 3M.
    previous = [[0, infinity]]
    if half:
        previous.append([infinity, 0])
    entries = 0
    for m in range(1, rounds + 1):
        size = comb(m + 2, 2)
        extra = m + 1
        limit = min(half, comb(m + 3, 3))
        current = [[infinity] * (size + 1) for _ in range(limit + 1)]
        within = [slice_lower(size, x) for x in range(size + 1)]
        entries += len(previous) * (size + 1)
        for s, row in enumerate(previous):
            between = matching_lower(row, extra, infinity)
            if check_transfer:
                for x, value in enumerate(between):
                    literal = min(cost + max(0, y - x, x - y - extra)
                                  for y, cost in enumerate(row))
                    assert value == min(infinity, literal)
            for x in range(min(size, limit - s) + 1):
                if between[x] < infinity:
                    current[s + x][x] = between[x] + within[x]
        previous = current

    best = min(max(total - 3 * h, min(row)) for h, row in enumerate(previous))
    return {"rounds": rounds, "holders": total, "lower": best,
            "matching_table_entries": entries}


def check_small_slices():
    """Check the slice inequality directly on every coloring through m=3."""
    colorings = 0
    for m in range(4):
        positions = [(b, c) for b in range(m + 1) for c in range(m - b + 1)]
        index = {pair: i for i, pair in enumerate(positions)}
        pairs = [(1 << i) | (1 << index[other]) for i, (b, c) in enumerate(positions)
                 for other in ((b + 1, c), (b, c + 1)) if other in index]
        for coloring in range(1 << len(positions)):
            cut = sum((coloring & pair).bit_count() == 1 for pair in pairs)
            assert slice_lower(len(positions), coloring.bit_count()) <= cut
            colorings += 1
    return colorings


if __name__ == "__main__":
    checks = [lower_bound(t, check_transfer=True) for t in (3, 6)]
    print(json.dumps({"slice_colorings_checked": check_small_slices(),
                      "literal_recurrence_checks": checks,
                      "registered_rounds": [lower_bound(t) for t in (12, 28)]}, indent=2))
