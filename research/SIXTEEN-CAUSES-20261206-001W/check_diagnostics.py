"""Check sparse width and majority diagnostics against finite reference definitions."""
from itertools import combinations, product
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tools"))
from knotlab.relations import Relation


def check(arity):
    names = tuple(f"v{i}" for i in range(arity))
    table = list(product((False, True),repeat=arity))
    all_cubes = []
    for point in range(len(table)):
        cubes = []
        for support in range(1 << arity):
            extend = sum(1 << other for other in range(len(table)) if (point ^ other) & support == 0)
            cubes.append((support.bit_count(), extend))
        all_cubes.append(sorted(cubes))
    checked = 0
    for count in range(1,5):
        for holes in combinations(range(len(table)),count):
            excluded = sum(1 << p for p in holes)
            allowed = (1 << len(table)) - 1 - excluded
            # To exclude each missing word, some defining clause must forbid a whole
            # subcube containing it. Forbidding one such subcube per word suffices.
            exact_width = max(next(width for width,cube in all_cubes[p] if not cube & allowed) for p in holes)
            rows = frozenset(row for i,row in enumerate(table) if allowed & 1 << i)
            relation = Relation(names,rows)
            assert relation.minimum_width() == exact_width
            majority_closed = all(tuple(x+y+z>=2 for x,y,z in zip(a,b,c)) in rows
                                  for a,b,c in combinations(rows,3))
            assert relation.is_majority_closed() == majority_closed
            checked += 1
    return checked


if __name__ == "__main__":
    for arity in (3,4):
        print(arity,check(arity),flush=True)
