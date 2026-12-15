#!/usr/bin/env python3
"""Exact raw disagreement census of the typed incidence trees."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import cached_property, lru_cache
from itertools import combinations, combinations_with_replacement
from math import comb, factorial, prod
from pathlib import Path
import argparse
import json
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / 'TWO-COUNTS-20261212-001' / 'tree'))
from trees import SEED, birth, legal, measure, tree_code


@lru_cache(maxsize=4096)
def measured(state):
    return measure(state)


def key(a, b):
    return (a, b) if a <= b else (b, a)


def living(trace):
    """Materialize one reachable tape and every live name's supplying knot."""
    groups = [list(range(1, 9))]
    paid = []
    for j, (i, k) in enumerate(trace):
        paid.append((groups[i].pop(0), groups[k].pop(0)))
        groups.append(list(range(9 + 6 * j, 15 + 6 * j)))
    return tuple(map(tuple, groups)), paid


def physical_classes(nodes, same):
    classes = []
    for node in nodes:
        for group in classes:
            if same(node, group[0]):
                assert all(same(node, other) for other in group)
                group.append(node)
                break
        else:
            classes.append([node])
    return tuple(map(tuple, classes))


@dataclass
class Profile:
    state: tuple
    names: tuple

    @cached_property
    def values(self):
        return measured(self.state)[0]

    @cached_property
    def mass(self):
        return measured(self.state)[1]

    @cached_property
    def roles(self):
        return {name: knot for knot, names in enumerate(self.names) for name in names}

    @cached_property
    def knots(self):
        return tuple(i for i, size in enumerate(self.state[0]) if size)

    def observed(self, x, y):
        numerator, denominator = self.values[key(x, y)][1]
        count, rem = divmod(self.mass * numerator, denominator)
        assert rem == 0
        return count

    def same_exchange(self, x, y):
        return x == y or self.values[key(x, y)][0][0] == 0

    def raw_twins(self, x, y):
        if x == y:
            return True
        a, b = key(x, y)
        for z in self.knots:
            if z in (a, b) and len(self.names[z]) == 1:
                continue
            if self.observed(a, z) != self.observed(b, z):
                return False
        return True

    @cached_property
    def clusters(self):
        return physical_classes(self.knots, self.raw_twins)

    @cached_property
    def classes(self):
        return tuple(tuple(name for knot in group for name in self.names[knot]) for group in self.clusters)

    @cached_property
    def exchanges(self):
        return tuple(tuple(tuple(name for knot in block for name in self.names[knot])
                           for block in physical_classes(group,self.same_exchange))
                     for group in self.clusters)

    @cached_property
    def raw(self):
        return tuple(tuple(
            self.observed(self.roles[left[0]], self.roles[right[0 if i != j else 1]])
            if i != j or len(left) > 1 else -1
            for j, right in enumerate(self.classes))
            for i, left in enumerate(self.classes))

    @cached_property
    def row_keys(self):
        labels = [(len(group), self.raw[i][i]) for i, group in enumerate(self.classes)]
        return tuple((labels[i], tuple(sorted((labels[j], self.raw[i][j])
                     for j in range(len(labels)) if j != i))) for i in range(len(labels)))

    @cached_property
    def signature(self):
        return tuple(sorted(self.row_keys))

    @cached_property
    def inner_factor(self):
        return prod(factorial(len(group)) for group in self.classes)

    @cached_property
    def parts(self):
        groups = physical_classes(self.knots, lambda a,b: a == b or legal(self.values[key(a,b)]))
        return tuple(sorted(sum(len(self.names[i]) for i in group) for group in groups))

    def swap_control(self):
        """Return every raw-twin class containing a pair with nonzero true exchange loss."""
        return [(self.names[a][0], self.names[b][0])
                for group in self.clusters for a,b in combinations(group,2) if not self.same_exchange(a,b)]

    def pair_value(self, a, b):
        i, j = self.roles[a], self.roles[b]
        u = self.values[key(i, j)]
        return u[:2], self.observed(i, j), legal(u)

    def after(self, a, b):
        i, j = self.roles[a], self.roles[b]
        assert legal(self.values[key(i, j)])
        names = tuple(tuple(n for n in group if n not in (a,b)) for group in self.names)
        n = len(self.names) - 1
        return Profile(birth(self.state, *key(i,j)), names + (tuple(range(9 + 6*n, 15 + 6*n)),))

    def component_size(self,name):
        i = self.roles[name]
        return 1 + sum(
            len(self.names[j]) - int(i == j) for j in self.knots
            if (i != j or len(self.names[i]) > 1) and legal(self.values[key(i,j)])
        )

    @cached_property
    def immediate_d(self):
        terms = defaultdict(Fraction)
        masses = Fraction()
        N = len(self.roles)
        for (i,j), stats in self.values.items():
            if not legal(stats):
                continue
            a,b = self.names[i][0],self.names[j][int(i == j)]
            s = self.component_size(a)
            size = self.after(a,b).component_size(9+6*(len(self.names)-1))
            num = comb(len(self.names[i]),2) if i == j else len(self.names[i]) * len(self.names[j])
            prob = Fraction(2*num,N*(s-1))
            terms[size] += prob
            masses += prob
        assert masses == 1
        chance = sum(weight*Fraction(30,(N+4)*(size-1)) for size,weight in terms.items())
        return str(chance), {size:str(weight) for size,weight in sorted(terms.items())}


def matches(x, y):
    """All quotient maps, with row signatures used only as necessary filters."""
    if x.signature != y.signature:
        return
    options = [[j for j,sig in enumerate(y.row_keys) if sig == row] for row in x.row_keys]
    order = sorted(range(len(options)), key=lambda i: len(options[i]))
    placed = {}
    unused = set(order)

    def advance(i):
        if i == len(order):
            yield tuple(placed[j] for j in range(i))
            return
        a = order[i]
        for b in options[a]:
            if b in unused and all(x.raw[a][p] == y.raw[b][q] for p,q in placed.items()):
                placed[a] = b
                unused.remove(b)
                yield from advance(i + 1)
                unused.add(b)
                del placed[a]
    yield from advance(0)


def named_map(x, y, mapping):
    return dict(ab for i,j in enumerate(mapping) for ab in zip(x.classes[i], y.classes[j]))


def allocations(size, space):
    if not space:
        if size == 0:
            yield ()
        return
    for used in range(max(0,size-sum(space[1:])), min(size,space[0])+1):
        for rest in allocations(size-used,space[1:]):
            yield (used,) + rest


def map_reps(x, y, mapping):
    """One map per double coset of true within-class permutations, weighted by its size."""
    if all(len(x.exchanges[i]) == len(y.exchanges[j]) == 1 for i,j in enumerate(mapping)):
        yield named_map(x,y,mapping), x.inner_factor
        return
    cells = tuple((x.exchanges[i],y.exchanges[j]) for i,j in enumerate(mapping))

    def tables(i, j, pool, assembled, denom):
        if i == len(cells):
            yield dict(assembled), numerator // denom
            return
        left, right = cells[i]
        if j == len(left):
            assert all(not row for row in pool)
            child = tuple(cells[i+1][1]) if i+1 < len(cells) else ()
            yield from tables(i+1,0,child,assembled,denom)
            return
        for loads in allocations(len(left[j]),tuple(map(len,pool))):
            outputs = tuple(name for block,n in zip(pool,loads) for name in block[:n])
            next_pool = tuple(block[n:] for block,n in zip(pool,loads))
            yield from tables(i,j+1,next_pool,assembled+tuple(zip(left[j],outputs)),
                              denom*prod(factorial(n) for n in loads))
    numerator = prod(factorial(len(row)) for pair in cells for half in pair for row in half)
    yield from tables(0,0,cells[0][1],(),1)


def paid_reps(x, y, f):
    by_role = defaultdict(list)
    for a,b in f.items():
        by_role[x.roles[a],y.roles[b]].append(a)
    cells = tuple(by_role.values())
    for i,j in combinations_with_replacement(range(len(cells)),2):
        if i != j or len(cells[i]) >= 2:
            a,b = cells[i][0],cells[j][int(i == j)]
            yield a,b,f[a],f[b]


def preserves_relation(x, y, f):
    return x.mass == y.mass and all(x.pair_value(a,b)[0] == y.pair_value(c,d)[0]
                                    for a,b,c,d in paid_reps(x,y,f))


def same_relation_after_renaming(x, y):
    return any(preserves_relation(x,y,f)
               for mapping in matches(x,y) for f,_ in map_reps(x,y,mapping))


def literal_differences(x, y, f):
    seen = {}
    extra = Counter()
    for a,b,c,d in paid_reps(x,y,f):
        u, raw, offered = x.pair_value(a,b)
        v, other, legal_there = y.pair_value(c,d)
        assert raw == other
        if u != v:
            seen.setdefault('fractions',(a,b,c,d,u,v))
        if offered != legal_there:
            seen.setdefault('offer',(a,b,c,d,offered,legal_there))
        if not offered or not legal_there:
            continue
        extra['marked_both_legal_tests'] += 1
        left, right = x.after(a,b), y.after(c,d)
        survivor_map = {g:h for g,h in f.items() if g not in (a,b)}
        survivor_map.update(zip(left.names[-1], right.names[-1]))
        differences = set()
        for g,h,i,j in paid_reps(left,right,survivor_map):
            p = left.pair_value(g,h)
            q = right.pair_value(i,j)
            for k, label in enumerate(('successor_fractions','successor_raw','successor_offers')):
                if p[k] != q[k]:
                    differences.add(label)
                    seen.setdefault(label,(a,b,c,d,g,h,i,j,p[k],q[k]))
        if differences:
            if next(matches(left,right),None) is None:
                seen.setdefault('successors_nonisomorphic_raw',(a,b,c,d,left.parts,right.parts))
            if not same_relation_after_renaming(left,right):
                seen.setdefault('successors_nonisomorphic_relation',(a,b,c,d,left.parts,right.parts))
    assert 'fractions' in seen or x.mass != y.mass
    return seen, extra


def witness(x, y, trace, other_trace, f, data, kind):
    return dict(kind=kind, tapes=[living(trace)[1],living(other_trace)[1]],
                names=[x.names,y.names], trees=[x.state,y.state],
                missing_totals=[x.mass,y.mass], parts=[x.parts,y.parts], correspondence=f,
                distinctions=data)


def level(front, expand, marked, extract=False):
    buckets = defaultdict(list)
    summary = Counter()
    following = {}
    witnesses = {}

    def compare(x,y,trace,other_trace,mapping,kind):
        relation = False
        total = 0
        for f, represented in map_reps(x,y,mapping):
            total += represented
            summary[kind+'_map_representatives'] += 1
            if preserves_relation(x,y,f):
                relation = True
                continue
            summary[kind+'_bad_relation_maps'] += represented
            bad = {}
            if marked:
                bad, extra = literal_differences(x,y,f)
                summary.update(extra)
            for category in ('relation',*bad):
                if category != 'relation':
                    summary[kind+'_bad_'+category+'_maps'] += represented
                if x.parts == y.parts:
                    summary[kind+'_bad_'+category+'_maps_equal_sizes'] += represented
                label = kind+'_'+category
                if label not in witnesses:
                    witnesses[label] = witness(x,y,trace,other_trace,f,bad,kind)
        assert total == x.inner_factor
        return relation

    for state, trace, histories in front.values():
        names, _ = living(trace)
        cur = Profile(state,names)
        summary['trees'] += 1
        summary['named_histories'] += histories
        # Check raw-twin transpositions before quotienting by arbitrary internal permutations.
        false_twins = cur.swap_control()
        summary['raw_twin_pairs_not_exchange'] += len(false_twins)
        is_new = new_with_sizes = new_relation = True
        for old, old_trace in buckets[cur.signature]:
            hit = relation = False
            first_matching = None
            for mapping in matches(cur,old):
                hit = True
                if first_matching is None:
                    first_matching = mapping
                summary['between_tree_quotient_maps'] += 1
                summary['distinct_tree_named_maps_unordered'] += cur.inner_factor
                if cur.parts == old.parts:
                    summary['between_tree_quotient_maps_equal_sizes'] += 1
                if extract:
                    if not relation:
                        relation = any(preserves_relation(cur,old,f)
                                       for f,_ in map_reps(cur,old,mapping))
                else:
                    relation |= compare(cur,old,trace,old_trace,mapping,'between')
            if hit:
                is_new = False
                if cur.parts == old.parts:
                    new_with_sizes = False
                if relation:
                    new_relation = False
                else:
                    summary['between_distinct_relation_orbit_pairs'] += 1
                    summary['between_distinct_relation_orbit_pairs_equal_sizes'] += cur.parts == old.parts
                    if extract:
                        mapped = named_map(cur,old,first_matching)
                        print(json.dumps(dict(rank=len(trace),collision=True,equal_sizes=cur.parts == old.parts,
                            states=[cur.state,old.state],codes=[tree_code(cur.state),tree_code(old.state)],
                            tapes=[living(trace)[1],living(old_trace)[1]],raw_classes=[cur.classes,old.classes],
                            class_map=first_matching,correspondence=mapped,sizes=[cur.parts,old.parts],
                            missing_totals=[cur.mass,old.mass],
                            odds=[cur.immediate_d,old.immediate_d])),flush=True)
        summary['different_raw_patterns'] += is_new
        summary['different_raw_patterns_with_sizes'] += new_with_sizes
        summary['different_relation_orbits'] += new_relation
        if not extract:
            for mapping in matches(cur,cur):
                summary['quotient_automorphisms'] += 1
                summary['named_automorphisms'] += cur.inner_factor
                compare(cur,cur,trace,trace,mapping,'symmetry')
        buckets[cur.signature].append((cur,trace))
        for (i,j), val in cur.values.items():
            if legal(val):
                summary['legal_supplier_pairs'] += 1
                mass = comb(len(names[i]),2) if i == j else len(names[i]) * len(names[j])
                summary['legal_named_pairs'] += mass
                if expand:
                    child = birth(state,i,j)
                    code = tree_code(child)
                    if code not in following:
                        following[code] = [child,trace+((i,j),),0]
                    following[code][2] += mass * histories
    return summary, following, witnesses


def prepared_control():
    def evaluate(columns):
        def relation(mask):
            check = 0
            for i,color in enumerate(columns):
                if mask & (1 << i):
                    check ^= color
            return check == 0
        missing = {w for w in range(256) if relation(w)}
        pairs = list(combinations(range(8),2))
        c = [sum(bool(w & (1 << i)) != bool(w & (1 << j))
                 for w in range(256) if w not in missing) for i,j in pairs]
        menu = [(i,j) for i,j in pairs if any(w ^ (1 << i) ^ (1 << j) in missing for w in missing)]
        return c,len(menu),tuple(sorted(Counter(columns).values())),len(missing)
    x = evaluate([1]*4+[2]*2+[3]*2)
    y = evaluate([1]*4+[2]*4)
    assert x[0] == y[0] == [96]*28 and x[1:] == (8,(2,2,4),64) and y[1:] == (12,(4,4),64)
    print(json.dumps(dict(control='prepared same C, unequal B and offers',
                          raw_allowed=x[0][0], offers=[x[1],y[1]], sizes=[x[2],y[2]])),flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('rank',type=int)
    parser.add_argument('--marked-through',type=int,default=5)
    parser.add_argument('--extract-collisions',action='store_true')
    args = parser.parse_args()
    prepared_control()
    front = {tree_code(SEED):(SEED,(),1)}
    for rank in range(args.rank+1):
        marked = not args.extract_collisions and rank <= args.marked_through
        tallies, front, witnesses = level(front, rank < args.rank, marked, args.extract_collisions)
        print(json.dumps(dict(rank=rank,counts=dict(tallies),marked=marked,witnesses=witnesses)),
              flush=True)


if __name__ == '__main__':
    main()
