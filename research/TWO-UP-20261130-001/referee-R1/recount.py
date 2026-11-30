"""Independent agreement-bond and alternating-pattern census on bare chains.

Compile recount.cpp and pass the executable with --engine. The raw bond format
is three decimal carrier masks and a missing-word mask. Its bit 4*a+2*b+c
refers to the three agreement values in the carrier order on that line.
"""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
import resource
import subprocess
import time


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent


@dataclass
class Census:
    carrier_masks: list[int]
    bonds: list[tuple[int, int, int, int]]
    counts: dict[str, int]
    seconds: float


def run_engine(engine, length, anchors):
    started = time.perf_counter()
    result = subprocess.run(
        [engine, str(length), str(anchors)], text=True, capture_output=True, check=True
    )
    elapsed = time.perf_counter() - started
    carrier_masks = []
    bonds = []
    counts = {}
    for line in result.stdout.splitlines():
        row, *fields = line.split()
        if row == 'C':
            carrier_masks.append(int(fields[0]))
        elif row == 'B':
            bonds.append(tuple(map(int, fields)))
        elif row == 'N':
            key, value = fields
            counts[key] = int(value)
        else:
            raise ValueError(f'Unrecognized census row {line!r}')
    if len(carrier_masks) != counts['eligible_readings'] or len(bonds) != counts['bonds']:
        raise ValueError('The census totals disagree with its records')
    return Census(carrier_masks, bonds, counts, round(elapsed, 3))


def archive_bonds(length, census, directory):
    names = census.carrier_masks
    payload = ''.join(
        f'{names[a]} {names[b]} {names[c]} {missing}\n' for a, b, c, missing in census.bonds
    ).encode('ascii')
    path = directory / f'recount_bonds_{length}.txt.gz'
    path.write_bytes(gzip.compress(payload, mtime=0))
    return {'file': path.name, 'sha256_uncompressed': sha256(payload).hexdigest()}


def agreement(state, carrier):
    return (state & carrier) in (0, carrier)


def masks_of_knots(length):
    return [7 << (2 * k) for k in range(length)]


def states_and_single_deletions(length):
    knots = masks_of_knots(length)
    lawful, broken = [], [[] for _ in knots]
    for state in range(1 << (2 * length + 1)):
        violated = [k for k, knot in enumerate(knots) if state & knot in (0, knot)]
        if not violated:
            lawful.append(state)
        elif len(violated) == 1:
            broken[violated[0]].append(state)
    return lawful, broken


def determining_knots(length, states, carrier):
    result = []
    for k, knot in enumerate(masks_of_knots(length)):
        values = {state & knot for state in states}
        with_reading = {(state & knot, agreement(state, carrier)) for state in states}
        if len(values) == len(with_reading):
            result.append(k)
    return result


def brute_force_bond_control(engine):
    length = 4
    distinctions = 2 * length + 1
    states, _ = states_and_single_deletions(length)
    carrier_masks = []
    truth = []
    nonconstant = 0
    all_states = (1 << len(states)) - 1
    for size in (2, 3):
        for carrier in combinations(range(distinctions), size):
            mask = sum(1 << d for d in carrier)
            agrees = sum(1 << i for i, state in enumerate(states) if agreement(state, mask))
            if agrees in (0, all_states):
                continue
            nonconstant += 1
            if not determining_knots(length, states, mask):
                carrier_masks.append(mask)
                truth.append((all_states ^ agrees, agrees))

    disjoint_pairs, free_pairs = set(), set()
    for a, b in combinations(range(len(carrier_masks)), 2):
        if carrier_masks[a] & carrier_masks[b]:
            continue
        disjoint_pairs.add((a, b))
        if all(x & y for x, y in product(truth[a], truth[b])):
            free_pairs.add((a, b))

    disjoint_triples, free_triples = 0, 0
    bonds = []
    for a, b, c in combinations(range(len(carrier_masks)), 3):
        pairs = ((a, b), (a, c), (b, c))
        if any(pair not in disjoint_pairs for pair in pairs):
            continue
        disjoint_triples += 1
        if any(pair not in free_pairs for pair in pairs):
            continue
        free_triples += 1
        missing = sum(
            1 << word for word, (x, y, z) in enumerate(product(truth[a], truth[b], truth[c]))
            if not x & y & z
        )
        if missing:
            bonds.append((a, b, c, missing))

    transfer = run_engine(engine, length, 0)
    direct_counts = {
        'allowed_states': len(states),
        'all_carriers': comb(distinctions, 2) + comb(distinctions, 3),
        'nonconstant_readings': nonconstant,
        'eligible_readings': len(carrier_masks),
        'disjoint_eligible_pairs': len(disjoint_pairs),
        'free_disjoint_eligible_pairs': len(free_pairs),
        'disjoint_eligible_triples': disjoint_triples,
        'pair_free_disjoint_eligible_triples': free_triples,
        'bonds': len(bonds),
    }
    assert all(transfer.counts[key] == value for key, value in direct_counts.items())
    assert (transfer.carrier_masks, transfer.bonds) == (carrier_masks, bonds)
    return {
        'length': length,
        'direct_assignments': 1 << distinctions,
        'counts': direct_counts,
        'eligible_carriers_and_every_bond_agree': True,
        'engine_seconds': transfer.seconds,
    }


def hand_claim_controls():
    copies = {
        'T3 closing through a knot': (6, ((4, 5, 10), (7, 11, 12), (2, 3, 8))),
        'T4 one copy of the counterfeit': (4, ((1, 2, 3), (0, 6), (4, 7, 8))),
    }
    original = json.loads((STUDY / 'out/checks.json').read_text())
    result = {}
    for name, (length, carriers) in copies.items():
        masks = [sum(1 << d for d in carrier) for carrier in carriers]
        states, broken = states_and_single_deletions(length)

        def word(state):
            return ''.join(str(int(agreement(state, mask))) for mask in masks)

        counts = Counter(map(word, states))
        missing = sorted(f'{i:03b}' for i in range(8) if f'{i:03b}' not in counts)
        determining = [determining_knots(length, states, mask) for mask in masks]
        restored = [sum(word(state) in missing for state in group) for group in broken]
        compared = {
            'knots': length,
            'carriers': [list(c) for c in carriers],
            'missing': missing,
            'pairs free': all(len({key[a] + key[b] for key in counts}) == 4
                              for a, b in combinations(range(3), 2)),
            'read at a knot': list(map(bool, determining)),
            'laws needed': [k for k, count in enumerate(restored) if count],
        }
        result[name] = compared | {
            'allowed_states': len(states),
            'word_counts': dict(sorted(counts.items())),
            'determining_knots': determining,
            'new_missing_word_states_in_law_order': restored,
            'matches_frozen_output': compared == original[name],
        }
    return result


def paired(x, y):
    return (x, y) if x < y else (y, x)


def alternating_patterns(census):
    """Anchor the unique least signed reading among the six disjoint carriers.

    Two defining bonds contain that reading. For the other four readings in
    these bonds there are two possible pairings. A common completion of the
    crossed clauses gives the sixth reading. Keep the defining clause set as
    well as the pairing, so two parity classes would be counted separately.
    """
    completions = defaultdict(set)
    anchor_tails = defaultdict(list)
    single_missing = 0
    for a, b, c, missing in census.bonds:
        if missing.bit_count() != 1:
            continue
        single_missing += 1
        word = missing.bit_length() - 1
        a, b, c = (2 * a + (word >> 2), 2 * b + ((word >> 1) & 1), 2 * c + (word & 1))
        anchor_tails[a].append((b, c))
        completions[a, b].add(c)
        completions[a, c].add(b)
        completions[b, c].add(a)

    masks = [mask for mask in census.carrier_masks for _ in range(2)]
    patterns = defaultdict(set)
    raw_tail_pairs = 0
    disjoint_tail_pairs = 0
    for a0, tails in anchor_tails.items():
        raw_tail_pairs += comb(len(tails), 2)
        tails = [(b, c, masks[b] | masks[c]) for b, c in tails]
        for (b0, c0, used_first), (d, e, used_second) in combinations(tails, 2):
            if used_first & used_second:
                continue
            disjoint_tail_pairs += 1
            used = used_first | used_second | masks[a0]
            for b1, c1 in ((d, e), (e, d)):
                left = completions.get(paired(b0, c1))
                right = completions.get(paired(b1, c0))
                if left is None or right is None:
                    continue
                for a1 in left & right:
                    if a1 <= a0 or masks[a1] & used:
                        continue
                    pairs = tuple(sorted((paired(a0, a1), paired(b0, b1), paired(c0, c1))))
                    clauses = ((a0, b0, c0), (a0, b1, c1), (a1, b0, c1), (a1, b1, c0))
                    patterns[pairs].add(tuple(sorted(tuple(sorted(c)) for c in clauses)))

    counts = {
        'single_missing_word_bonds': single_missing,
        'least_reading_anchored_bond_pairs': raw_tail_pairs,
        'least_reading_anchored_bond_pairs_with_disjoint_other_carriers': disjoint_tail_pairs,
        'crossed_pairing_trials': 2 * disjoint_tail_pairs,
        'alternating_clause_sets': sum(map(len, patterns.values())),
    }
    return patterns, counts


def carrier_names(mask):
    return tuple(i for i in range(mask.bit_length()) if mask >> i & 1)


def pattern_key(pairs):
    return tuple(sorted(tuple(sorted((tuple(carrier), sign) for carrier, sign in pair))
                        for pair in pairs))


def expected_core_copies(length):
    # The eight-knot witness in why_eight.md. This template is used only after
    # the search to classify patterns, never to choose or omit search inputs.
    core = (((3, 4, 5), (11, 12, 13)), ((0, 1, 10), (6, 15, 16)),
            ((7, 8, 9), (2, 14)))
    n = 2 * length + 1
    expected = {}
    for start in range(length - 7):
        offset = 2 * start
        outside = [d for d in range(n) if not offset <= d <= offset + 16]
        for extra in [None, *outside]:
            pairs = []
            for pair in core:
                mapped = []
                for carrier in pair:
                    distinctions = [d + offset for d in carrier]
                    if len(carrier) == 2 and extra is not None:
                        distinctions.append(extra)
                    mapped.append((tuple(sorted(distinctions)), 1))
                pairs.append(mapped)
            key = pattern_key(pairs)
            if key in expected:
                raise ValueError('The proposed eight-knot copies are not distinct')
            expected[key] = {'first_knot': start, 'external_distinction_added': extra}
    return expected


def support_histogram(support):
    return dict(sorted(Counter(map(len, support.values())).items()))


def compare_record(length, summaries, names):
    original = json.loads((STUDY / 'out/twoup.json').read_text()).get(str(length))
    exploration = json.loads((STUDY / 'explore/patterns.json').read_text()).get(str(length))
    result = {}
    if original is not None:
        original_keys = Counter(pattern_key(row) for row in original['patterns listed'])
        result['out/twoup.json'] = {
            'same_unordered_catalogue': names == original_keys,
            'only_in_recount': sorted((names - original_keys).elements()),
            'only_in_record': sorted((original_keys - names).elements()),
            'same_counts': {key: summaries[key] == original[key] for key in (
                'knots', 'distinctions', 'bonds', 'patterns', 'spans', 'forbidden values',
                'pairs in two or more patterns', 'joinable pattern pairs',
            )},
        }
    if exploration is not None:
        exploration_keys = Counter(pattern_key([row[0:2], row[2:4], row[4:6]])
                                   for row in exploration['patterns'])
        result['explore/patterns.json'] = {
            'same_unordered_catalogue': names == exploration_keys,
            'only_in_recount': sorted((names - exploration_keys).elements()),
            'only_in_record': sorted((exploration_keys - names).elements()),
            'same_bond_count': exploration['bonds'] == summaries['bonds'],
        }
    return result


def pattern_summary(length, census, patterns, compare_to_archive):
    carriers = [carrier_names(mask) for mask in census.carrier_masks]

    def name(reading):
        return carriers[reading // 2], reading % 2

    def name_pair(pair):
        return tuple(sorted(map(name, pair)))

    knot_masks = masks_of_knots(length)
    expected = expected_core_copies(length)
    patterns_in_name_order = sorted((pattern_key(map(name_pair, pairs)), pairs) for pairs in patterns)
    rows = []
    span_hist, signs, size_hist = Counter(), Counter(), Counter()
    pair_support, reading_support = defaultdict(list), defaultdict(list)
    for index, (key, pairs) in enumerate(patterns_in_name_order):
        union = 0
        for pair in pairs:
            pair_support[pair].append(index)
            for reading in pair:
                reading_support[reading].append(index)
                union |= census.carrier_masks[reading // 2]
                signs[str(reading % 2)] += 1
        knots_touched = [knot for knot, mask in enumerate(knot_masks) if union & mask]
        span = knots_touched[-1] - knots_touched[0] + 1
        span_hist[str(span)] += 1
        size_hist[union.bit_count()] += 1
        rows.append({
            'pattern': index,
            'pairs': key,
            'distinctions_used': union.bit_count(),
            'span': span,
            'knots_touched': knots_touched,
            'eight_knot_copy': expected.get(key),
            'alternating_clause_sets': sorted(
                tuple(sorted(tuple(sorted(map(name, clause))) for clause in clauses))
                for clauses in patterns[pairs]
            ),
        })

    shared_pair_tests = []
    pattern_pair_support = Counter()
    repeated_pairs = []
    for pair, support in sorted(pair_support.items(), key=lambda item: name_pair(item[0])):
        if len(support) < 2:
            continue
        repeated_pairs.append({'pair': name_pair(pair), 'patterns': support})
        for first, second in combinations(support, 2):
            pattern_pair_support[first, second] += 1
            slots = list(pair)
            for which in (first, second):
                slots.extend(r for p in patterns_in_name_order[which][1] if p != pair for r in p)
            if len(slots) != 10:
                raise ValueError('A shared pair must leave ten carrier slots in the overlap test')
            masks = [census.carrier_masks[r // 2] for r in slots]
            carrier_compares = sum(bool(a & b) for a, b in combinations(masks, 2))
            shared_pair_tests.append({
                'shared_pair': name_pair(pair),
                'patterns': [first, second],
                'distinct_carriers_in_ten_slots': len(set(masks)),
                'distinctions_required_if_disjoint': sum(mask.bit_count() for mask in masks),
                'overlapping_carrier_pairs': carrier_compares,
                'joinable': carrier_compares == 0,
            })

    names = Counter(key for key, _ in patterns_in_name_order)
    summaries = {
        'knots': length,
        'distinctions': 2 * length + 1,
        'bonds': len(census.bonds),
        'patterns': len(patterns),
        'spans': dict(sorted(span_hist.items(), key=lambda item: int(item[0]))),
        'forbidden values': dict(sorted(signs.items())),
        'pairs in two or more patterns': len(repeated_pairs),
        'joinable pattern pairs': sum(row['joinable'] for row in shared_pair_tests),
    }
    result = summaries | {
        'pattern_catalogue': rows,
        'distinct_signed_readings': len(reading_support),
        'single_reading_support_histogram': support_histogram(reading_support),
        'repeated_single_readings': [{'reading': name(reading), 'patterns': support}
                                     for reading, support in sorted(reading_support.items())
                                     if len(support) >= 2],
        'distinct_signed_pairs': len(pair_support),
        'pair_support_histogram': support_histogram(pair_support),
        'repeated_pairs': repeated_pairs,
        'all_unordered_pattern_pairs': comb(len(patterns), 2),
        'unique_pattern_pairs_sharing_at_least_one_pair': len(pattern_pair_support),
        'shared_pair_counts_per_qualifying_pattern_pair': dict(sorted(
            Counter(pattern_pair_support.values()).items())),
        'ten_carrier_tests': shared_pair_tests,
        'ten_carrier_test_count': len(shared_pair_tests),
        'ten_carrier_required_distinction_histogram': dict(sorted(Counter(
            row['distinctions_required_if_disjoint'] for row in shared_pair_tests).items())),
        'ten_carrier_overlap_pair_histogram': dict(sorted(Counter(
            row['overlapping_carrier_pairs'] for row in shared_pair_tests).items())),
        'pattern_distinction_count_histogram': dict(sorted(size_hist.items())),
        'matches_all_proposed_eight_knot_copies': set(names) == set(expected),
        'unexplained_patterns': sorted(set(names) - set(expected)),
        'unobserved_eight_knot_copies': sorted(set(expected) - set(names)),
    }
    if compare_to_archive:
        result['raw_record_comparison'] = compare_record(length, summaries, names)
    return result


def total_disjoint_triples(n):
    return sum(comb(n, a) * comb(n - a, b) * comb(n - a - b, c)
               for a, b, c in product((2, 3), repeat=3) if a + b + c <= n) // 6


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lengths', type=int, nargs='+')
    parser.add_argument('--engine', type=Path, default=HERE / 'recount_engine')
    parser.add_argument('--anchors', type=int, default=0,
                        help='Limit the outer carrier index for a timing pilot')
    parser.add_argument('--stress12', action='store_true',
                        help='Run only the separate twelve-knot stress check without archive comparisons')
    parser.add_argument('--emit-bonds', type=Path,
                        help='Write compressed exact bond catalogues to this directory')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.anchors and args.emit_bonds:
        parser.error('A partial timing pilot cannot be archived as a complete bond catalogue')
    if args.stress12:
        if args.lengths != [12] or args.emit_bonds:
            parser.error('The separate stress check takes length 12 only and requires no bond dump')
    elif any(length > 11 for length in args.lengths):
        parser.error('Length 12 requires the separate --stress12 run')
    engine = args.engine.resolve()

    started = time.perf_counter()
    result = {'pilot_anchor_limit': args.anchors, 'chains': {}}
    if args.stress12:
        result['scope'] = 'Separate twelve-knot bare-chain stress check'
        result['raw_distinction_capacity'] = {
            'distinctions': 25,
            'carrier_slots': 12,
            'min_distinctions_for_disjoint_slots': 24,
            'max_three_place_carriers_if_slots_are_disjoint': 1,
        }
    elif not args.anchors:
        result['independent_direct_bond_control'] = brute_force_bond_control(engine)
        result['T3_T4_direct_controls'] = hand_claim_controls()
    censuses = {}
    for length in args.lengths:
        census = run_engine(engine, length, args.anchors)
        censuses[length] = census
        row = census.counts | {'engine_seconds': census.seconds}
        if not args.anchors:
            if args.emit_bonds:
                row['bond_catalogue'] = archive_bonds(length, census, args.emit_bonds)
            row['disjoint_carrier_triples_before_reading_gates'] = total_disjoint_triples(
                2 * length + 1
            )
        result['chains'][length] = row
        print(f'{length} knots: {len(census.bonds):,} bonds, {census.seconds:.3f}s', flush=True)

    for length, census in censuses.items():
        if not args.anchors:
            start_patterns = time.perf_counter()
            patterns, counts = alternating_patterns(census)
            row = result['chains'][length]
            row.update(counts)
            row.update(pattern_summary(length, census, patterns, not args.stress12))
            row['pattern_seconds'] = round(time.perf_counter() - start_patterns, 3)
            row['lower_bond_missing_word_mask_histogram'] = dict(sorted(Counter(
                missing for _, _, _, missing in census.bonds).items()))
            print(f'{length} knots: {len(patterns):,} patterns, {row["pattern_seconds"]:.3f}s',
                  flush=True)
    result['seconds'] = round(time.perf_counter() - started, 3)
    if args.stress12:
        result['peak_rss_kib'] = {
            'python': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            'engine': resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
        }
    args.out.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
