"""Reversal census for signed local rows and three exact physical controls."""

import argparse
import json
import resource
import time
from collections import Counter, defaultdict
from itertools import combinations, product


def reversal_sums(rows, mask, i, j):
    return {((w >> i) ^ (w >> j)) & 1 for w in rows if w ^ mask in rows}


def census(max_degree):
    counts = Counter()
    for d in range(3,max_degree+1):
        words = range(1 << d)
        even = {w for w in words if w.bit_count() % 2 == 0}
        odd = set(words)-even
        full = (1 << d)-1
        examples = [('P even', even), ('P odd', odd), ('Q', {full ^ (1<<i) for i in range(d)})]
        if d >= 4:
            examples.append(('T', even-{0}))
        for k in range(4,d+1,2):
            examples.append(('C', even-{0, (1<<k)-1}))
        for kind,rows in examples:
            for i,j in combinations(range(d),2):
                mask = (1 << i) | (1 << j)
                obs = reversal_sums(rows,mask,i,j)
                expected = {1} if kind == 'Q' or (kind == 'C' and d == 4) else {0,1}
                assert obs == expected, (d,kind,i,j,obs)
                counts[kind] += 1
    return dict(counts)


def support(rows):
    fibers=defaultdict(set)
    for a,b,*outside in rows:
        fibers[tuple(outside)].add((a,b))
    w = {str(par):[list(ext) for ext, signs in fibers.items()
                   if {(0,par),(1,1^par)} <= signs] for par in (0,1)}
    return dict(rows=sorted(rows), same_exterior_even=w['0'], same_exterior_odd=w['1'])


def signatures(old, n, pairs):
    """Test every actual orientation of the paid slots in the old word."""
    keep = [i for i in range(n) if not any(i in pair for pair in pairs)]
    possible = set()
    for word in old:
        if any((word >> a)&1 for a,b in pairs):
            continue
        if all((word ^ sum(bit*((1<<a)|(1<<b)) for bit,(a,b) in zip(change,pairs))) in old
               for change in product(range(2), repeat=len(pairs))):
            remain = sum(((word >> i)&1) << j for j,i in enumerate(keep))
            issued = tuple(1 ^ ((word >> b)&1) for a,b in pairs)
            possible.add((remain,issued))
    return possible


def controls():
    mixed = [tuple(w for w in range(1,63) if w.bit_count()%2 == p) for p in (0,1)]
    seed = {w for w in range(1,255) if w.bit_count()%2 == 0}
    initial = signatures(seed,8,[(0,1)])
    first = {rem | (new << 6) for rem,(p,) in initial for new in mixed[p]}
    after = signatures(first,12,[(0,1)])
    # Six original names and the first actual issue in order. The second
    # double is on original names. The exterior is the four surviving originals.
    rows = {(int((rem>>4).bit_count()%2),b,int(rem & 15)) for rem,(b,) in after}
    physical = support(rows)
    assert len(physical['same_exterior_even']) == 6 and len(physical['same_exterior_odd']) == 8
    # Independent of its other factors, E6 can be issued from the seed
    # by the finalized four-cross preparation. Triple-double its actual six.
    three = {p for r,p in signatures(set(mixed[0]),6,[(0,1),(2,3),(4,5)])}
    assert three == {(0,0,1),(0,1,0),(1,0,0)}
    rigid = support(three)
    assert rigid['same_exterior_even'] == [] and rigid['same_exterior_odd'] == [[0]]
    adversary = {r for r in product(range(2),repeat=4) if sum(r)%2 == 0}
    adversary -= {(1,1,0,0),(0,0,1,1)}
    prepared = support(adversary)
    assert prepared['same_exterior_even'] == [] and len(prepared['same_exterior_odd']) == 2
    assert any((a,b)==(1,1) for a,b,c,d in adversary)
    prepared['actual_word_count'] = sum(
        len(mixed[a])*len(mixed[b])*len(mixed[c])*len(mixed[d]) for a,b,c,d in adversary)
    return dict(first_two_issued=physical, three_siblings=rigid, supplied_four_sixes=prepared)


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--degree',type=int,required=True)
    args=parser.parse_args()
    begin=time.monotonic()
    out=dict(maximum_degree=args.degree, origin_pair_types=census(args.degree), controls=controls())
    out.update(seconds=round(time.monotonic()-begin,4), peak_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print(json.dumps(out,indent=2,sort_keys=True))
