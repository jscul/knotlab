"""Test every exclusion of each distinct recorded disc-rule shortcut bond.

In a subset avoiding two knots at every short-cycle distinction, an unpinned
such distinction occurs in at most one selected knot. Ignore knots containing
any of these distinctions: every assignment on the rest extends to satisfy
the ignored knots, using a private unpinned distinction in each. For the
short-cycle distinctions pinned by the pattern, enumerate zero or one incident
knot apiece. Include all unrestricted knots, since adding constraints can
only remove states. Every possible avoiding subset is covered by this test.
"""
import gzip
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
CENSUS = next((ROOT / 'artifacts/GROW-COUNT-20261111-001A').glob('*/census.json'))


def short_cycles(knots):
    incidents = defaultdict(list)
    for knot in knots:
        for z in knot:
            incidents[z].append(knot)
    short = {}
    for z, members in incidents.items():
        neighbours = defaultdict(set)
        for knot in members:
            a, b = (v for v in knot if v != z)
            neighbours[a].add(b)
            neighbours[b].add(a)
        reached = set()
        pending = [next(iter(neighbours))]
        while pending:
            v = pending.pop()
            if v not in reached:
                reached.add(v)
                pending.extend(neighbours[v] - reached)
        assert len(reached) == len(neighbours) and max(map(len, neighbours.values())) <= 2
        if len(members) < 6 and all(len(n) == 2 for n in neighbours.values()):
            short[z] = set(members)
    return short


def clauses(knots):
    for knot in knots:
        yield [v + 1 for v in knot]
        yield [-v - 1 for v in knot]


def avoiding_choices(knots, short, bond):
    ordinary = [t for t in knots if not short.keys() & set(t)]
    unpinned = short.keys() - set(bond)
    groups = {v: {t for t in short[v] if not set(t) & unpinned}
              for v in sorted(short.keys() & set(bond))}
    choices = set()
    for selection in itertools.product(*[[None, *sorted(g)] for g in groups.values()]):
        extra = frozenset(t for t in selection if t is not None)
        if all(len(extra & group) <= 1 for group in groups.values()):
            choices.add(extra)
    # Keeping only maximal choices is exact by monotonicity.
    return [ordinary + sorted(c) for c in choices if not any(c < d for d in choices)]


def main():
    runs = {(r['bias'], r['seed']): r for r in json.loads(CENSUS.read_text())['runs']
            if r['rule'] == 'disc' and r['law'].upper() == 'NAE' and len(r['T']) > 4}
    through = defaultdict(lambda: defaultdict(set))
    with gzip.open(STUDY/'rows.jsonl.gz', 'rt') as f:
        for line in f:
            row = json.loads(line)
            if row['rule'] == 'disc':
                for entry in row['bonds']:
                    through[row['bias'], row['seed']][tuple(sorted(entry['bond']))].add(
                        (row['x'], row['y']))
    hist = Counter()
    result = {'method': __doc__.split('\n\n', 1)[1].strip(), 'by_base': [],
              'avoiding_exclusion_witnesses': []}
    for key, run in sorted(runs.items()):
        knots = [tuple(sorted(t)) for t in run['T']]
        short = short_cycles(knots)
        counts = Counter()
        with Solver(bootstrap_with=clauses(knots)) as base:
            for bond, pairs in through[key].items():
                patterns = [tuple((1 if b else -1)*(v+1) for v,b in zip(bond, bits))
                            for bits in itertools.product((0,1), repeat=4)]
                excluded = [p for p in patterns if not base.solve(assumptions=p)]
                assert excluded and len(excluded)<16
                hist[len(excluded)] += 1
                counts['distinct_bonds'] += 1
                counts['pair_bond_incidences'] += len(pairs)
                counts['excluded_patterns'] += len(excluded)
                for allowed in avoiding_choices(knots, short, bond):
                    with Solver(bootstrap_with=clauses(allowed)) as solver:
                        for p in excluded:
                            counts['extension_checks'] += 1
                            if not solver.solve(assumptions=p):
                                result['avoiding_exclusion_witnesses'].append(
                                    {'base':key,'bond':bond,'signed_pattern':p,'knots':allowed})
        result['by_base'].append({'bias':key[0],'seed':key[1],**counts})
    result['excluded_patterns_per_distinct_bond'] = dict(hist)
    result['totals'] = {k:sum(row.get(k,0) for row in result['by_base']) for k in
                        ('distinct_bonds','pair_bond_incidences','excluded_patterns','extension_checks')}
    (HERE/'disc_scope.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
