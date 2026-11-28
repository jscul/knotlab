"""Compare a full independent replay to the census and the extension, one start at a time."""

import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
from time import perf_counter

from population import Population, description, holdings
from growth_read import grow_start, read_start


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
SIZES = set(range(1, 15))
EXTENSION = {12, 13, 14}


def read_rows(path):
    with gzip.open(path, 'rt') as stream:
        yield from map(json.loads, stream)


def add_counts(counter, counts):
    for name, value in counts.items():
        counter[name] += int(value)


def table():
    return defaultdict(Counter)


class Comparisons:
    def __init__(self):
        self.checked = Counter()
        self.errors = Counter()
        self.examples = []

    def compare(self, field, actual, expected, key=None):
        self.checked[field] += 1
        if actual != expected:
            self.errors[field] += 1
            if len(self.examples) < 12:
                self.examples.append({'field': field, 'actual': actual, 'expected': expected, 'start': key})

    def results(self):
        return {'comparisons': self.checked, 'mismatches': self.errors, 'first mismatches': self.examples}


def read_population():
    census_path = RESEARCH / 'FORBID-EDITS-20261126-001' / 'starts.json'
    clock_path = RESEARCH / 'CLOCK-SELECT-20261128-001' / 'rows.jsonl.gz'
    pop = Population()
    lookup = {}
    for i, start in enumerate(json.loads(census_path.read_text())):
        if start[0] == 5:
            key = pop.key(start)
            assert key not in lookup
            lookup[key] = i
    closed = {r['index']: r for r in read_rows(clock_path) if r['population'] == 'census starts'}
    archived = {}
    for row in read_rows(HERE.parent / 'rows.jsonl.gz'):
        key = pop.key(row['start'])
        assert key not in archived
        archived[key] = row
    return pop, lookup, closed, archived


def reconcile_summary(counted, case, hits, pop, compared):
    """Compare the printed P1, P2 and P3 tables after the independent row comparisons."""
    summary = json.loads((HERE.parent / 'summary.json').read_text())
    for d in sorted(EXTENSION):
        t, parents = counted[d], case[d]
        by_round = {r: t[f'round {r}'] for r in range(1, 5) if f'round {r}' in t}
        def total(name):
            return sum(v[name] for v in by_round.values())

        categories = {name.split(' / ')[0]: count for name, count in t['category and attainment'].items()
                      if name.endswith(' / attains odd')}
        report = {
            'starts': t['population']['starts'], 'outcomes': t['outcomes'],
            'closures': total('closures'), 'closures by round': {str(r): v['closures'] for r, v in by_round.items()},
            'attaining odd': sum(categories.values()), 'attaining odd, by whole-choice category': categories,
            'K commutes': total('K commutes'), 'K commutes, odd': total('K odd'),
            'with no odd whole-choice set (attaining odd)': total('targets'),
            'of those, K commutes': total('K commutes at target'),
            'of those, K commutes and closes odd': total('K odd at target'),
            'of those, the eligible-partner reading commutes and closes odd': total('partner odd at target'),
            'round-1 closures with more than one birth': 0,  # counted births asserted on each individual row
        }
        groups = {
            'round 1, newborn meets every start knot': [v for k,v in parents.items() if k == '5'],
            'round 1, newborn misses a start knot': [v for k,v in parents.items() if k != '5'],
            'later rounds': [v for r,v in by_round.items() if r > 1],
        }
        for group, subtables in groups.items():
            report['targets: ' + group] = {out: sum(v[col] for v in subtables) for out,col in
                                           [('closures','targets'), ('K commutes','K commutes at target'),
                                            ('K commutes, odd','K odd at target')]}
        compared.compare(f'published P3 table at {d}', report, summary['P3'][str(d)])
    compared.compare('published P1 result', not any(h['round'] > 1 for h in hits if h['distinctions'] > 12),
                     summary['P1']['holds'])
    compared.compare('published P2 result', sum(h['distinctions'] == 13 for h in hits),
                     summary['P2 (a consequence of P1 and item 3)']['at 13'])
    reference = json.loads((RESEARCH / 'CLOCK-SELECT-20261128-001/referee-R1/join_counts.json').read_text())
    earlier = reference['ordinary closing example with the fewest additions in this family']['holdings before birth']
    owners = defaultdict(list)
    for k, knot in enumerate(earlier):
        for x in knot:
            owners[x].append(k)
    mult = Counter(tuple(v) for v in owners.values() if len(v) == 2)
    loose = Counter(v[0] for v in owners.values() if len(v) == 1)
    key = pop.key([5, [[a,b,count] for (a,b), count in mult.items()], [loose[k] for k in range(5)]])
    compared.compare('sole target hit identical to earlier witness', [pop.key(h['start']) for h in hits] == [key], True)
    witness = read_start(holdings(key))
    compared.compare('published witness readings', {k:witness[k] for k in summary['witness']}, summary['witness'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', type=int, help='grow this many starts per measured size, without writing results')
    args = parser.parse_args()
    started = perf_counter()
    pop, census, old_closures, archive = read_population()
    compared = Comparisons()
    closure_index = set()
    starts_seen = set()
    counted = defaultdict(table)
    subsets = Counter()
    clock_gates = Counter()
    case = defaultdict(table)
    ab = []
    partner_hits = []
    hits = []
    failures = []
    for key, ways in pop.starts(EXTENSION if args.pilot else SIZES):
        size = sum(map(sum, key))
        t = counted[size]
        if args.pilot and t['population']['starts'] >= args.pilot:
            continue
        starts_seen.add(key)
        measured = size in EXTENSION
        row = read_start(holdings(key))
        start = description(key)
        if measured:
            raw = archive.get(key)
            compared.compare('has archived extension row', raw is not None, True, start)
            if raw:
                compared.compare('extension data fields', {k for k in row if k != 'parents'} == (set(raw) - {'start', 'D', 'census'}), True, start)
                for field, value in raw.items():
                    if field not in ('start', 'D', 'census'):
                        compared.compare('extension ' + field, row.get(field), value, start)
                compared.compare('extension D', size, raw['D'], start)
                compared.compare('extension census id', census.get(key), raw['census'], start)
        grown = row['outcome'] == 'grown closed'
        round_no = row['rounds']
        t['outcomes'][row['outcome']] += 1
        add_counts(t['population'], {'starts': 1, 'labelled starts': ways})
        if size <= 12:
            compared.compare('prior census membership', key in census, True, start)
            old = old_closures.get(census.get(key))
            compared.compare('prior grown closure membership', grown, old is not None, start)
            if old and grown:
                closure_index.add(census[key])
                for field, ref in [('rounds', 'rounds'), ('K', 'K'), ('attains odd', 'attains odd'), ('whole-choice category', 'kind')]:
                    compared.compare('prior ' + field, row[field], old[ref], start)
        if not grown:
            continue
        subsets[size] += 1 << row['knots']
        t['population']['closures'] += 1
        t['population']['largest closure'] = max(t['population']['largest closure'], row['knots'])
        k = row['K']
        odd_k = k.get('sign') == 1
        commutes = bool(k.get('commutes'))
        target = row['attains odd'] and row['whole-choice category'] == 'none'
        partner = row['eligible-partner reading']
        odd_partner = partner.get('sign') == 1
        group = t[f'round {round_no}']
        add_counts(group, {'closures': 1, 'K commutes': commutes, 'K odd': odd_k, 'targets': target,
                      'K commutes at target': target and commutes, 'K odd at target': target and odd_k,
                      'partner commutes at target': bool(target and partner.get('commutes')),
                      'partner odd at target': target and odd_partner, 'partner odd': odd_partner})
        t['category and attainment'][row['whole-choice category'] + (' / attains odd' if row['attains odd'] else ' / cannot attain odd')] += 1
        if target:
            add_counts(t['population'], {'targets': 1, 'labelled targets': ways, 'K odd at targets': odd_k,
                                    'labelled K odd at targets': ways * odd_k})
            if odd_k:
                hits.append({'distinctions': size, 'start': start, 'round': round_no, 'K': k, 'labelled copies': ways})
            if odd_partner:
                partner_hits.append({'distinctions': size, 'start': start, 'census index': census.get(key),
                                     'round': round_no, 'reading': partner})
        if round_no != 1:
            if target:
                _, knots, birth_rounds = grow_start(holdings(key))
                closing_knots = [set(knot) for knot,r in zip(knots, birth_rounds) if r == round_no]
                original = set().union(*knots[:5])
                assert all(original.isdisjoint(knot) for knot in closing_knots)
                group['targets where closing knots miss all start knots'] += 1
            continue
        assert row['closing births'] == row['knots'] - 5
        parents = row.get('parents')
        assert parents is not None and row['closing births'] == 1
        c = case[size][str(parents)]
        add_counts(c, {'closures': 1, 'K commutes': commutes, 'K odd': odd_k, 'targets': target,
                  'K commutes at target': target and commutes, 'K odd at target': target and odd_k})
        if measured:
            clock_gates['one birth in round 1'] += 1
            # The earlier study states the formulas for a nonempty K.
            if k['pairs']:
                assert row['item 3 agrees']
                clock_gates['count formula'] += 1
                if parents == 5:
                    assert row['item 4 commuting condition agrees']
                    clock_gates['all-parent commutation formula'] += 1
                    if commutes:
                        assert row['item 4 sign agrees']
                        clock_gates['all-parent sign formula'] += 1
        if size in (13, 14) and target and odd_k and (parents != 5 or size % 2):
            failures.append(start)
        if size == 13 and parents == 4 and odd_k:
            ab.append({'start': start, 'category': row['whole-choice category'], 'K': k})
    if args.pilot:
        print('Pilot', {k: dict(v['population']) for k,v in counted.items()}, 'seconds', round(perf_counter()-started, 3),
              'mismatches', dict(compared.errors), compared.examples[:1], flush=True)
        return
    compared.compare('complete extension roster', len(set(archive) ^ {k for k in starts_seen if sum(map(sum, k)) in EXTENSION}), 0)
    compared.compare('complete five-knot census roster', len(set(census) ^ {k for k in starts_seen if sum(map(sum, k)) <= 12}), 0)
    compared.compare('complete five-knot census closure roster', len(closure_index ^ (set(old_closures) & set(census.values()))), 0)
    reconcile_summary(counted, case, hits, pop, compared)
    results = {
        'weighting': 'One vote per five-knot start up to relabelling. The separately named labelled counts give a vote to each distinct labelling of the five knots. All growth uses four rounds and forty knots.',
        'scope': 'Every census-admissible five-knot start with at most fourteen distinctions. Twelve to fourteen is the extension study replay. The smaller sizes test its through-fourteen wording separately.',
        'by distinctions': counted, 'knot subsets covered, including empty and full': subsets,
        'round 1 by distinctions and number of parents': case,
        'clock formula and birth checks, D 12 to 14': clock_gates,
        'violations of item 3 at D 13 or 14': failures, 'four parents and odd K at D 13': ab,
        'K odd at target': hits, 'partner odd at target': partner_hits, 'archive reconciliation': compared.results(),
    }
    (HERE / 'counts.json').write_text(json.dumps(results, indent=2) + '\n')
    print('Sizes', sorted(counted), 'starts', len(starts_seen), 'seconds', round(perf_counter()-started, 2),
          'mismatches', dict(compared.errors))


if __name__ == '__main__':
    main()
