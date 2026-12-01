"""Independent counts over the completed six-round reading and its raw stages."""

import argparse
from collections import Counter, defaultdict
import gzip
from itertools import combinations, islice, permutations, product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / 'OUTSIDE-TAKE-20261201-001' / 'referee-R1'


def records(filename):
    with gzip.open(SOURCE / filename, 'rt') as stream:
        for line in stream:
            row = json.loads(line)
            yield (row['form'], row['start'], row['round']), row


def mask(distinctions):
    return sum(1 << x for x in distinctions)


def values(state, blocks):
    return tuple(int((state & block).bit_count() >= 2) for block in blocks)


def names(mask_value):
    return [x for x in range(mask_value.bit_length()) if (mask_value >> x) & 1]


def count_stage_renamings(raw_laws, left, right, holder):
    dist_set = set(holder)
    law_set = set(map(frozenset, raw_laws))
    left_parts = list(map(names, left))
    left_parts.append(sorted(dist_set - set().union(*map(set, left_parts))))
    right_parts = list(map(names, right))
    right_parts.append(sorted(dist_set - set().union(*map(set, right_parts))))
    counts = 0
    for alignment in permutations(range(3)):
        targets = [right_parts[i] for i in (*alignment, 3)]
        if any(sorted(holder[x] for x in a) != sorted(holder[x] for x in b)
               for a, b in zip(left_parts, targets)):
            continue
        within_part = [[tuple(zip(a, p)) for p in permutations(b) if all(holder[x] == holder[y] for x, y in zip(a, p))]
                       for a, b in zip(left_parts, targets)]
        for maps in product(*within_part):
            renaming = dict(item for mapping in maps for item in mapping)
            counts += {frozenset(renaming[x] for x in law) for law in raw_laws} == law_set
    return counts


def count_state_renamings(full, left, right, names_in_stage):
    """Allow a renaming to rearrange the laws, or even present the relation differently."""
    left_parts = list(map(names, left))
    right_parts = list(map(names, right))
    left_parts.append(sorted(names_in_stage - set().union(*map(set, left_parts))))
    right_parts.append(sorted(names_in_stage - set().union(*map(set, right_parts))))
    full_set = set(full)
    active_names = [names(row) for row in full]
    count = 0
    for alignment in permutations(range(3)):
        targets = [right_parts[i] for i in (*alignment, 3)]
        for maps in product(*(list(permutations(target)) for target in targets)):
            renaming = {x: 1 << y for part, target in zip(left_parts, maps) for x, y in zip(part, target)}
            count += all(sum(renaming[x] for x in row) in full_set for row in active_names)
    return count


def substitution_counterexample(raw_laws, left, right, needed, common):
    """Test law-preserving renamings and readership on the original states."""
    laws = list(map(mask, raw_laws))
    size = max(laws).bit_length()
    if size > 16:
        return None
    holder = Counter(x for law in raw_laws for x in set(law))
    renamings = count_stage_renamings(raw_laws, left, right, holder)
    if renamings:
        return None
    full = []
    words = [set(), set()]
    unequal_state = None
    for state in range(1 << size):
        failed = frozenset(i for i, law in enumerate(laws) if state & law in (0, law))
        readings = [values(state, roster) for roster in (left, right)]
        if not failed:
            full.append(state)
            for out, word in zip(words, readings):
                out.add(word)
            if sum(readings[0]) != sum(readings[1]) and unequal_state is None:
                unequal_state = state, readings
    if unequal_state is None:
        return None
    assert words == [{(0, 0, 1), (0, 1, 0), (0, 1, 1), (1, 0, 0), (1, 0, 1), (1, 1, 0)}] * 2
    new_needed = []
    nonlocal_comparisons = 0
    for roster in (left, right):
        for block in roster:
            for law in laws:
                assert (law & block).bit_count() <= 1
                observations = defaultdict(set)
                for state in full:
                    observations[state & law].add((state & block).bit_count() >= 2)
                assert any(len(majorities) == 2 for majorities in observations.values())
                nonlocal_comparisons += 1
        deletions = set()
        for state in range(1 << size):
            if any(values(state, roster)):
                continue
            failed = [index for index, law in enumerate(laws) if state & law in (0, law)]
            assert failed
            if len(failed) == 1:
                deletions.add(failed[0])
        new_needed.append(deletions)
    assert new_needed == [needed, needed]
    state, readings = unequal_state
    return {
        'laws': raw_laws, 'allowed_states': len(full), 'individually_needed_laws': sorted(needed),
        'law_preserving_renamings_mapping_the_rosters': renamings,
        'state_relation_preserving_renamings_mapping_the_rosters': count_state_renamings(full, left, right, set(holder)),
        'single_law_comparisons_with_both_majorities': nonlocal_comparisons,
        'matched_shared_block': names(common), 'left_blocks': list(map(names, left)),
        'right_blocks': list(map(names, right)), 'witness_distinctions_set_to_one': names(state),
        'left_word': readings[0], 'right_word': readings[1],
    }


def recount(limit):
    laws_by_stage = dict(records('stages.jsonl.gz'))
    stage_roles, stage_origins, by_form = Counter(), Counter(), defaultdict(Counter)
    common_overlap_sizes = Counter()
    pairs_where_an_overlap_holds_every_pair_in_stage = 0
    start_forms, overlap, by_meetings, by_holder, by_origin, by_relation = (
        set(), Counter(), Counter(), Counter(), Counter(), Counter()
    )
    counts = Counter()
    near_miss = replacement = same_needed_insufficiency = None
    seen_stages = set()
    for code, row in islice(records('first_layer_stages.jsonl.gz'), limit):
        raw = laws_by_stage[code]
        assert code not in seen_stages
        seen_stages.add(code)
        assert (row['n_start'], row['origin']) == (raw['n_start'], raw['origin'])
        form, start, _ = code
        stats = by_form[form]
        raw_laws = raw['stage']
        starts = {x for law in raw_laws[:raw['n_start']] for x in law}
        holder = Counter(x for law in raw_laws for x in set(law))
        occurrences = defaultdict(list)
        for index, law in enumerate(raw_laws):
            for x in law:
                occurrences[x].append(index)
        rosters = {}
        holder_patterns, incidence_patterns = {}, {}
        through = defaultdict(list)
        for item in row['hits']:
            roster = tuple(sorted(map(mask, item['blocks'])))
            assert len(roster) == 3 and roster not in rosters
            assert all(not a & b for a, b in combinations(roster, 2))
            needed = frozenset(item['needed'])
            rosters[roster] = needed, item['alone']
            holder_patterns[roster] = tuple(sorted(tuple(sorted(holder[x] for x in names(block))) for block in roster))
            incidence_patterns[roster] = tuple(sorted(tuple(sorted(tuple(occurrences[x]) for x in names(block)))
                                                     for block in roster))
            for common in roster:
                other = tuple(b for b in roster if b != common)
                through[common].append((roster, other, other[0] | other[1]))
        n = len(rosters)
        stats.update(stages=1, strict_triples=n, triple_pairs=n * (n - 1) // 2)
        stats['stages_with_pairs'] += n >= 2
        counts['stages'] += 1
        counts['stages_with_any_strict_triple'] += n > 0
        counts['stages_with_any_triple_pair'] += n > 1
        stage_origins[row['origin']] += 1
        this_stage = Counter()
        outside_every_pair = None
        for common, entries in through.items():
            for (roster_a, a, union_a), (roster_b, b, union_b) in combinations(entries, 2):
                if a[0] in b or a[1] in b:
                    continue
                needed_a, alone_a = rosters[roster_a]
                needed_b, alone_b = rosters[roster_b]
                shared = union_a & union_b
                outside_every_pair = shared if outside_every_pair is None else outside_every_pair & shared
                shared_count = shared.bit_count()
                relation = ('same' if needed_a == needed_b else
                            'properly nested' if needed_a < needed_b or needed_b < needed_a else 'incomparable')
                this_stage[relation] += 1
                this_stage['sign'] += not shared
                overlap[shared_count] += 1
                by_relation[relation] += 1
                by_meetings[(relation, shared_count, tuple(sorted((x & y).bit_count() for x in a for y in b)))] += 1
                if relation == 'same':
                    counts['same_needed_preserve_all_law_identities_under_renaming'] += (
                        incidence_patterns[roster_a] == incidence_patterns[roster_b])
                    counts['same_needed_have_different_holder_patterns'] += holder_patterns[roster_a] != holder_patterns[roster_b]
                    counts['same_needed_both_sufficient'] += alone_a and alone_b
                    counts['same_needed_one_sufficient'] += alone_a != alone_b
                    counts['same_needed_neither_sufficient'] += not (alone_a or alone_b)
                    if not (alone_a or alone_b) and same_needed_insufficiency is None:
                        same_needed_insufficiency = {'form_start_round': code, 'same_needed_laws': sorted(needed_a),
                                                     'rosters': [list(map(names, r)) for r in (roster_a, roster_b)]}
                    if replacement is None:
                        replacement = substitution_counterexample(raw_laws, roster_a, roster_b, needed_a, common)
                        if replacement:
                            replacement['form_start_round'] = code
                if shared:
                    holders = {x: holder[x] for x in names(shared)}
                    most = max(holders.values())
                    from_start = {x in starts for x, count in holders.items() if count == most}
                    by_holder[most] += 1
                    provenance = 'all start' if from_start == {True} else 'all born' if from_start == {False} else 'mixed'
                    by_origin[(shared_count, most, provenance)] += 1
                    if shared_count == 1 and near_miss is None:
                        near_miss = {'form_start_round': code, 'shared_block': names(common),
                                     'other_blocks': [list(map(names, pair)) for pair in (a, b)],
                                     'overlap_holders': holders}
        this_total = sum(this_stage[name] for name in ('same', 'properly nested', 'incomparable'))
        if this_total:
            common_overlap_sizes[outside_every_pair.bit_count()] += 1
            if outside_every_pair:
                pairs_where_an_overlap_holds_every_pair_in_stage += this_total
            stage_roles['one_shared_block'] += 1
            stage_roles['same_needed'] += this_stage['same'] > 0
            stage_roles['sign'] += this_stage['sign'] > 0
            start_forms.add((start, form))
        stats.update(one_shared_block_pairs=this_total, same_needed_pairs=this_stage['same'],
                     sign_pairs=this_stage['sign'], stages_with_one_shared_block=this_total > 0)
    if limit is None:
        assert seen_stages == set(laws_by_stage)
    archive = HERE.parent / 'out'
    original_pairs = json.loads((archive / 'pairs_anatomy.json').read_text())
    original_holders = json.loads((archive / 'shared_holders.json').read_text())
    if limit is None:
        assert sum(overlap.values()) == original_pairs['pairs sharing exactly one whole block']
        assert dict(Counter({str(k): v for k, v in overlap.items()})) == original_pairs['by distinctions shared by the other blocks']
        assert {str(k): v for k, v in by_holder.items()} == original_holders['pairs by the most holders among the shared distinctions']
        assert dict(zip(('same N', 'nested N', 'different N'),
                        (by_relation[k] for k in ('same', 'properly nested', 'incomparable')))) == original_pairs['by relation of needed laws']
    return {
        'population': 'All stages in the completed six-round outside-taking sample, pooled over stage and form',
        'weighting': 'Every unordered pair of distinct strict rosters within one stage/form/start has weight one',
        'by_form': by_form, 'stage_and_roster_summary': counts, 'stage_origins': stage_origins,
        'stages_with_pair_kind': stage_roles, 'distinct_form_start_pairs_with_one_shared_block': len(start_forms),
        'distinct_census_starts_with_one_shared_block': len({start for start, _ in start_forms}),
        'stages_by_count_of_distinctions_in_every_remainder_overlap': common_overlap_sizes,
        'pairs_in_stages_with_a_distinction_in_every_remainder_overlap': pairs_where_an_overlap_holds_every_pair_in_stage,
        'all_roster_pairs': sum(stats['triple_pairs'] for stats in by_form.values()),
        'pairs_sharing_one_whole_block': sum(overlap.values()), 'by_overlap_outside_shared_block': overlap,
        'by_needed_law_relation': by_relation, 'by_most_holders_of_an_overlapping_distinction': by_holder,
        'same_needed_pct': 100 * by_relation['same'] / sum(overlap.values()) if overlap else None,
        'by_overlap_holders_and_origin': [[*key, value] for key, value in sorted(by_origin.items())],
        'by_needed_laws_and_other_block_meetings': [[*key, value] for key, value in sorted(by_meetings.items())],
        'one_distinction_near_miss': near_miss, 'same_needed_but_readings_differ': replacement,
        'same_needed_but_insufficient_on_both_rosters': same_needed_insufficiency,
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit', type=int)
    args = parser.parse_args()
    print(json.dumps(recount(args.limit), indent=2, sort_keys=True))
