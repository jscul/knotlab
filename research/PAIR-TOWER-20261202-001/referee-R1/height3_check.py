"""Recount the 343-law substitution, its projections and its obstruction.

The substitution, majority constraints, full-stage witnesses, implication
tests and order replay below are independent implementations. The historical
registered reader is called separately as a comparator on 21 named prefixes.
"""

import argparse
from collections import Counter, defaultdict, deque
from hashlib import sha256
import importlib.util
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
FOUNDER = ((0, 1, 2), (0, 2, 3), (1, 2, 4), (1, 4, 5), (4, 5, 6),
           (0, 1, 7), (2, 3, 8))
RENAMING = (2, 8, 4, 7, 0, 3, 6, 5, 1)
BASE = sorted(tuple(sorted(RENAMING[v] for v in t)) for t in FOUNDER)
UNEQUAL = {'001', '010', '011', '100', '101', '110'}
ALL_WORDS = sorted(''.join(w) for w in product('01', repeat=3))
RECORDED = ROOT / ('experiments/KNOTS-ALONE-20261111-001A/'
                   'KNOTS-ALONE-20261111-001A-E001_knots_alone_census/knots_alone.py')
RECORDED_HASH = 'aee9a2eda0907064b89eae4fe4badddb22b80fecb62bd91d5a5fa448397010de'
REGISTERED_PREFIXES = sorted(set(range(1, 344, 20)) | {45, 46, 343})
PILOT_TARGETS = (0, 9, 63, 135, 171, 186, 279, 342)


def stage(height):
    """Each old distinction gets three children. Put the base in each old law."""
    laws = [(0, 1, 2)]
    for _ in range(height):
        laws = [tuple(3 * parent[g] + member[g] % 3 for g in range(3))
                for parent in laws for member in BASE]
    return laws


def named_truth(state, t):
    return tuple((state >> v) & 1 for v in t)


def holds_all(state, laws):
    return all(len(set(named_truth(state, t))) > 1 for t in laws)


def as_word(values):
    return ''.join(str(int(v)) for v in values)


def constructive_gate(laws, pilot):
    base_states = [state for state in range(512) if holds_all(state, BASE)]
    unlisted_base = [t for t in product(range(3), range(3, 6), range(6, 9))
                     if t not in BASE]
    assert all(len({named_truth(s, t) for s in base_states}) == 8 for t in unlisted_base)
    witnesses = set()
    for place in (1, 3, 9):
        source = [3 * (v // 27) + (v % 27 // place) % 3 for v in range(81)]
        for state in base_states:
            witnesses.add(sum(((state >> u) & 1) << v for v, u in enumerate(source)))
    group = (1 << 27) - 1
    for flexible in range(3):
        for fixed_one in range(3):
            if fixed_one == flexible:
                continue
            for flip in [0] + [1 << v for v in range(27)]:
                for bits in (flip, group ^ flip):
                    witnesses.add((group << (27 * fixed_one)) | (bits << (27 * flexible)))
    columns = [sum(((s >> i) & 1) << j for j, s in enumerate(sorted(witnesses)))
               for i in range(81)]
    all_witnesses = (1 << len(witnesses)) - 1
    for a, b, c in laws:
        assert not columns[a] & columns[b] & columns[c]
        assert columns[a] | columns[b] | columns[c] == all_witnesses
    law_set = set(laws)
    histograms = {}
    for size in (1, 2, 3):
        counts = Counter()
        for i, places in enumerate(combinations(range(81), size)):
            if pilot and i % 41:
                continue
            remaining = [all_witnesses]
            for v in places:
                remaining = [states & pattern for states in remaining
                             for pattern in (columns[v] ^ all_witnesses, columns[v])]
            mask = sum(1 << j for j, states in enumerate(remaining) if states)
            expected = 126 if places in law_set else (1 << (1 << size)) - 1
            assert mask == expected, (places, mask)
            counts[sum(bool(s) for s in remaining)] += 1
        histograms[size] = counts
    return {'distinct_allowed_raw_witnesses': len(witnesses), 'base_allowed_states': len(base_states),
            'unlisted_crossing_base_triples_with_eight_words': len(unlisted_base),
            'by_arity_and_number_of_words': histograms}


def layers(laws, pilot):
    clauses = []
    level_ids = [list(range(1, 82))]
    next_id = 82
    while len(level_ids[-1]) > 3:
        current = level_ids[-1]
        upper = []
        for start in range(0, len(current), 3):
            triple = current[start:start + 3]
            for pattern in product((0, 1), repeat=3):
                clause = [-v if bit else v for v, bit in zip(triple, pattern)]
                clause.append(next_id if sum(pattern) >= 2 else -next_id)
                clauses.append(clause)
            upper.append(next_id)
            next_id += 1
        level_ids.append(upper)
    switches = list(range(next_id, next_id + len(laws)))
    for switch, t in zip(switches, laws):
        clauses += [[-switch, *(v + 1 for v in t)], [-switch, *(-v - 1 for v in t)]]
    with Solver(name='maplechrono', bootstrap_with=clauses) as solver:
        def words(ids):
            return [word for word in ALL_WORDS if solver.solve(assumptions=switches +
                    [v if bit == '1' else -v for v, bit in zip(ids, word)])]

        top = level_ids[-1]
        top_words = words(top)
        assert set(top_words) == UNEQUAL
        projections = []
        for level in (1, 2):
            ids = level_ids[level]
            crossing = stage(3 - level)
            within = [tuple(range(i, i + 3)) for i in range(0, len(ids), 3)]
            counts = {}
            for label, triples, expected in [('crossing', crossing, UNEQUAL),
                                              ('within_block', within, set(ALL_WORDS))]:
                selected = triples[::5] if pilot else triples
                for triple in selected:
                    assert set(words([ids[v] for v in triple])) == expected
                counts[label] = {'checked': len(selected), 'words_each': sorted(expected)}
            projections.append(counts)
        needed = {}
        targets = PILOT_TARGETS if pilot else range(len(laws))
        for i in targets:
            switches[i] *= -1
            outcomes = []
            for direction in (-1, 1):
                allowed = solver.solve(assumptions=switches + [direction * v for v in top])
                outcomes.append(allowed)
                if allowed and direction == -1:
                    model = solver.get_model()
                    raw = [int(model[v] > 0) for v in range(81)]
                    state = sum(b << v for v, b in enumerate(raw))
                    assert holds_all(state, laws[:i] + laws[i + 1:])
                    assert len(set(named_truth(state, laws[i]))) == 1
                    upper = raw.copy()
                    while len(upper) > 3:
                        upper = [int(sum(upper[j:j + 3]) >= 2) for j in range(0, len(upper), 3)]
                    assert upper == [0, 0, 0]
                    needed[i] = as_word(raw)
            assert outcomes[0] == outcomes[1], i
            switches[i] *= -1
    return {'layer_sizes': [len(row) for row in level_ids], 'top_words': top_words,
            'middle_projections': projections, 'raw_deletions_checked': len(targets),
            'top_needed_ids': list(needed), 'raw_witnesses_for_top_000_after_deletion': needed}


def law_implications(laws, targets, premise_ids):
    """Fresh hard formula on each deletion, tested with both equal words."""
    premise_ids = set(premise_ids)
    forced = []
    deletion_witnesses = {}
    for i in targets:
        antecedent = [laws[j] for j in sorted(premise_ids - {i})]
        clauses = []
        for triple in antecedent:
            clauses += [[v + 1 for v in triple], [-v - 1 for v in triple]]
        with Solver(name='maplechrono', bootstrap_with=clauses) as solver:
            equal = [solver.solve(assumptions=[sign * (v + 1) for v in laws[i]])
                     for sign in (-1, 1)]
            assert equal[0] == equal[1]
            if not equal[0]:
                forced.append(i)
            else:
                model = solver.get_model()
                state = sum(1 << v for v in range(81) if v < len(model) and model[v] > 0)
                assert holds_all(state, antecedent)
                assert named_truth(state, laws[i]) == (1, 1, 1)
                deletion_witnesses[i] = as_word((state >> v) & 1 for v in range(81))
    return forced, deletion_witnesses


def pair_neighbours(laws):
    holders = defaultdict(list)
    for i, t in enumerate(laws):
        for pair in combinations(t, 2):
            holders[pair].append(i)
    neighbours = [set() for _ in laws]
    for shared in holders.values():
        for i in shared:
            neighbours[i].update(j for j in shared if i != j)
    return neighbours


def explore(starts, neighbours, allowed):
    reached = set(starts)
    queue = deque(sorted(reached))
    order = list(queue)
    while queue:
        current = queue.popleft()
        for j in sorted((neighbours[current] & allowed) - reached):
            queue.append(j)
            order.append(j)
            reached.add(j)
    return order


def core(laws, neighbours, pilot):
    all_ids = set(range(len(laws)))
    targets = PILOT_TARGETS if pilot else range(len(laws))
    forced, witnesses = law_implications(laws, targets, all_ids)
    recorded = json.loads((STUDY / 'out/h3_closed_set.json').read_text())['implied laws']
    assert [i for i in recorded if i in targets] == forced
    candidate = set(recorded) if pilot else set(forced)
    rechecked, escaped = law_implications(laws, forced, candidate)
    assert forced == rechecked
    assert not escaped
    counts = Counter(v for i in candidate for v in laws[i])
    assert all(counts[v] >= 2 for i in candidate for v in laws[i])
    assert set(explore([min(candidate)], neighbours, candidate)) == candidate
    outward = explore(candidate, neighbours, all_ids)
    peeled = outward[len(candidate):][::-1]
    remaining = all_ids.copy()
    for i in peeled:
        remaining.remove(i)
        assert neighbours[i] & remaining
        assert set(explore([min(remaining)], neighbours, remaining)) == remaining
    assert remaining == candidate
    return {'whole_deletions_checked': len(targets), 'forced_by_whole_minus_self': forced,
            'forced_by_candidate_minus_self_count': len(rechecked),
            'exact_recorded_members_match_within_checked_ids': True,
            'candidate_held_distinctions': len(counts), 'fewest_remaining_holders_after_own_deletion':
            min(counts.values()) - 1, 'independent_legal_backward_removals': peeled,
            'raw_111_witnesses_for_unforced_laws_with_every_other_law_held': witnesses}


def record_prefixes(laws, neighbours):
    order = explore([0], neighbours, set(range(len(laws))))
    assert len(order) == 343
    names = {}
    equiv = []
    held_pairs = set()
    for step, i in enumerate(order):
        triple = laws[i]
        pairs = set(combinations(triple, 2))
        assert not step or pairs & held_pairs
        held_pairs.update(pairs)
        for v in triple:
            names.setdefault(v, len(names))
        equiv.append(sorted(names[v] for v in triple))
    original = json.loads((STUDY / 'out/tower_h3.json').read_text())
    assert equiv == original['birth order (relabelled)']
    return order, equiv, original


def prefix_gates(laws, order, pilot):
    placed = set()
    held = set()
    counts = {}
    first = None
    trials = 0
    with Solver(name='maplechrono') as solver:
        for k, i in enumerate(order, 1):
            placed.add(i)
            t = laws[i]
            held.update(t)
            solver.add_clause([v + 1 for v in t])
            solver.add_clause([-v - 1 for v in t])
            if pilot and k not in {45, 46, 64, 134, 171, 247, 300, 321, 342, 343}:
                continue
            missing = [j for j, target in enumerate(laws) if j not in placed
                       and all(v in held for v in target)]
            trials += len(missing)
            extras = [j for j in missing if not solver.solve(
                assumptions=[-v - 1 for v in laws[j]])]
            counts[k] = len(extras)
            if extras and first is None:
                first = {'prefix': k, 'missing_forced_ids': extras}
    return {'prefixes_checked': len(counts), 'faithful': sum(n == 0 for n in counts.values()),
            'first_checked_bad': first, 'implication_queries': trials,
            'extra_triples_per_prefix': counts}


def registered(equiv, fast_counts, pilot):
    assert sha256(RECORDED.read_bytes()).hexdigest() == RECORDED_HASH
    spec = importlib.util.spec_from_file_location('historical_registered_reader', RECORDED)
    source = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(source)
    selected = [321] if pilot else REGISTERED_PREFIXES
    result = {}
    for k in selected:
        prefix = sorted(tuple(t) for t in equiv[:k])
        full_gate = source.read_law_sat(max(max(t) for t in prefix) + 1, prefix, source.LAWS['NAE'])
        fast_expected = fast_counts.get(k)
        if fast_expected is not None:
            assert full_gate['extra_bonds3'] == fast_expected and full_gate['faithful'] == (fast_expected == 0)
        result[k] = full_gate
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    pilot = args.pilot
    laws = stage(3)
    neighbours = pair_neighbours(laws)
    order, equiv, original = record_prefixes(laws, neighbours)
    report = {'pilot': pilot, 'laws': len(laws), 'distinctions': len(set().union(*map(set, laws))),
              'raw_order_matches': True, 'registered_comparator_sha256': RECORDED_HASH}
    if not pilot:
        measured = json.loads((HERE / 'height3_pilot.json').read_text())['seconds_by_check']
        scale = {'constructive_raw_projections': 41, 'majority': len(laws) / len(PILOT_TARGETS),
                 'obstruction': len(laws) / len(PILOT_TARGETS), 'prefixes': len(laws) / 10,
                 'registered_direct': len(REGISTERED_PREFIXES)}
        report['pilot_estimate_seconds_by_check'] = {part: round(seconds * scale[part], 3)
                                                    for part, seconds in measured.items()}
    timings = {}

    def run(part, check):
        started = perf_counter()
        report[part] = check()
        timings[part] = round(perf_counter() - started, 6)
        print(part, timings[part], flush=True)

    run('constructive_raw_projections', lambda: constructive_gate(laws, pilot))
    run('majority', lambda: layers(laws, pilot))
    run('obstruction', lambda: core(laws, neighbours, pilot))
    run('prefixes', lambda: prefix_gates(laws, order, pilot))
    run('registered_direct', lambda: registered(equiv, report['prefixes']['extra_triples_per_prefix'], pilot))
    report['independent_registered_comparison_prefixes'] = list(report['registered_direct'])
    if not pilot:
        assert report['prefixes']['faithful'] == original['prefixes faithful (registered gate)']
        first = original['first unfaithful prefix']
        assert report['prefixes']['first_checked_bad']['prefix'] == first['knots']
        assert len(report['prefixes']['first_checked_bad']['missing_forced_ids']) == first['extra_bonds3']
        assert report['majority']['top_needed_ids'] == original['readings']['needed at the top']
        assert report['majority']['layer_sizes'] == original['readings']['layers']
        assert report['majority']['top_words'] == [as_word(w) for w in original['readings']['top words']]
        peel_result = json.loads((STUDY / 'out/peelorder_h3_0.json').read_text())
        assert len(report['obstruction']['independent_legal_backward_removals']) == peel_result['removed']
        assert report['obstruction']['forced_by_candidate_minus_self_count'] == peel_result['left']
    report['seconds_by_check'] = timings
    path = HERE / ('height3_pilot.json' if pilot else 'height3.json')
    path.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
