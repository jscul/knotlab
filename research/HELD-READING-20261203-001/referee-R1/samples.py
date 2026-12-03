"""Recount saved births and disprove proposed holdings by exhibiting allowed states.

Read the consolidated rows once. With all the proposed tower laws included,
the state set is contained in that of any intermediate stage. A pair of states
which disagrees about a proposed holding here rules it out in every prefix.
"""
import argparse
import json
import random
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
RECORDS = HERE.parents[1] / 'TOWER-AMONG-20261203-001' / 'out'
SAMPLES = ('a_h1_before', 'a_h1_batch', 'a_h1_during', 'a_h2_before_all',
           'a_h2_during_all', 'a_h3_before_all')


@lru_cache(None)
def tower(height):
    n = 3 ** height
    return tuple((a, n + a, 2*n + c) for a, c in product(range(n), repeat=2)
                 if all((c // 3**p - a // 3**p) % 3 in (0, 1) for p in range(height)))


def count_gadget_parts(knots, size):
    candidates = Counter()
    for triple in set(tuple(sorted(t)) for t in knots):
        for first, second in combinations(triple, 2):
            if second < size and first // 3 == second // 3:
                other, = set(triple) - {first, second}
                if other // 3 != first // 3:
                    candidates[first // 3, other] += 1
    return max(candidates.values(), default=0)


@lru_cache(600)
def semantic_holds(height, neighbours):
    base = tower(height)
    n = 3 ** (height + 1)
    raw = sorted(set(range(n)) | set(x for t in neighbours for x in t))
    next_id = raw[-1] + 2
    rules = []
    for triple in base + neighbours:
        names = [v + 1 for v in triple]
        rules.extend([names, [-v for v in names]])
    roots = []
    previous = list(range(1, n + 1))
    while len(previous) > 3:
        layer = []
        for i in range(0, len(previous), 3):
            root = next_id
            next_id += 1
            for a, b in combinations(previous[i:i+3], 2):
                rules.extend(([-a, -b, root], [a, b, -root]))
            layer.append(root)
        roots.extend(layer)
        previous = layer

    fresh = next_id
    # A column is a bit string across witnessed allowed states. Equality or
    # opposition survives screening only when its columns agree up to a flip.
    with Solver(bootstrap_with=rules) as s:
        rng = random.Random(734129)
        columns = [0] * fresh
        mask = 0
        def remember():
            nonlocal mask
            for v in s.get_model():
                a = abs(v)
                if a < fresh:
                    columns[a] = (columns[a] << 1) | (v > 0)
            mask = 2*mask + 1
        for _ in range(12):
            s.set_phases([(x+1) * rng.choice((-1, 1)) for x in raw])
            if not s.solve():
                return {'inconsistent': True}
            remember()
        hits = []
        for j, r in enumerate(roots):
            for x in raw:
                a = x + 1
                # Because both readings and laws respect a global flip, pinning
                # r false decides both complementary words in one call.
                if columns[a] == columns[r]:
                    if s.solve(assumptions=[-r, a]):
                        remember()
                    else:
                        hits.append([j, x, 'equal'])
                if columns[a] == (mask ^ columns[r]):
                    if s.solve(assumptions=[-r, -a]):
                        remember()
                    else:
                        hits.append([j, x, 'opposite'])
    return {'inconsistent': False, 'holds': hits, 'reading_distinction_pairs': len(roots)*len(raw)}


def run(args):
    totals = Counter()
    parts = Counter()
    by_file = {}
    exceptions = []
    for name in SAMPLES:
        t0 = perf_counter()
        subtotal = Counter()
        for i, line in enumerate((RECORDS / (name+'.jsonl')).open()):
            if args.pilot and i >= args.pilot:
                break
            d = json.loads(line)
            height = d['h'] + 1
            knots = tuple(sorted({tuple(sorted(t)) for t in d['neighbours']}))
            size = 3 ** (height + 1)
            parts[count_gadget_parts(knots, size)] += 1
            result = semantic_holds(height, knots)
            subtotal['rows'] += 1
            if result.get('inconsistent') or result['holds']:
                # If a member equals its own bottom majority, the source
                # triple misses the mixed word in which that member is the
                # minority. Every triple at an admitted stage has all mixed
                # words. This also applies to a not-yet-held member, which is
                # freely assignable before its first appearance.
                certified = (not result['inconsistent'] and not d['grown stage faithful']
                             and all(j < size // 3 and x // 3 == j and sign == 'equal'
                                     for j, x, sign in result['holds']))
                exceptions.append({'file': name, 'row': i+1, 'seed': d['seed'],
                                   'under_all_proposed_laws': result,
                                   'excluded_at_admitted_stages_by_mixed_word': certified})
                subtotal['rows_unresolved_by_full_tower_alone'] += 1
                if not certified:
                    subtotal['unresolved_rows'] += 1
            subtotal['reading_distinction_pairs'] += result.get('reading_distinction_pairs', 0)
        totals.update(subtotal)
        by_file[name] = {**subtotal, 'wall_seconds': round(perf_counter()-t0, 3)}
    out = {'scope': 'All signed identifications of every recursive reading with every original or outside distinction, including block members. The full proposed tower implies every partial stage used in that sample.',
           'sample_rows': by_file, 'totals': totals, 'maximum_parts_histogram': dict(sorted(parts.items())),
           'full_tower_exceptions': exceptions,
           'rows_certified_free_of_semantic_holdings': totals['rows'] - totals['unresolved_rows'],
           'independent_saved_sample_comparison': None}
    if not args.pilot:
        saved = json.loads((HERE.parent/'out'/'scan.json').read_text())
        out['independent_saved_sample_comparison'] = (
            saved['sampled stages'] == totals['rows']
            and saved['stages holding a reading'] == totals['unresolved_rows'] == 0
            and {int(k): v for k, v in saved['most gadget knots on one block with one output: stages'].items()} == parts)
    if args.pilot:
        print(json.dumps(out, indent=2))
    else:
        (HERE / 'sample_counts.json').write_text(json.dumps(out, indent=2)+'\n')
        print(json.dumps(totals), 'exception rows:', len(exceptions))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', type=int, default=0, help='first rows of each source file')
    args = parser.parse_args()
    # Three negative-majority gadgets followed by a fourth give a positive
    # height-two reading even though no knot holds two raw blocks' readings.
    controls = []
    for members, o in [((0, 1, 2), 27), ((3, 4, 5), 28), ((6, 7, 8), 29),
                       ((27, 28, 29), 30)]:
        controls.extend((*pair, o) for pair in combinations(members, 2))
    assert sorted(semantic_holds(2, tuple(controls))['holds']) == [
        [0, 27, 'opposite'], [1, 28, 'opposite'], [2, 29, 'opposite'], [9, 30, 'equal']]
    run(args)
