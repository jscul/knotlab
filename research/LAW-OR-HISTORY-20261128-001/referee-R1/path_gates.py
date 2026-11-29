"""Replay both growths, read every tied cheapest path, and list every least cut on the five full rounds."""
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, product
from pathlib import Path
import argparse
import gzip
import json
import sys

from pysat.card import ITotalizer
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
RULER = HERE.parents[1] / 'RULER-GROWN-20261128-001' / 'referee-R1'
sys.path.insert(0, str(RULER))
sys.path.insert(0, str(HERE.parents[2] / 'tools'))
import histories
from bonds import Meetings
from knotlab.knots import check_knot
from knotlab.relations import Relation

FULL = {(3, 2), (3, 3), (3, 4), (4, 2), (4, 3)}


def nae_clauses(supports):
    clauses = []
    for support in supports:
        places = sorted(d + 1 for d in support)
        clauses.extend([places, [-p for p in places]])
    return clauses


def read_path(graph, solver, path, cut, full_projection):
    # Each path knot has fixed places on the cut. Alternating their fixed
    # values is impossible, by forcing along its single free meeting at each end.
    owner = {d: i for i, k in enumerate(path) for d in graph.supports[k] & cut}
    assert len(owner) == len(cut) and set(owner.values()) == set(range(len(path)))
    ds = sorted(cut)
    excluded = tuple(int(owner[d] % 2) for d in ds)
    opposite = tuple(1 - b for b in excluded)

    def solve(word):
        return solver.solve(assumptions=[d + 1 if bit else -d - 1 for d, bit in zip(ds, word)])

    if full_projection:
        absent = []
        for word in product((0, 1), repeat=len(ds)):
            if not solve(word):
                absent.append(word)
        assert set(absent) == {excluded, opposite}
        # K1, K3 and all K2 projections, by inspecting the actual missing words.
        assert 0 < len(absent) < 2 ** len(ds)
        for word in absent:
            for j in range(len(ds)):
                assert (*word[:j], 1 - word[j], *word[j+1:]) not in absent
    else:
        for word in (excluded, opposite):
            assert not solve(word)
            for j in range(len(ds)):
                assert solve((*word[:j], 1 - word[j], *word[j+1:]))
    return len(ds)


@cache
def canonical_projection(size):
    # Individual coordinate switches take every eligible cut's two mutually
    # opposite missing words to the constants. K1–K3 is invariant under these switches.
    ds = tuple(f'd{i}' for i in range(size))
    relation = Relation(ds, frozenset(w for w in product((False, True), repeat=size) if len(set(w)) == 2))
    return check_knot(relation, ds[:-1], ds[-1]).is_knot


class JoinedCutListing:
    """Enumerate all joined C with an eligible cut under a size bound, keeping the rest unrestricted."""
    def __init__(self, graph):
        self.graph = graph
        n = graph.outside
        self.cut = {d: n + j + 1 for j, d in enumerate(sorted(graph.holders))}
        self.solver = Solver()
        for d, (a, b) in graph.holders.items():
            f = self.cut[d]
            x, y = a + 1, b + 1
            if b == n:
                self.solver.append_formula([[-f, x], [f, -x]])
            else:
                self.solver.append_formula([[-x, -y, -f], [x, y, -f], [-x, y, f], [x, -y, f]])
        with ITotalizer(lits=list(self.cut.values()), ubound=len(self.cut), top_id=max(self.cut.values())) as bound:
            self.solver.append_formula(bound.cnf.clauses)
            self.threshold = bound.rhs[:]
            self.next_id = bound.top_id

    def all_at_bound(self, u, v, bound):
        self.next_id += 1
        active = self.next_id
        for k in (u, v):
            self.solver.add_clause([-active] + [self.cut[d] for d in self.graph.supports[k]])
        groups = []
        assumptions = [active, -self.threshold[bound]]
        while self.solver.solve(assumptions=assumptions):
            values = set(self.solver.get_model())
            chosen = {k for k in self.graph.knots if k + 1 in values}
            parts = self.graph.components(chosen)
            if len(parts) == 1:
                # A solution below the archived minimum would contradict the comparison.
                assert len(self.graph.cut(chosen)) == bound
                assert self.graph.valid(chosen, self.graph.needs(u, v, False), frozenset())
                groups.append(sorted(chosen))
                self.solver.add_clause([-active] + [-(k+1) if k in chosen else k+1 for k in sorted(self.graph.knots)])
            else:
                assert parts
                for part in parts:
                    anchor = min(part)
                    other = min(chosen - part)
                    boundary = self.graph.boundary_knots(part) & self.graph.knots
                    self.solver.add_clause([-anchor-1, -other-1] + [k+1 for k in boundary])
        self.solver.add_clause([-active])
        assert groups
        return sorted(groups)


def collect(pilot):
    with gzip.open(HERE.parent / 'rounds.json.gz', 'rt') as file:
        stages = json.load(file)
    parity = json.loads((RULER / 'bonds.json').read_text())['rounds']
    lookup = {(r['m'], r['round']): {(p['u'],p['v']): p['readings']['B']['distance'] for p in r['pairs']} for r in parity}
    growth = {}
    for m, last in [(3, 2 if pilot else 6), (4, 0 if pilot else 4)]:
        nae = tuple(tuple(sorted(s)) for s in histories.build(m, 0))
        for t in range(1, last + 1):
            nae, status, _ = histories.forbid.grown(nae, 'nae', 'ordinary')
            assert status == 'funded' and list(map(frozenset, nae)) == histories.build(m, t)
            growth[m,t] = True

    output = []
    totals = Counter()
    inverse = {}
    for stage in stages[:1] if pilot else stages:
        m, t = key = (stage['m'], stage['round'])
        full = key in FULL
        graph = Meetings(histories.build(m,t))
        index = histories.labels(m,t)
        # Check the promised colouring after removing meetings between start knots.
        colours = [(sum(row[1]) if row[0] == 'P' else row[2]+1 if row[0]=='E' else 1) % 2 for row in index]
        assert all(colours[a] != colours[b] for a,b in graph.holders.values() if b != graph.outside and not (a < m and b < m))
        roster = histories.members(m,t)
        rows = {(p['u'],p['v']):p for p in stage['pairs']}
        assert len(rows) == len(stage['pairs']) and set(rows) == set(combinations(roster, 2))
        assert growth[key] and stage['same history under not-all-equal growth']
        listing = JoinedCutListing(graph) if full else None
        counts = Counter()
        widths, original_widths, projection_widths = Counter(), Counter(), set()
        orbits = defaultdict(list)
        steps_to_bonds, bonds_to_steps = defaultdict(set), defaultdict(set)
        witnesses = {}
        direct_sets = set()
        with Solver(bootstrap_with=nae_clauses(graph.supports)) as solver:
            for (u,v), p in rows.items():
                W = histories.path_score(m,t,u,v)
                paths = histories.cheapest_paths(m,t,u,v)
                assert p['W'] == W and tuple(p['path']) in paths
                assert p['B_par'] == lookup[key][u,v]
                counts['member_pairs'] += 1
                counts['tied_pairs'] += len(paths) > 1
                orbit = histories.pair_orbit(m,t,u,v)
                if p['departure']:
                    orbits[orbit].append((u,v,p['B_NAE']))
                steps_to_bonds[p['s']].add(p['B_NAE'])
                bonds_to_steps[p['B_NAE']].add(p['s'])
                for path in paths:
                    cut = histories.bond_cut(m,t,u,v,path)
                    assert cut and len(cut) == W + 2 and len(cut) >= 3
                    counts['path_occurrences'] += 1
                    assert sum(len(graph.neighbours[k] & set(path)) for k in path) == 2 * (len(path) - 1)
                    eligible = full and len(cut) <= 10
                    width = read_path(graph, solver, path, cut, eligible)
                    widths[width] += 1
                    if eligible:
                        projection_widths.add(width)
                        direct_sets.add(tuple(sorted(cut)))
                        counts['eligible_path_occurrences'] += 1
                        if tuple(p['path']) == path:
                            original_widths[width] += 1
                            counts['archived_eligible_path_occurrences'] += 1
                if listing:
                    size = lookup[key][u,v] + 1
                    groups = listing.all_at_bound(u,v,size)
                    witnesses[f'{u},{v}'] = groups
                    counts['least_sets'] += len(groups)
                    counts['pairs_with_tied_least_sets'] += len(groups) > 1
                    assert p['B_cut'] == size - 1 and p['cut set checked']
                counts['archived_path_canonical_flags'] += 'path bond passes the canonical test' in p
                counts['archived_below_path_sets'] += 'NAE set' in p
                counts['archived_second_reader_values'] += "enumeration's B_NAE" in p
                if "enumeration's B_NAE" in p:
                    assert p["enumeration's B_NAE"] == p['B_NAE'] and full and p['departure']
        if listing:
            listing.solver.delete()
        for orbit, triples in orbits.items():
            assert len(set((u,v) for u,v,b in triples)) == len(orbit)
            assert len({b for u,v,b in triples}) == 1
        for w in projection_widths:
            assert canonical_projection(w)
        counts['distinct_eligible_cuts_in_round'] = len(direct_sets)
        counts['departure_orbits'] = len(orbits)
        counts['growth_stage_matches'] = 1
        totals.update(counts)
        inverse[f'{m},{t}'] = {
            'same_steps_different_bond': any(len(v)>1 for v in steps_to_bonds.values()),
            'bond_determines_steps': all(len(v)==1 for v in bonds_to_steps.values()),
            'steps_at_each_bond_value': {b:sorted(s) for b,s in sorted(bonds_to_steps.items())}}
        output.append({'m':m,'round':t,'counts':dict(counts),'widths_all_paths':dict(sorted(widths.items())),
                       'widths_full_projection':sorted(projection_widths),'archived_widths':dict(sorted(original_widths.items())),
                       'least_joined_sets_for_each_pair':witnesses})
    return {'weighting':'One per unordered member pair per round. Paths and least sets count all occurrences at their own pair.',
            'growth_transitions_from_round_zero':len(growth),'totals':dict(totals),'rounds':output,'decoding':inverse}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot',action='store_true')
    args = parser.parse_args()
    result = collect(args.pilot)
    if args.pilot:
        print(result['totals'])
    else:
        (HERE / 'path_gates.json').write_text(json.dumps(result,indent=2)+'\n')
        print(result['totals'])
