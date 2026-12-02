"""Independent checks of faithfulness, removal and the largest self-forcing subset.

Use the seven printed triples and their three successive digits to reconstruct the
parent. Only data files are read. With --pilot, take prefixes of the same checks.

For a faithful parent, each of its assignments restricted to the remaining
distinctions satisfies the remaining laws. These assignments supply all words
on singleton distinctions, pairs, and triples outside the parent, and the six
unequal words on parent laws. For an omitted law on held distinctions a single
equal word lifts precisely when its complement does. Its omission therefore
passes exactly when it can be violated. A violation stays possible after any
further deletion. A law using an unheld distinction cannot be forced here:
give the other held entries zero using pair freedom, and complete with zero.

Peeling removes only laws some assignment can violate while satisfying all
others. That witness continues to work in every subcollection containing
the removed law. Hence every self-forcing subset survives every round. The
finite fixed set forces each of its members from its other members and so is
the greatest such subset. The empty set is the vacuous fixed set. A birth
order from one founder cannot enter the stage containing all but one member
of a nonempty self-forcing set: the missing held law would already be forced.
The pair rule also requires a legal shared pair at each birth.
"""

import argparse
from collections import Counter
from itertools import combinations, islice, product
import json
from pathlib import Path
from time import monotonic

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'
PRIOR = HERE.parent.parent / 'PAIR-TOWER-20261202-001' / 'referee-R1'
LETTERS = ((0, 0, 0), (0, 0, 2), (0, 1, 2), (1, 1, 1),
           (2, 1, 1), (2, 1, 2), (2, 2, 2))


def load(path):
    return json.loads(path.read_text())


def tower():
    laws = []
    for d, e, f in product(LETTERS, repeat=3):
        laws.append(tuple(27 * g + 9 * d[g] + 3 * e[g] + f[g] for g in range(3)))
    return tuple(laws)


def projections(laws, pilot):
    # If one group varies and the other two disagree, every law holds. One
    # exception to a group's constant value realizes every requested word of
    # up to three bits in that group. These states handle all noncrossing triples.
    states = set()
    for free in range(3):
        others = [g for g in range(3) if g != free]
        for bit, baseline in product(range(2), repeat=2):
            bits = [0] * 3
            bits[free] = baseline
            bits[others[0]], bits[others[1]] = bit, 1 - bit
            word = sum(bits[x // 27] << x for x in range(81))
            states.add(word)
            states.update(word ^ (1 << x) for x in range(27 * free, 27 * free + 27))

    # An absent crossing law has an absent base triple in at least one
    # digit. Read only that digit through a legal assignment of the seven
    # base laws. Test all assignments used and every resulting projection.
    base = [tuple(3 * g + t[g] for g in range(3)) for t in LETTERS]
    for value in product(range(2), repeat=9):
        if any(value[a] == value[b] == value[c] for a, b, c in base):
            continue
        for place in (1, 3, 9):
            word = sum(value[3 * (x // 27) + ((x % 27) // place) % 3] << x for x in range(81))
            states.add(word)
    for word in states:
        for a, b, c in laws:
            assert not (word >> a & 1 == word >> b & 1 == word >> c & 1)

    # Each set bit indexes an actual parent assignment realizing that value.
    full = (1 << len(states)) - 1
    columns = []
    for x in range(81):
        ones = sum(((state >> x) & 1) << i for i, state in enumerate(sorted(states)))
        columns.append((full ^ ones, ones))
    law_set = set(laws)
    counts = {}
    for arity in (1, 2, 3):
        bucket = Counter()
        tt = combinations(range(81), arity)
        if pilot:
            tt = islice(tt, 1000)
        for triple in tt:
            words = []
            for word in product(range(2), repeat=arity):
                seen = full
                for variable, bit in zip(triple, word):
                    seen &= columns[variable][bit]
                if seen:
                    words.append(word)
            expected = [w for w in product(range(2), repeat=arity)
                        if triple not in law_set or len(set(w)) > 1]
            assert words == expected, (triple, words)
            bucket[len(words)] += 1
        counts[arity] = dict(sorted(bucket.items()))
    return {'actual full-stage assignments used': len(states),
            'raw projections by arity and allowed word count': counts}


class Implications:
    def __init__(self, laws):
        self.laws = laws
        self.first = max(x for law in laws for x in law) + 2
        clauses = []
        for i, law in enumerate(laws):
            values = [x + 1 for x in law]
            inactive = -(self.first + i)
            clauses.extend(([inactive, *values], [inactive, *(-v for v in values)]))
        self.solver = Solver(bootstrap_with=clauses)

    def equal_possible(self, active, target, bit=0):
        # Unmentioned controls occur only negatively, so every solution of
        # the selected laws lifts to this formula with the other controls off.
        fixing = [(x + 1) * (1 if bit else -1) for x in self.laws[target]]
        return self.solver.solve(assumptions=[i + self.first for i in active] + fixing)

    def missing(self, subset):
        held = {x for i in subset for x in self.laws[i]}
        return [i for i, law in enumerate(self.laws) if i not in subset
                and all(x in held for x in law) and not self.equal_possible(subset, i)]

    def peel(self, subset):
        # Remove all currently unforced laws in one round. The original
        # producer instead tried single removals against a changing rest.
        current = frozenset(subset)
        sizes = [len(current)]
        while current:
            following = frozenset(i for i in current if not self.equal_possible(current - {i}, i))
            if current == following:
                break
            current = following
            sizes.append(len(current))
        return current, sizes


def eight_sets(laws):
    # For fixed choices of the first two groups, intersect their possible
    # third distinctions. Every two from the intersection give an eight-law set.
    # These exhaust the eight-law self-forcing subsets. In any such subset
    # every pair of each law has another holder: give its two members zero,
    # the other distinctions of their groups one, and the third group zero.
    # This violates only laws holding that pair. Fixing the first member now
    # requires at least four laws, since each second or third member used
    # needs at least two partners. At least two first members occur. At eight,
    # each has the same four pairs, all choices of two second and two third
    # distinctions, since every second-third pair also needs two holders.
    addresses = {law: i for i, law in enumerate(laws)}
    available = {(a, b): set() for a in range(27) for b in range(27, 54)}
    for a, b, c in laws:
        available[a, b].add(c)
    found = []
    for aa in combinations(range(27), 2):
        for bb in combinations(range(27, 54), 2):
            common = set.intersection(*(available[x] for x in product(aa, bb)))
            for cc in combinations(sorted(common), 2):
                found.append(tuple(addresses[t] for t in product(aa, bb, cc)))
    return found


def eight_controls(queries, eights, pilot):
    full = frozenset(range(len(queries.laws)))
    populations = {'same parity': Counter(), 'opposite parity': Counter()}
    one_removed = 0
    samples = {}
    tested = eights[:2] if pilot else eights
    for members in tested:
        group = frozenset(members)
        for i in members:
            assert all(not queries.equal_possible(group - {i}, i, bit) for bit in (0, 1))
            one_removed += 1
        for u, v in combinations(range(8), 2):
            pair = {members[u], members[v]}
            parity = 'same parity' if u.bit_count() % 2 == v.bit_count() % 2 else 'opposite parity'
            only = [i for i in pair if not queries.equal_possible(group - pair, i)]
            surrounding = [i for i in pair if not queries.equal_possible(full - pair, i)]
            populations[parity][f'forced in eight-law set {len(only)}, forced in parent {len(surrounding)}'] += 1
            assert len(only) == (2 if parity == 'same parity' else 0)
            if parity == 'opposite parity' and surrounding and 'local success, parent failure' not in samples:
                samples['local success, parent failure'] = {'eight laws': sorted(group),
                    'two removed': sorted(pair), 'forced by other parent laws': sorted(surrounding)}
    occurrences = Counter(i for members in eights for i in members)
    distinct_markers = sum(any(occurrences[i] == 1 for i in members) for members in eights)
    return {'complete eight-law sets': len(eights), 'union laws': len(set().union(*eights)),
            'products with a law unique to that product': distinct_markers,
            'nonempty self-forcing subsets, lower bound from distinct unions': 2 ** distinct_markers - 1,
            'individual single removals checked within those sets, both equal words': one_removed,
            'pair counts, with multiplicity across sets': {p: dict(sorted(c.items())) for p,c in populations.items()},
            'examples': samples}


def source_stages():
    for p in sorted(OUT.glob('third3_*.json')) + sorted(OUT.glob('min_*.json')):
        record = load(p)
        yield p.name, record['kept'], record
    for p in sorted((OUT / 'invalid').glob('*.json')):
        record = load(p)
        yield 'invalid/' + p.name, record['kept'], record
    for p in sorted(OUT.glob('forward_*.json')):
        record = load(p)
        yield p.name, record['order'], record
    for p in sorted(OUT.glob('lean_*.json')):
        contents = load(p)
        entries = contents if isinstance(contents, list) else [contents]
        for entry in entries:
            for run in entry.get('runs', entry.get('removal runs', [])):
                if 'order' in run:
                    yield f"{p.name}/{entry.get('pool', 'upper')}/{run['mode']}/{run['seed']}", run['order'], run


def stage_controls(queries, eights, pilot):
    by_subset = {}
    reports = {}
    stages = source_stages()
    if pilot:
        stages = islice(stages, 3)
    for label, sequence, raw in stages:
        present = frozenset(sequence)
        assert len(sequence) == len(present)
        if present not in by_subset:
            forced = queries.missing(present)
            largest, sizes = queries.peel(present)
            by_subset[present] = (largest, sizes, forced)
        largest, sizes, forced = by_subset[present]
        report = {'laws': len(present), 'missing laws forced': forced,
                  'largest self-forcing subset, round sizes': sizes,
                  'largest self-forcing subset size': len(largest)}
        if isinstance(raw.get('core'), list):
            report['recorded core membership matches'] = set(raw['core']) == largest
            assert report['recorded core membership matches']
        if 'minimal' in raw:
            witness = set(raw['minimal'])
            assert witness <= largest
            assert queries.peel(witness)[0] == witness
            assert all(not queries.peel(witness - {i})[0] for i in witness)
            boxes = [sorted(g) for g in eights if set(g) <= present]
            report.update({'recorded inclusion-minimal subset size': len(witness),
                           'laws in the inclusion-minimal subset': sorted(witness),
                           'missing laws forced by the inclusion-minimal subset': queries.missing(witness),
                           'eight-law products missing both parities from that subset': sum(
                               all(any(t not in witness for j, t in enumerate(g) if j.bit_count() % 2 == parity)
                                   for parity in (0, 1)) for g in eights),
                           'eight-law sets in same retained stage': len(boxes),
                           'one eight-law set in that stage': boxes[0] if boxes else None})
        if 'order' in raw and raw['order'] and not label.startswith('invalid/'):
            assert not forced and not largest, label
        reports[label] = report
    stages_by_outcome = Counter()
    for largest, _, forced in by_subset.values():
        label = f'largest size {len(largest)}, missing forced {len(forced)}'
        stages_by_outcome[label] += 1
    return {'record occurrences': len(reports), 'distinct law collections': len(by_subset),
            'distinct collections by outcome': dict(sorted(stages_by_outcome.items())),
            'results': reports}


def pool_controls(queries, pilot):
    before = load(PRIOR / 'spare_witness.json')
    records = {}
    for size, label in ((35, 'top-necessary witness'), (40, 'every law needed at some specified layer')):
        two = set(before[label]['law indices in birth order'])
        for record in load(OUT / f'lean_{size}.json'):
            kind = record['pool']
            present = set()
            for i in range(343):
                upper = i // 7 in two
                lower = i % 49 in two
                if {'upper': upper, 'lower': lower, 'both': upper and lower}[kind]:
                    present.add(i)
            omitted = queries.missing(present)
            chosen, sizes = queries.peel(present)
            assert (len(present), len(omitted), len(chosen)) == (
                record['pool laws'], record['laws added by closure'], record['self-forcing core'])
            records[f'{size} {kind}'] = {'laws': len(present), 'missing laws forced': omitted,
                                         'simultaneous peel sizes': sizes}
            if pilot:
                return records
    return records


def removal_run_sizes(pilot):
    # The search tries groups of size two or three only. The initial and
    # terminal cardinalities and the number of steps determine both counts.
    # Exact retained members are available for only some stopped searches.
    records = []
    for path in sorted(OUT.glob('third3_*.json')) + sorted(OUT.glob('lean_*.json')):
        data = load(path)
        if path.name.startswith('third3_'):
            runs = [(343, data)]
        else:
            pools = data if isinstance(data, list) else [data]
            runs = [(pool['pool laws'] + pool.get('laws added by closure', 0), run)
                    for pool in pools for run in pool.get('removal runs', pool.get('runs', []))]
        for start, run in runs:
            stop = run['kept'] if isinstance(run['kept'], int) else len(run['kept'])
            steps = run['removal steps']
            triples = start - stop - 2 * steps
            assert 0 <= triples <= steps
            records.append((run['stuck'], start, stop, steps - triples, triples))
        if pilot and records:
            break
    totals = {}
    for stopped, name in ((False, 'finished'), (True, 'stuck')):
        subset = [r for r in records if r[0] == stopped]
        totals[name] = {'record occurrences': len(subset), 'pair removals': sum(r[3] for r in subset),
                        'triple removals': sum(r[4] for r in subset)}
        if not stopped:
            counts = Counter(f'{r[1]} to {r[2]}' for r in subset)
            totals[name]['by endpoint size'] = dict(sorted(counts.items()))
    return totals


def domain_controls(queries, eights, pilot):
    full = frozenset(range(343))
    chosen, rounds = queries.peel(full)
    assert chosen == set().union(*eights)
    record = load(OUT / 'core_minimal.json')
    minimal = frozenset(record['minimal self-forcing set'])
    assert [list(queries.laws[i]) for i in sorted(minimal)] == record['laws']
    assert [list(divmod(i // 7, 7)) + [i % 7] for i in sorted(minimal)] == record['words']
    assert queries.peel(minimal)[0] == minimal
    assert all(not queries.peel(minimal - {i})[0] for i in minimal)
    tests = {'full parent peel sizes': rounds,
             'full parent fixed set is exactly union of eight-law sets': True,
             'additional inclusion-minimal self-forcing set': sorted(minimal)}

    # Two laws with disjoint distinctions pass the faithfulness test and the
    # unconstrained peel. Neither can follow the other in a pair-rule order.
    i, j = next((0,j) for j, law in enumerate(queries.laws) if not set(law) & set(queries.laws[0]))
    disconnected = {i, j}
    assert not queries.missing(disconnected) and not queries.peel(disconnected)[0]
    tests['faithful empty-core pair-rule counterexample without connectivity'] = sorted(disconnected)

    # Enumerate every member-subset of one complete eight-law set, including
    # the faithful full set supplied at the start.
    group = frozenset(eights[0])
    accepted = Counter()
    grown = {frozenset()}
    for count in range(1, 9):
        for items in combinations(sorted(group), count):
            subset = frozenset(items)
            if queries.missing(subset):
                continue
            accepted[count] += 1
            if count == 1 or any(subset - {i} in grown and any(
                    len(set(queries.laws[i]) & set(queries.laws[j])) == 2 for j in subset - {i}) for i in subset):
                grown.add(subset)
    tests['first eight-law set, all member subsets'] = {
        'laws': sorted(group), 'checked nonempty subsets': 255,
        'faithful by number of laws': dict(sorted(accepted.items())),
        'reachable by number of laws, including empty start': dict(sorted(Counter(map(len, grown)).items()))}
    return tests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    laws = tower()
    assert len(laws) == len(set(laws)) == 343
    queries = Implications(laws)
    started = monotonic()
    out = {'pilot': args.pilot}
    elapsed = {}

    def record(key, fn):
        tick = monotonic()
        out[key] = fn()
        elapsed[key] = round(monotonic() - tick, 3)

    record('parent faithfulness', lambda: projections(laws, args.pilot))
    tick = monotonic()
    eights = eight_sets(laws)
    elapsed['enumeration of eight-law sets'] = round(monotonic() - tick, 3)
    record('eight-law removals', lambda: eight_controls(queries, eights, args.pilot))
    record('theorem and scope controls', lambda: domain_controls(queries, eights, args.pilot))
    record('lean starting pools', lambda: pool_controls(queries, args.pilot))
    record('retained stages', lambda: stage_controls(queries, eights, args.pilot))
    record('removal groups inferred from archived sizes', lambda: removal_run_sizes(args.pilot))
    queries.solver.delete()
    out['seconds by check'] = elapsed
    out['seconds'] = round(monotonic() - started, 3)
    args.output.write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps({'pilot': args.pilot, 'seconds by check': elapsed,
                      'record occurrences': out['retained stages']['record occurrences']}))


if __name__ == '__main__':
    main()
