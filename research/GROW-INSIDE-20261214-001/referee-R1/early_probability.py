"""Exact early probabilities. Work only on payments inside the selected condition.

An unordered pair in a part of size s has plain probability 2 / [N (s-1)].
Surviving names issued together can be interchanged while fixing a given tape
of earlier payments. A tie between widest blocks would require auditing the
presentation's tie-break before relying on this reduction. Reject such states.
"""
import argparse
import json
import sys
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
from math import comb
from pathlib import Path
from time import monotonic

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'DEEP-PARTS-20261214-001' / 'referee-R1'))
from draw import record_step
from law import seed_part


def widest(parts):
    entries = [(len(f.names),f.word_count,pi,f) for pi,part in enumerate(parts)
               for b in part.blocks for f in b.factor() if f.joint]
    stored = [(len(b.names),b.word_count,pi,b) for pi,part in enumerate(parts)
              for b in part.blocks if len(b.groups)>1 and
              (any(len(g)>1 for g in b.groups) or not b.plain_mixed)]
    assert bool(stored) == bool(entries)
    if entries:
        top = max((w, n) for w,n,_,_ in entries)
        winners = [(pi,f) for w,n,pi,f in entries if (w,n) == top]
        if len(winners) > 1:
            # If divided equal conditions do occur, the instrument takes the first in list order.
            # Disable symmetry shortcuts in that case until their impact can be checked in full.
            raise ValueError('multiple widest conditions')
        archived = max(stored, key=lambda item: item[:2])
        assert (archived[2],archived[3].root,archived[3].groups) == (
            winners[0][0],winners[0][1].root,winners[0][1].groups)
        return winners[0]
    return None


def update(parts, pi, x, y, first):
    return tuple(p for i,p in enumerate(parts) if i != pi) + tuple(
        record_step(parts[pi], x, y, tuple(range(first,first+6))))


def pay_choices(names, grouped):
    if not grouped:
        yield from ((a,b,1) for a,b in combinations(sorted(names),2))
        return
    classes = defaultdict(list)
    for name in sorted(names):
        classes[(name-9)//6 if name >= 9 else -1].append(name)
    for i,j in combinations_with_replacement(classes,2):
        left,right = classes[i],classes[j]
        if i == j:
            if len(left) >= 2:
                yield left[0],left[1],comb(len(left),2)
        else:
            yield left[0],right[0],len(left)*len(right)


def distribution(depth, grouped):
    start = monotonic()
    parts = update((seed_part(),),0,1,2,9)
    parts = update(parts,next(i for i,p in enumerate(parts) if 3 in p.names),3,4,15)
    prefix = [Fraction(0)]*depth
    loss = [Fraction(0)]*depth
    visited = [0]*depth

    def visit(parts, paid_count, plain, inside):
        visited[paid_count] += 1
        selected = widest(parts)
        if selected is None:
            loss[paid_count] += inside
            return
        pi,block = selected
        w = len(block.names)
        N = sum(len(p.names) for p in parts)
        assert N == 16 + 4*paid_count
        unit = Fraction(2,N*(len(parts[pi].names)-1))
        count = comb(w,2)
        prefix[paid_count] += plain*unit*count
        if paid_count+1 < depth:
            choices = list(pay_choices(block.names, grouped))
            assert sum(m for _,_,m in choices) == count
            for x,y,m in choices:
                result = update(parts,pi,x,y,21+6*paid_count)
                visit(result,paid_count+1,plain*unit*m,inside*Fraction(m,count))

    visit(parts,0,Fraction(1),Fraction(1))
    return {'prefix': [str(p) for p in prefix], 'prefix_decimal': [float(p) for p in prefix],
            'inside_dissolves_at_birth': {i: str(loss[i]) for i in range(1,depth)},
            'states_evaluated': visited, 'elapsed_seconds': round(monotonic()-start,3)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('depth',type=int); parser.add_argument('--literal-pairs',action='store_true')
    args = parser.parse_args()
    print(json.dumps(distribution(args.depth,not args.literal_pairs),indent=2))
