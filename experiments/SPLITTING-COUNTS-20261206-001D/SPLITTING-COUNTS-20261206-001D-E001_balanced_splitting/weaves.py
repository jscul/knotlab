"""Integer neighborhood lower bounds and checked candidate groups for finite weaves."""
from itertools import product

import numpy as np


def expansion(length, used, increase):
    return min(length, used + increase) if used else 0


def section_profile(width, height, closed):
    """Minimize the proved lower bound over nonincreasing level counts, by group size."""
    n = width * height
    cap = 2 * n // 3
    half = n // 2
    unreachable = 10 * n + 20
    cost = np.full((height + 1, half + 1), unreachable, dtype=np.int32)
    parents = [None] * width
    grow = [expansion(height, x, 2 if closed else 1) for x in range(height + 1)]
    for x in range(min(half, height) + 1):
        cost[x,x] = (2 if closed else 1) * grow[x] - x
    for j in range(1,width):
        updated = np.full_like(cost,unreachable)
        choices = np.full_like(cost,-1,dtype=np.int16)
        for x in range(min(height,half)+1):
            target = updated[x,x:]
            parent = choices[x,x:]
            for previous in range(x,height+1):
                if closed and j == width-1:
                    add = -x
                else:
                    add = max(previous, grow[x])-x
                possible = cost[previous,:half+1-x] + add
                improved = possible < target
                target[improved] = possible[improved]
                parent[improved] = previous
        cost = updated
        parents[j] = choices
    best = n + 1
    chosen = None
    # A smaller group has at most (n-d)/2 members; the other group has at most cap.
    for a in range(half+1):
        last = int(np.argmin(cost[:,a]))
        boundary = int(cost[last,a])
        d = max(boundary, n-cap-a)
        if d <= n-2*a and d < best:
            chosen = (a,last)
            best = d
    a,last = chosen
    levels = [last]
    running = a
    for j in range(width-1,0,-1):
        value = int(parents[j][last,running])
        assert value >= last
        levels.append(value)
        running -= last
        last = value
    levels.reverse()
    assert sum(levels) == a
    return best, levels


def expected_pairs(names, closed, shear):
    # Outer section x, inner section y. The closed weave uses +1,+1;
    # the open patch uses +1,-1. Independently compare this set to the input.
    where = {tuple(label):i for i,label in enumerate(names)}
    h = max(p[0] for p in where) + 1
    w = max(p[1] for p in where) + 1
    assert len(where) == h*w and set(where) == set(product(range(h),range(w)))
    pairs = set()
    directions = [(1,0),(0,1),(1,1 if closed else -1)]
    for (x,y),u in where.items():
        for dx,dy in directions:
            xx,yy = x+dx,y+dy
            if closed:
                quotient,xx = divmod(xx,h)
                yy = (yy-quotient*shear) % w
            if (xx,yy) in where:
                pairs.add(tuple(sorted((u,where[xx,yy]))))
    return where, h, w, pairs


def bounds(names, graph_pairs, closed, shear=0):
    where,h,w,pairs = expected_pairs(names,closed,shear)
    assert pairs == set(graph_pairs), 'The physical co-knotted pairs do not match this certificate.'
    lower,levels = section_profile(w,h,closed)
    if not closed:
        # Prefixes of sections and of each section give a down-closed group.
        groups = [[where[x,y] for y,count in enumerate(levels) for x in range(count)]]
    else:
        groups = []
        order = sorted(range(h),key=lambda x:(min(x,h-x),x))
        sizes = [0]*h
        for rank,x in enumerate(order):
            sizes[x] = sum(rank<count for count in levels)
        # Different placements cannot improve the lower bound. Every upper is tested.
        for direction,rounding in product((-1,0,1),(0,1)):
            group = []
            for x,size in enumerate(sizes):
                signed = x if x*2<=h else x-h
                start = (direction*signed-size+rounding)//2
                group.extend(where[x,(start+j)%w] for j in range(size))
            groups.append(group)
        for axis in (0,1):
            groups.append([i for p,i in where.items() if p[axis] < (h if axis==0 else w)//2])
    return {'lower':lower, 'width':w, 'sections':h, 'closed':closed, 'shear':shear, 'levels':levels},groups
