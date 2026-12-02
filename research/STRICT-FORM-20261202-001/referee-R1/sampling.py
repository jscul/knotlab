"""Recount the archived deletion samples, closures, and joins. No study imports.

Run from the workspace root with OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
and .venv/bin/python -B. Use --pilot for a small timing run. The full run
prints JSON to stdout. The registered gate is called on the strict samples,
their closures, and all terminal join stages. The sample-wide gate recount
uses the exact three-group reduction in extra_bonds.
"""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
import math
from pathlib import Path
import random
import re
import sys
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE.parent / 'out'
GATE_DIR = (ROOT / 'experiments' / 'KNOTS-ALONE-20261111-001A'
            / 'KNOTS-ALONE-20261111-001A-E001_knots_alone_census')
GATE_SHA = 'aee9a2eda0907064b89eae4fe4badddb22b80fecb62bd91d5a5fa448397010de'
CROSSINGS = ((0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7),
             (2, 4, 7), (2, 4, 8), (2, 5, 8))
BLOCKS = tuple(tuple(range(3 * index, 3 * index + 3)) for index in range(9))
POOL = tuple(law for crossing in CROSSINGS for law in product(*(BLOCKS[i] for i in crossing)))
POOL_SET = set(POOL)
GROUPS = (range(9), range(9, 18), range(18, 27))
CROSS_GROUP_TRIPLES = tuple(product(*GROUPS))
GATE_TRIPLES = POOL + tuple(law for law in CROSS_GROUP_TRIPLES if law not in POOL_SET)
MID = tuple(range(28, 37))
TOP = (37, 38, 39)
CROSS_ZERO = tuple(tuple(-MID[index] for index in crossing) for crossing in CROSSINGS)
TOP_ZERO = [-variable for variable in TOP]
ORDER = range(len(POOL))
NEIGHBORS = tuple(sum(1 << j for j, other in enumerate(POOL) if len(set(law) & set(other)) == 2)
                  for law in POOL)
FULL_MASK = (1 << len(POOL)) - 1
LOW_BLOCK_WORDS = tuple(word for word in product((0, 1), repeat=3) if sum(word) < 2)
LOW_CROSS_WORDS = tuple(product(LOW_BLOCK_WORDS, repeat=3))


def top_words_from_crossings():
    words = set()
    for word in product((0, 1), repeat=9):
        if all(0 < sum(word[i] for i in crossing) < 3 for crossing in CROSSINGS):
            words.add(tuple(int(sum(word[i:i + 3]) >= 2) for i in (0, 3, 6)))
    assert words == set(product((0, 1), repeat=3)) - {(0, 0, 0), (1, 1, 1)}
    return sorted(words)


def read_json(path):
    return json.loads(path.read_text())


def require_fields(actual, expected, context):
    differences = {key: (actual[key], value) for key, value in expected.items()
                   if actual[key] != value}
    if differences:
        raise ValueError(f'{context}: archived and recounted values differ: {differences}')


def law_clauses(laws):
    for law in laws:
        yield [distinction + 1 for distinction in law]
        yield [-distinction - 1 for distinction in law]


def majority_clauses(inputs, output):
    for word in product((0, 1), repeat=3):
        reject_word = [variable if not bit else -variable for variable, bit in zip(inputs, word)]
        yield reject_word + ([output] if sum(word) >= 2 else [-output])


def selected_solver(laws):
    clauses = []
    for block, out in zip(BLOCKS, MID):
        clauses.extend(majority_clauses([index + 1 for index in block], out))
    for group, out in enumerate(TOP):
        clauses.extend(majority_clauses(MID[3 * group:3 * group + 3], out))
    for index, law in enumerate(laws):
        clauses.extend(clause + [-40 - index] for clause in law_clauses((law,)))
    return Solver(bootstrap_with=clauses)


def components(laws):
    holders = {}
    parent = list(range(len(laws)))

    def root(index):
        while parent[index] != index:
            index = parent[index]
        return index

    for index, law in enumerate(laws):
        for pair in combinations(law, 2):
            previous = holders.setdefault(pair, index)
            parent[root(index)] = root(previous)
    sizes = Counter(root(index) for index in range(len(laws)))
    return len(sizes), sizes[root(0)]


def extra_bonds(laws, stop_at_first=False):
    """Every pair and every triple in at most two groups is free.

    Fix two groups to opposite constants, leaving the third free. For a
    triple within one group, fix both unmentioned groups. For two places
    in one group and one in another, leave the two-place group free and use
    the given bit for the group with one place. For a mixed word across all
    groups, fix each group to its requested bit. Complementation then leaves
    only 000 to test on cross-group triples that are absent from the stage.
    """
    listed = set(laws)
    extra = []
    with Solver(bootstrap_with=law_clauses(laws)) as solver:
        for law in GATE_TRIPLES:
            if law not in listed and not solver.solve(assumptions=[-distinction - 1 for distinction in law]):
                extra.append(law)
                if stop_at_first:
                    break
    return extra


def registered_gate(laws):
    from knots_alone import LAWS, read_law_sat

    return read_law_sat(27, sorted(laws), LAWS['NAE'])


def check_registered(laws, extra):
    registered = registered_gate(laws)
    require_fields(registered, {'allowed': True, 'frozen': 0, 'ties': 0, 'native': True,
                               'extra_bonds3': len(extra), 'faithful': not extra}, 'registered gate')


def stage_metrics(laws, target):
    """Check the binding goals and classify each law under individual deletion."""
    part_count, first_part_size = components(laws)
    held = Counter(distinction for law in laws for distinction in law)
    needed, forced, target_removals, removals_holding, removals_connected = [], [], [], [], []
    with selected_solver(laws) as solver:
        full = list(range(40, 40 + len(laws)))
        top_bound = not solver.solve(assumptions=full + TOP_ZERO)
        bound_crossings = [i for i, word in enumerate(CROSS_ZERO)
                           if not solver.solve(assumptions=full + list(word))]
        for i, law in enumerate(laws):
            rest = full[:i] + full[i + 1:]
            if solver.solve(assumptions=rest + TOP_ZERO):
                needed.append(i)
                continue
            if not solver.solve(assumptions=rest + [-distinction - 1 for distinction in law]):
                forced.append(i)
            if target == 'crossings' and any(solver.solve(assumptions=rest + list(word)) for word in CROSS_ZERO):
                continue
            target_removals.append(i)
            if any(held[distinction] == 1 for distinction in law):
                continue
            removals_holding.append(i)
            if part_count == 1 and components(laws[:i] + laws[i + 1:])[0] == 1:
                removals_connected.append(i)
    return {'top bound': top_bound, 'bound crossings': bound_crossings, 'needed': needed, 'forced': forced,
            'removable for target alone': target_removals, 'removable preserving target and holding': removals_holding,
            'removable preserving target, holding and connection': removals_connected,
            'distinctions held': len(held), 'parts': part_count, 'first law part size': first_part_size}


def direct_crossings(stage):
    count = 0
    for i in range(7):
        local = [(index // 9 % 3, index // 3 % 3, index % 3)
                 for index in stage if index // 27 == i]
        count += all(any(a[x] == b[y] == c[z] for x, y, z in local) for a, b, c in LOW_CROSS_WORDS)
    return count


def mask_indices(mask):
    while mask:
        lowest = mask & -mask
        yield lowest.bit_length() - 1
        mask ^= lowest


def component_masks(mask):
    parts = []
    while mask:
        reached = 0
        frontier = mask & -mask
        while frontier:
            reached |= frontier
            mask ^= frontier
            neighbors = 0
            for index in mask_indices(frontier):
                neighbors |= NEIGHBORS[index]
            frontier = neighbors & mask
        parts.append(reached)
    return parts


def retains_target(solver, stage, target):
    chosen = [40 + index for index in stage]
    if target == 'top':
        return not solver.solve(assumptions=chosen + TOP_ZERO)
    return all(not solver.solve(assumptions=chosen + list(word)) for word in CROSS_ZERO)


def greedy_delete(solver, initial, order, target, max_parts):
    stage = list(initial)
    mask = sum(1 << index for index in initial)
    held = Counter(distinction for index in initial for distinction in POOL[index])
    for index in order:
        if any(held[distinction] == 1 for distinction in POOL[index]):
            continue
        remaining = [other for other in stage if other != index]
        remaining_mask = mask ^ (1 << index)
        if max_parts is not None and len(component_masks(remaining_mask)) > max_parts:
            continue
        if retains_target(solver, remaining, target):
            stage = remaining
            mask = remaining_mask
            held.subtract(POOL[index])
    return sorted(stage), mask


def sample_files():
    arms = {'crossings': [], 'crossings kept connected': [], 'top': []}
    for path in sorted(OUT.glob('sample[23]_*.json')):
        kind, connected, first = re.fullmatch(r'sample([23])_(conn_)?(\d+)\.json', path.name).groups()
        arm = 'top' if kind == '3' else 'crossings kept connected' if connected else 'crossings'
        rows = read_json(path)
        seeds = [row['seed'] for row in rows]
        assert seeds == list(range(int(first), int(first) + len(rows))), path
        log = path.with_suffix('.log')
        if log.exists():
            final = json.loads(log.read_text().splitlines()[-1])
            assert final['samples'] == len(rows), path
        arms[arm].append((int(first), path, rows))
    for files in arms.values():
        files.sort()
    return arms


def sample_audit(arms, pilot):
    aggregate = {}
    strict = []
    for arm, files in arms.items():
        known = {}
        endpoints = set()
        counts = Counter()
        distribution = Counter()
        witnesses = {}
        faithful_needed = Counter()
        target = 'top' if arm == 'top' else 'crossings'
        enforced_parts = 1 if arm == 'crossings kept connected' else None
        coverage = []
        replayed = []
        recount_time = 0.0
        with selected_solver(POOL) as solver:
            for first, path, rows in files:
                assert not known.keys() & {row['seed'] for row in rows}, path
                coverage.append({'file': path.name, 'first seed': first,
                                 'last seed': first + len(rows) - 1, 'rows': len(rows)})
                known.update((row['seed'], row['stage']) for row in rows)
                verify_rows = rows[:30] if pilot else rows
                for index, row in enumerate(verify_rows):
                    stage = row['stage']
                    assert stage == sorted(set(stage)) and all(i in ORDER for i in stage), (path, row['seed'])
                    cases = {0, 1, 2} if pilot else {0, 1, 2, len(rows) // 2, len(rows) - 1}
                    if index in cases:
                        order = random.Random(row['seed']).sample(ORDER, len(ORDER))
                        replay, _ = greedy_delete(solver, ORDER, order, target, enforced_parts)
                        assert replay == stage, (path, row['seed'], replay, stage)
                        replayed.append(row['seed'])
                    started = perf_counter()
                    laws = [POOL[i] for i in stage]
                    data = stage_metrics(laws, target)
                    assert data['distinctions held'] == 27 and data['top bound'], (path, row['seed'])
                    bound = len(data['bound crossings'])
                    needed, forced = len(data['needed']), len(data['forced'])
                    connected = data['parts'] == 1
                    faithful = not extra_bonds(laws, stop_at_first=True)
                    every_law_needed = needed == len(laws)
                    strict_reading = bound == 7 and every_law_needed
                    reading_d = bound == 7 and needed + forced == len(laws)
                    facts = {'laws': len(laws), 'connected': connected, 'faithful': faithful}
                    if target == 'crossings':
                        assert bound == 7, (path, row['seed'])
                        facts.update({'needed at the top': needed, 'forced by the rest': forced,
                                      'reading d': reading_d, 'strict': strict_reading,
                                      'per crossing': [sum(i // 27 == j for i in stage) for j in range(7)]})
                    else:
                        facts.update({'crossings bound': bound, 'strict': bound == 7})
                    require_fields(row, facts, (path, row['seed']))
                    if target == 'top':
                        counts['eligible for closure under archived rule'] += bound == 7 or connected
                        counts['rows with closure fields'] += 'extra bonds' in row
                        counts['strict label disagrees with reading'] += row['strict'] != strict_reading
                    if strict_reading:
                        strict.append((path, row))
                    counts.update({'checked': 1, 'strict': strict_reading, 'reading d': reading_d,
                                   'connected': connected, 'faithful': faithful,
                                   'strict and faithful': strict_reading and faithful,
                                   'strict and connected': strict_reading and connected,
                                   'every law needed at the top': every_law_needed,
                                   'any law forced by the rest': bool(forced)})
                    if faithful:
                        faithful_needed[(needed, len(laws))] += 1
                    for key in ('removable for target alone', 'removable preserving target and holding',
                                'removable preserving target, holding and connection'):
                        counts[f'rows with a law {key}'] += bool(data[key])
                        if data[key] and key not in witnesses:
                            position = data[key][0]
                            remainder = laws[:position] + laws[position + 1:]
                            witnesses[key] = {
                                'file': path.name, 'seed': row['seed'], 'law index': stage[position],
                                'law': laws[position], 'laws before deletion': len(laws),
                                'distinctions lost': sorted(set(range(27)) - {v for law in remainder for v in law}),
                                'parts before deletion': data['parts'], 'parts after deletion': components(remainder)[0],
                            }
                    endpoints.add(tuple(stage))
                    distribution[bound] += 1
                    recount_time += perf_counter() - started
                    if index in cases:
                        check_registered(laws, extra_bonds(laws))
        print(f'{arm}: {counts["checked"]} endpoint checks in {recount_time:.2f} s', file=sys.stderr)
        aggregate[arm] = {'counts': counts, 'distinct checked endpoints': len(endpoints), 'coverage': coverage,
                          'seeds replayed': replayed, 'distribution of number of crossings bound': distribution,
                          'first examples by deletion test': witnesses,
                          'needed and total laws among faithful stages':
                              [[need, size, count] for (need, size), count in sorted(faithful_needed.items())]}
    return aggregate, strict


def closure_audit(strict):
    closure_records = {row['seed']: row for row in
                       map(json.loads, (OUT / 'closure_strict.jsonl').read_text().splitlines())}
    summary = {row['seed']: row for row in read_json(OUT / 'strict_stages_read.json')}
    results = []
    for path, row in strict:
        seed, stage = row['seed'], row['stage']
        laws = [POOL[i] for i in stage]
        added = extra_bonds(laws)
        check_registered(laws, added)
        closed = laws + added
        after = extra_bonds(closed)
        check_registered(closed, after)
        before_parts, before_first = components(laws)
        data = stage_metrics(closed, 'crossings')
        closed_connected = data['parts'] == 1
        assert len(data['bound crossings']) == 7 and data['top bound']
        need, forced = len(data['needed']), len(data['forced'])
        assert set(range(len(laws), len(closed))) <= set(data['forced'])
        direct = direct_crossings(stage)
        recounted = {'file': path.name, 'seed': seed, 'laws': len(laws),
                     'crossings bound by their own laws alone': direct, 'closed laws': len(closed),
                     'closed needed at the top': need, 'closed forced': forced,
                     'closed reading d': need + forced == len(closed), 'closed faithful': not after,
                     'closed connected': closed_connected}
        require_fields(summary[seed], {key: value for key, value in recounted.items() if key != 'file'}, seed)
        kinds = Counter('under a crossing' if law in POOL_SET else 'other' for law in added)
        require_fields(closure_records[seed], {'laws': len(laws), 'free pairs': math.comb(27, 2),
                       'extra bonds': len(added), 'all not-all-equal': True,
                       'connected': [before_parts == 1, before_first], 'closed laws': len(closed),
                       'closed faithful (registered)': not after,
                       'closed connected': [closed_connected, data['first law part size']],
                       'added triples by kind': kinds}, seed)
        results.append({**recounted, 'parts before closure': before_parts, 'parts after closure': data['parts'],
                        'added implied triples': added, 'original laws forced in the closure': forced - len(added),
                        'laws neither needed nor forced': [closed[i] for i in range(len(closed))
                                                          if i not in data['needed'] and i not in data['forced']]})
    return results


def replay_join(start, rng_seed, budget):
    rng = random.Random(rng_seed)
    stage = start.copy()
    mask = sum(1 << i for i in stage)
    parts = component_masks(mask)
    counts = Counter()
    observed_proposals = set()
    with selected_solver(POOL) as solver:
        for _ in range(budget):
            candidates = list(mask_indices(FULL_MASK ^ mask))
            bridges = [i for i in candidates if sum(bool(NEIGHBORS[i] & part) for part in parts) >= 2]
            eligible = bridges or [i for i in candidates if NEIGHBORS[i] & mask]
            addition = rng.choice(eligible)
            after_addition = mask | (1 << addition)
            initial = stage + [addition]
            order = rng.sample(initial, len(initial))
            proposal, proposal_mask = greedy_delete(solver, initial, order, 'crossings',
                                                     len(component_masks(after_addition)))
            new_parts = component_masks(proposal_mask)
            observed_proposals.add(proposal_mask)
            counts['proposals'] += 1
            counts['added a law sharing a pair with multiple parts'] += bool(bridges)
            counts['proposals connected after deletion'] += len(new_parts) == 1
            chosen = [40 + index for index in proposal]
            strict = all(solver.solve(assumptions=chosen[:i] + chosen[i + 1:] + TOP_ZERO)
                         for i in range(len(proposal)))
            counts['strict proposals'] += strict
            if strict and len(new_parts) <= len(parts):
                counts['accepted proposals'] += 1
                counts['accepted proposals that changed the stage'] += proposal_mask != mask
                stage, mask, parts = proposal, proposal_mask, new_parts
            if len(parts) == 1:
                break
    counts['distinct stages proposed'] = len(observed_proposals)
    return stage, len(parts), counts


def join_audit(pilot):
    results = []
    replay_time = 0.0
    for path in sorted(OUT.glob('join_*.json')):
        archived = read_json(path)
        source, seed = archived['start']
        original = next(row for row in read_json(OUT.parent / source) if row['seed'] == seed)
        start = original['stage']
        steps = min(60, archived['steps']) if pilot else archived['steps']
        started = perf_counter()
        replay, parts, counts = replay_join(start, archived['rng seed'], steps)
        replay_time += perf_counter() - started
        laws = [POOL[i] for i in archived['stage']]
        gate_bonds = extra_bonds(laws)
        check_registered(laws, gate_bonds)
        data = stage_metrics(laws, 'crossings')
        start_parts, _ = components([POOL[i] for i in start])
        require_fields(archived, {'parts at start': start_parts, 'fewest parts': data['parts'],
                       'final laws': len(laws), 'final strict': len(data['bound crossings']) == 7
                       and len(data['needed']) == len(laws)}, path.name)
        if steps == archived['steps']:
            assert (replay, parts, counts['proposals']) == (archived['stage'], data['parts'], steps), path
        results.append({'file': path.name, 'starting sample': source, 'starting sample seed': seed,
                        'join seed': archived['rng seed'], 'parts at start': start_parts,
                        'parts in archived final stage': data['parts'], 'parts after replay': parts,
                        'steps recorded': archived['steps'], 'steps independently replayed': steps,
                        'archived final stage faithful': not gate_bonds, 'archived final stage strict': True,
                        'archived final stage extra bonds': len(gate_bonds), 'counts': counts})
    print(f'{sum(result["steps independently replayed"] for result in results)} join steps in {replay_time:.2f} s',
          file=sys.stderr)
    return results


def deletion_control():
    """Find a deletion order that can reach a known strict stage in every arm."""
    target = read_json(OUT / 'strict7_on_on.json')['stage']
    mask = sum(1 << i for i in target)
    assert len(component_masks(mask)) == 1
    added_in_order = []
    reached = mask
    while reached != FULL_MASK:
        incoming = [i for i in mask_indices(FULL_MASK ^ reached) if NEIGHBORS[i] & reached]
        assert incoming
        added_in_order.extend(incoming)
        reached |= sum(1 << i for i in incoming)
    delete_order = list(reversed(added_in_order)) + target
    result = {'source': 'strict7_on_on.json', 'laws': len(target), 'order': delete_order, 'arms reaching target': []}
    with selected_solver(POOL) as solver:
        for arm, binding, max_parts in [('crossings', 'crossings', None),
                                        ('crossings kept connected', 'crossings', 1), ('top', 'top', None)]:
            ending, _ = greedy_delete(solver, ORDER, delete_order, binding, max_parts)
            assert ending == sorted(target), (arm, ending)
            result['arms reaching target'].append(arm)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    assert sha256((GATE_DIR / 'knots_alone.py').read_bytes()).hexdigest() == GATE_SHA
    sys.path.insert(0, str(GATE_DIR))
    top_words = top_words_from_crossings()
    arms = sample_files()
    started = perf_counter()
    samples, strict = sample_audit(arms, args.pilot)
    print(f'Sample recount: {perf_counter() - started:.2f} s', file=sys.stderr)
    if args.pilot:
        all_plain = [(path, row) for _, path, rows in arms['crossings'] for row in rows]
        strict = [(path, row) for path, row in all_plain if row['strict']]
        strict = strict[:1]
    started = perf_counter()
    closures = closure_audit(strict)
    control_order = deletion_control()
    print(f'Closure and deletion control: {perf_counter() - started:.2f} s', file=sys.stderr)
    started = perf_counter()
    joins = join_audit(args.pilot)
    print(f'Join recount: {perf_counter() - started:.2f} s', file=sys.stderr)
    plain_rows = {row['seed']: row for _, _, rows in arms['crossings'] for row in rows}
    connected_rows = {row['seed']: row for _, _, rows in arms['crossings kept connected'] for row in rows}
    overlap = plain_rows.keys() & connected_rows.keys()
    plain_rate = sum(row['strict'] for row in plain_rows.values()) / len(plain_rows)
    control = {'matched seed count': len(overlap),
               'plain strict on matched seeds': sum(plain_rows[seed]['strict'] for seed in overlap),
               'kept-connected strict on matched seeds': sum(connected_rows[seed]['strict'] for seed in overlap),
               'same endpoint on matched seeds': sum(plain_rows[seed]['stage'] == connected_rows[seed]['stage']
                                                    for seed in overlap),
               'hypothetical independent equal-rate zero-hit probability': (1 - plain_rate) ** len(connected_rows),
               'weighting': 'Full pool, seed selects law deletion order. The connected arm also preserves connection.'}
    if not args.pilot:
        assert [samples[arm]['counts']['checked'] for arm in arms] == [12000, 4000, 5010]
        assert set(plain_rows) == set(range(12000)) and set(connected_rows) == set(range(4000))
        assert {row['seed'] for _, _, rows in arms['top'] for row in rows} == set(range(5010))
        assert len(closures) == 7
        summary = read_json(OUT / 'samples_summary.json')
        plain = samples['crossings']['counts']
        connected = samples['crossings kept connected']['counts']
        top = samples['top']
        require_fields(summary['least crossing-binding stages (sample2)'],
                       {'samples': plain['checked'], **{key: plain[key] for key in ('strict', 'connected', 'faithful')}},
                       'plain sample summary')
        require_fields(summary['least crossing-binding stages kept connected (sample2 connected)'],
                       {'samples': connected['checked'], 'strict': connected['strict'],
                        'faithful': connected['faithful'], 'most needed at the top among faithful':
                            samples['crossings kept connected']['needed and total laws among faithful stages'][-1][:2]},
                       'connected sample summary')
        require_fields(summary['least top-binding stages (sample3)'],
                       {'samples': top['counts']['checked'], 'strict': top['counts']['strict'], 'crossings bound':
                           {str(k): v for k, v in top['distribution of number of crossings bound'].items()}},
                       'top sample summary')
    result = {'pilot': args.pilot, 'samples': samples, 'strict sample closures': closures,
              'top words from the seven crossings': top_words, 'join replays': joins,
              'matched deletion control': control, 'explicit deletion order control': control_order,
              'not run': ['unrecorded seeds, orders and starting sub-collections',
                          'enumeration of all least stages and the pair-growth weighting',
                          'regeneration of sample seeds outside the listed replayed seeds']}
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
