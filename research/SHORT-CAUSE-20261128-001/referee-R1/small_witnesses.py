"""Read two small hand-built bases and recheck a prior finite bond-distance excess."""
import itertools
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'tools'))
from knotlab.knots import check_knot
from knotlab.relations import Relation

from disc_scope import short_cycles
from null_sample import Projections, distances


def read(knots):
    vertices = sorted({v for t in knots for v in t})
    names = [str(v) for v in vertices]
    relation = Relation.from_predicate(names, lambda s: all(
        len({s[str(v)] for v in t}) == 2 for t in knots))
    d = distances(knots)
    bonds = []
    constrained_pairs = []
    for k in range(1,len(vertices)+1):
        for f in itertools.combinations(vertices,k):
            cols = tuple(str(v) for v in f)
            r = relation.project(cols)
            if k < 3:
                if not r.is_full():
                    constrained_pairs.append(f)
            elif check_knot(r,cols[:-1],cols[-1]).is_knot:
                bonds.append(f)
    hist = Counter()
    pairs = []
    for x,y in itertools.combinations(vertices,2):
        b = min((len(f)-1 for f in bonds if x in f and y in f),default=None)
        hist[d[x][y],b] += 1
        if d[x][y] >= 3:
            pairs.append({'pair':[x,y],'steps':d[x][y],'bond_distance':b})
    cycles = short_cycles(knots)  # also checks the disc-rule conditions on each group
    return {'knots':knots,'states':len(relation.rows),'short_cycles':{z:len(g) for z,g in cycles.items()},
            'faithful':not constrained_pairs and set(f for f in bonds if len(f)==3)==set(knots),
            'pairs_by_steps_and_bond_distance':[{'steps':s,'bond_distance':b,'pairs':n}
                                                for (s,b),n in hist.items()],
            'pairs_at_three_or_more':pairs,
            'shortcuts':sum(n for (s,b),n in hist.items() if b is not None and b<s+1)}


def prior_bonded_pair():
    """Decide every smaller candidate through this pair, then exhibit a least bond."""
    folder = HERE.parents[2]/'artifacts/RIM-EXCESS-20261118-001B'
    source = next(folder.glob('*/results.json'))
    ex = json.loads(source.read_text())['random']['example']
    triples = [[(x,y) if kind=='u' else (x+1,y+1), (x+1,y), (x,y+1)]
               for kind,x,y in ex['patch']]
    vertices = sorted({v for t in triples for v in t})
    knots = sorted(tuple(sorted(vertices.index(v) for v in t)) for t in triples)
    pair = tuple(vertices.index(tuple(v)) for v in ex['pair'])
    others = sorted(set(range(len(vertices)))-set(pair))
    steps = distances(knots)[pair[0]][pair[1]]
    assert not short_cycles(knots)
    co_knotted = {p for t in knots for p in itertools.combinations(t,2)}
    assert len(vertices)-len(co_knotted)+len(knots)==1
    reached = {knots[0]}
    while True:
        new = {t for t in knots if any(len(set(t)&set(q))>=2 for q in reached)}
        if new == reached:
            break
        reached = new
    assert len(reached)==len(knots)
    reader = Projections(knots)
    sizes = {}
    for size in range(2,len(vertices)+1):
        tested = 0
        for extra in itertools.combinations(others,size-2):
            tested += 1
            f = tuple(sorted(pair+extra))
            if any(t in reader.knots for t in itertools.combinations(f,3)) and size>3:
                continue
            if reader.full(f):
                continue
            if all(reader.full(f[:i]+f[i+1:]) for i in range(size)):
                reader.solver.delete()
                sizes[size] = tested
                return {'knots':knots,'pair':pair,'steps':steps,'bond_distance':size-1,
                        'least_bond':f,'candidates_by_size_through_first_bond':sizes}
        sizes[size] = tested
    raise AssertionError('archived finite excess needs a bond')


def main():
    growth = [(0,1,2),(0,2,3),(0,3,4),(0,4,5),(0,1,5),(1,2,6),(1,6,7)]
    prefixes = []
    for i,t in enumerate(growth):
        assert not i or any(len(set(t) & set(q))==2 for q in growth[:i])
        prefixes.append(read(growth[:i+1]))
    systolic = read([(0,1,2),(1,2,3),(2,3,4),(3,4,5)])
    assert all(p['faithful'] and p['shortcuts']==0 for p in prefixes)
    assert all(d['bond_distance']==d['steps']+1 for d in prefixes[-1]['pairs_by_steps_and_bond_distance'])
    finite = prior_bonded_pair()
    assert finite['bond_distance']==7 and finite['steps']==5
    (HERE/'small_witnesses.json').write_text(json.dumps({
        'one_five_knot_cycle_and_exact_bond_distances':prefixes,
        'systolic_patch_with_unbonded_three_step_pair':systolic,
        'systolic_patch_with_finite_bond_distance_excess':finite},indent=2)+'\n')


if __name__ == '__main__':
    main()
