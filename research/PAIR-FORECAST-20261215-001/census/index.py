#!/usr/bin/env python3
"""Group all rank-nine collision records into exact table and relation classes."""

from collections import defaultdict
from itertools import combinations
from pathlib import Path
import json


source = Path(__file__).with_name('collisions-nine.jsonl')
neighbors = defaultdict(set)
degree = {}
records = {}
edges = {}

for line, raw in enumerate(source.read_text().splitlines(),1):
    row = json.loads(raw)
    if not row.get('collision'):
        continue
    x,y = (json.dumps(code) for code in row['codes'])
    neighbors[x].add(y)
    neighbors[y].add(x)
    edges[frozenset((x,y))] = line
    records[line] = row
    for code, sizes in zip((x,y),row['sizes']):
        assert degree.setdefault(code,tuple(sizes)) == tuple(sizes)


orbits = []
remaining = set(neighbors)
while remaining:
    first = min(remaining)
    pending = [first]
    orbit = set()
    while pending:
        item = pending.pop()
        if item in orbit:
            continue
        orbit.add(item)
        pending.extend(neighbors[item])
    remaining -= orbit
    ids = {item:i+1 for i,item in enumerate(sorted(orbit))}
    classes = []
    unplaced = set(orbit)
    while unplaced:
        representative = min(unplaced)
        group = unplaced - neighbors[representative]
        assert all(not (a in neighbors[b]) for a,b in combinations(group,2))
        assert all(a in neighbors[b] for a in group for b in orbit-group)
        assert len({degree[item] for item in group}) == 1
        classes.append(dict(B=degree[representative],trees=sorted(ids[item] for item in group)))
        unplaced -= group
    pairs = []
    for a,b in combinations(sorted(orbit),2):
        line = edges.get(frozenset((a,b)))
        if line is not None:
            row = records[line]
            pairs.append(dict(line=line,trees=[ids[a],ids[b]],equal_B=row['equal_sizes'],
                              unequal_immediate_D=row['odds'][0][0]!=row['odds'][1][0]))
    orbits.append(dict(relation_classes=classes,pairs=sorted(pairs,key=lambda p:p['line'])))


all_pairs = [pair for orbit in orbits for pair in orbit['pairs']]
equal_b = [pair for pair in all_pairs if pair['equal_B']]
assert len(all_pairs) == len(records) == 30 and len(equal_b) == 10
assert sum(len(orbit['relation_classes'])-1 for orbit in orbits) == 17
by_size_excess = sum(
    len(orbit['relation_classes']) - len({tuple(cl['B']) for cl in orbit['relation_classes']})
    for orbit in orbits
)
assert by_size_excess == 10
class_pairs = sum(len(orbit['relation_classes'])*(len(orbit['relation_classes'])-1)//2 for orbit in orbits)
print(json.dumps(dict(raw_orbits_with_collision=len(orbits),both_raw_and_size_pairs=len(equal_b),
                      unequal_relation_class_pairs=class_pairs,
                      equal_size_immediate_D_separation=sorted(p['line'] for p in equal_b if p['unequal_immediate_D']),
                      orbit_index=orbits),indent=2))
