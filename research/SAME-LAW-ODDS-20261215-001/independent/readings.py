"""Existential queries on one common exterior followed by independent relational matching."""
from collections import Counter
from itertools import chain, combinations, combinations_with_replacement
from math import comb, prod

from relation import domain, orders, packed, partition, strides


def role_key(kind, ids):
    if kind == 0:                         # one unordered pair
        return (0, *sorted(ids))
    if kind == 1:                         # first place is the overlapping name
        return (1, ids[0], *sorted(ids[1:]))
    a, b = sorted(ids[:2]), sorted(ids[2:])
    return (2, *min(a, b), *max(a, b))    # two unordered disjoint pairs


def read_table(shape, raw):
    readings = {}
    table, steps = packed(raw), strides(shape)
    shifted = {}
    for k in (2, 3, 4):
        for ids in combinations_with_replacement(range(len(shape)), k):
            used = tuple(ids.count(i) for i in range(len(shape)))
            if any(d > n for d,n in zip(used,shape)):
                continue
            valid = domain(shape, used)
            offsets = [0]
            for i in ids:
                offsets += [o + steps[i] for o in offsets]
            sections = []
            for offset in offsets:
                if offset not in shifted:
                    shifted[offset] = table >> offset
                sections.append(shifted[offset])
            if k == 2:
                readings[role_key(0,ids)] = bool(valid & ((sections[0] & sections[3]) |
                                                         (sections[1] & sections[2])))
                continue
            # Each unordered choice of names has three placements of the arguments.
            for t in range(3):
                if k == 3:
                    endpoints = [u for u in range(3) if u != t]
                    slots = (t, *endpoints)
                    p, q = (1 << t) + (1 << endpoints[0]), (1 << t) + (1 << endpoints[1])
                else:
                    mate = t + 1
                    slots = (0, mate, *(u for u in range(1,4) if u != mate))
                    p = 1 + (1 << mate)
                    q = 15 ^ p
                key = role_key(k-2, tuple(ids[u] for u in slots))
                if key in readings:
                    continue
                readings[key] = any(valid & row & sections[b ^ p] & sections[b ^ q]
                                    & ~sections[b ^ p ^ q] for b,row in enumerate(sections))
    return readings


def signatures(shape, readings):
    """Profile of EACH name, counting only its positions in true S and I answers."""
    sums = [[0,0,0,0] for _ in shape]
    for k in (2,3,4):
        for ids in combinations_with_replacement(range(len(shape)), k):
            count = Counter(ids)
            ways = prod(comb(shape[i], z) for i,z in count.items())
            if not ways:
                continue
            if k == 2:
                if readings[role_key(0,ids)]:
                    for i in ids:
                        sums[i][0] += ways
            elif k == 3:
                for t,center in enumerate(ids):
                    outer = [item for j,item in enumerate(ids) if j != t]
                    if readings[role_key(1,(center,*outer))]:
                        sums[center][1] += ways
                        for i in outer:
                            sums[i][2] += ways
            else:
                for t in (1,2,3):
                    args = (ids[0], ids[t], *(ids[j] for j in (1,2,3) if j != t))
                    if readings[role_key(2,args)]:
                        for i in ids:
                            sums[i][3] += ways
    profiles = []
    for n,row in zip(shape,sums):
        assert all(value % n == 0 for value in row)
        profiles.extend([tuple(value // n for value in row)] * n)
    return tuple(sorted(profiles))


def exact_reading(groups, readings):
    """Recover all transposition classes of the READING, then try every residual permutation."""
    shape = tuple(map(len, groups))
    def twins(i, j):
        for key, answer in readings.items():
            kind, *args = key
            positions_j = [b for b,g in enumerate(args) if g == j]
            for a,g in enumerate(args):
                if g != i:
                    continue
                changed = args[:]
                changed[a] = j
                if len(positions_j) < shape[j]:
                    if readings[role_key(kind,changed)] != answer:
                        return False
                for b in positions_j:
                    changed[b] = i
                    if readings[role_key(kind,changed)] != answer:
                        return False
                    changed[b] = j
        return True

    blocks = partition(len(shape), twins)
    block_of = {i:b for b,block in enumerate(blocks) for i in block}
    sizes = tuple(sum(shape[i] for i in block) for block in blocks)
    combined = {}
    for (kind,*args), answer in readings.items():
        key = role_key(kind,tuple(block_of[g] for g in args))
        if key in combined:
            assert combined[key] == answer
        combined[key] = answer
    yes = [key for key,v in combined.items() if v]
    best = where = None
    for order in orders(sizes):
        index = {block:j for j,block in enumerate(order)}
        moved = tuple(sorted(role_key(kind,[index[g] for g in args]) for kind,*args in yes))
        if best is None or moved < best:
            best = moved
            where = tuple(tuple(sorted(chain.from_iterable(groups[i] for i in blocks[b])))
                          for b in order)
    return (tuple(sorted(sizes)),best), where


def verify_map(source_groups, source_readings, target_groups, target_readings, mapping):
    """Independent labelled check for one suggested match on all named S and I entries."""
    source = {n:i for i,group in enumerate(source_groups) for n in group}
    dest = {n:i for i,group in enumerate(target_groups) for n in group}
    assert set(mapping) == set(source) and set(mapping.values()) == set(dest)
    def check(kind,args):
        x = role_key(kind,[source[n] for n in args])
        y = role_key(kind,[dest[mapping[n]] for n in args])
        assert source_readings[x] == target_readings[y]
    for a,b in combinations(source,2):
        check(0,(a,b))
    for a,b,c in combinations(source,3):
        for order in [(a,b,c),(b,a,c),(c,a,b)]:
            check(1,order)
    for a,b,c,d in combinations(source,4):
        for order in [(a,b,c,d),(a,c,b,d),(a,d,b,c)]:
            check(2,order)
