"""Allow either member of the upper 'both' pair to supply each of the four clauses."""
import argparse
import json
from collections import Counter
from itertools import combinations, product
from time import perf_counter

from overlap import triples
from upper_readings import HERE, cells


def covers(clauses, operations):
    either = [i for i, op in enumerate(operations) if op == 'either']
    both = [i for i, op in enumerate(operations) if op == 'both']
    partners = {i:{j:set() for j in both} for i in either}
    for t in clauses:
        j = next(i for i in t if i in both)
        a,b = sorted(set(t)-{j})
        partners[a][j].add(b)
        partners[b][j].add(a)
    for x, x2 in combinations(either, 2):
        for y, y2 in combinations(both, 2):
            zset = ((partners[x][y] | partners[x2][y]) & (partners[x][y2] | partners[x2][y2])) - {x,x2}
            for z, z2 in combinations(sorted(zset),2):
                raw_match = [tuple(a for a in (x,x2) if b in partners[a][j]) for j,b in product((y,y2), (z,z2))]
                # Each member must do something the other member cannot cover.
                if (x,) in raw_match and (x2,) in raw_match:
                    yield ((x,x2),(y,y2),(z,z2)), raw_match


def search(n):
    _, clauses, desc, cols, whole = triples(n,False)
    stats = Counter()
    examples = []
    for groups, assignment in covers(clauses, [op for _,op in desc]):
        stats['six upper functions with a four-clause cover using both members essentially in its clause list'] += 1
        v = [[cols[desc[i]] for i in pair] for pair in groups]
        top = [v[0][0] & v[0][1], v[1][0] | v[1][1], v[2][0] | v[2][1]]
        if [bool(x) for x in cells(whole,top)] != [True]*7+[False]:
            continue
        stats['full seven-word top image'] += 1
        if not all(a & top[1] & top[2] for a in v[0]):
            continue
        stats['both top members needed on allowed states'] += 1
        if any(any(not any(f & cell and ~f & cell for cell in cells(whole,[cols[desc[j]] for j in t]))
                   for f in top) for t in clauses):
            continue
        stats['no top reading determined by any of the qualifying upper triples'] += 1
        if len(examples) < 3:
            examples.append({'three pairs of upper functions, top both first':
                             [[desc[i] for i in pair] for pair in groups],
                             'member of first group for each clause':[[groups[0].index(i) for i in w] for w in assignment]})
    return {'counts':stats,'examples':examples}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--pilot',action='store_true')
    args=ap.parse_args()
    # Deliberate three-to-one cover with the mixed top operations.
    fixture={(0,2,4),(0,2,5),(0,3,4),(1,3,5)}
    assert len(list(covers(fixture,('either','either','both','both','either','either'))))==1
    assert all(not list(covers(fixture-{t},('either','either','both','both','either','either'))) for t in fixture)
    t=perf_counter()
    first=search(8)
    print('pilot eight knots',round(perf_counter()-t,5),flush=True)
    if args.pilot:
        return
    rows={8:first}
    for n in (9,10,11):
        rows[n]=search(n)
        print(n,rows[n]['counts'],flush=True)
    (HERE/'nonalternating.json').write_text(json.dumps(rows,indent=2)+'\n')

if __name__ == '__main__':
    main()
