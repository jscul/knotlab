"""Reconstruct the carrier readings by finite state evaluation."""

import argparse
import ast
from collections import Counter, defaultdict
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter


STUDY = Path(__file__).resolve().parent.parent
OUT = STUDY / 'out'
BINARY_WORDS = tuple(product((0, 1), repeat=3))
UNEQUAL = tuple(word for word in BINARY_WORDS if 0 < sum(word) < 3)
GROUP_STATES = range(1 << 9)
GROUP_STATE_SET = (1 << len(GROUP_STATES)) - 1
MEMBER_PAIRS = tuple(combinations(range(3), 2))


def bit(state, distinction):
    return (state >> distinction) & 1


def majority_bits(first, second, third):
    return (first & second) | (first & third) | (second & third)


def read_three(state, start):
    return int(sum(bit(state, start + member) for member in range(3)) >= 2)


def read_group(state):
    return int(sum(read_three(state, block * 3) for block in range(3)) >= 2)


def read_top(state):
    return tuple(read_group(state >> (9 * group)) for group in range(3))


def word_text(word):
    return ''.join(map(str, word))


def allowed_state(state, laws):
    return all(0 < sum(bit(state, distinction) for distinction in law) < 3 for law in laws)


ZERO_GROUP_STATES = tuple(state for state in GROUP_STATES if read_group(state) == 0)
GROUP_ZERO = sum(1 << state for state in ZERO_GROUP_STATES)
MEMBER_ONE = tuple(
    sum(1 << state for state in GROUP_STATES if bit(state, member)) for member in range(9)
)
MEMBER_ZERO = tuple(GROUP_STATE_SET ^ members for members in MEMBER_ONE)


def projected_words(state_set):
    return {
        tuple(read_three(state, start) for start in (0, 3, 6))
        for state in GROUP_STATES if bit(state_set, state)
    }


def reconstruct_local_covers():
    """Test each set of up to four raw crossing laws on the nine local distinctions."""
    raw_laws = tuple(product(range(3), range(3, 6), range(6, 9)))
    single_law = {
        law: sum(1 << state for state in GROUP_STATES if allowed_state(state, (law,)))
        for law in raw_laws
    }
    equal_states = sum(
        1 << state for state in GROUP_STATES
        if len({read_three(state, start) for start in (0, 3, 6)}) == 1
    )
    covers = defaultdict(dict)
    count_by_size = {}
    states_per_cover = Counter()
    deletions_restoring_equal_words = 0
    for size in range(1, 5):
        examined = exact = 0
        for laws in combinations(raw_laws, size):
            examined += 1
            witnesses = GROUP_STATE_SET
            for law in laws:
                witnesses &= single_law[law]
            if witnesses & equal_states:
                continue
            if projected_words(witnesses) != set(UNEQUAL):
                raise AssertionError(f'Unexpected local reading for {laws}')
            exact += 1
            states_per_cover[witnesses.bit_count()] += 1

            used_members = tuple(
                tuple(sorted({law[group] % 3 for law in laws})) for group in range(3)
            )
            assert size == 4 and all(len(pair) == 2 for pair in used_members)
            parities = {
                sum(pair.index(member % 3) for pair, member in zip(used_members, law)) % 2
                for law in laws
            }
            assert len(parities) == 1
            parity = parities.pop()
            assert parity not in covers[used_members]
            covers[used_members][parity] = laws
            for retained in combinations(laws, size - 1):
                remaining_states = GROUP_STATE_SET
                for law in retained:
                    remaining_states &= single_law[law]
                if {(0, 0, 0), (1, 1, 1)} <= projected_words(remaining_states):
                    deletions_restoring_equal_words += 1
        count_by_size[size] = {'law_sets': examined, 'exact_covers': exact}
    assert set(covers) == set(product(MEMBER_PAIRS, repeat=3))
    assert all(set(parities) == {0, 1} for parities in covers.values())
    report = {
        'sets_examined': count_by_size,
        'cover_count_by_allowed_local_state_count': states_per_cover,
        'single_law_deletions_restoring_both_equal_local_words': deletions_restoring_equal_words,
    }
    return covers, report


def equality_patterns(count):
    """Assign pair names in order of first use, identifying ways to rename the members."""
    if count == 0:
        yield ()
        return
    for prefix in equality_patterns(count - 1):
        for name in range(min(2, max(prefix, default=-1) + 1) + 1):
            yield (*prefix, name)


def abstract_reading(triples):
    allowed = [state for state in GROUP_STATES if allowed_state(state, triples)]
    result = {tuple(read_three(state, start) for start in (0, 3, 6)) for state in allowed}
    deletions = []
    for removed, triple in enumerate(triples):
        retained = triples[:removed] + triples[removed + 1:]
        equal_witnesses = [
            word_text(tuple(bit(state, block) for block in range(9)))
            for state in ZERO_GROUP_STATES if allowed_state(state, retained)
        ]
        assert equal_witnesses, f'Unnecessary middle triple: {triple}'
        deletions.append({'removed': triple, 'middle_state_for_000': equal_witnesses[0]})
    assert result == set(UNEQUAL)
    return {
        'allowed_middle_states': len(allowed),
        'top_words_of_free_middle_assignments': sorted(map(word_text, result)),
        'single_triple_deletions': deletions,
    }


def rebuild_carriers(triples, local_covers):
    incidences = [tuple(index for index, triple in enumerate(triples) if block in triple)
                   for block in range(9)]
    for patterns in product(*(equality_patterns(len(holders)) for holders in incidences)):
        used = sum(2 + int(len(set(pattern)) > 1) for pattern in patterns if pattern)
        if used < 4 * len(triples) + 1:
            continue
        pair_at = {(block, cover): MEMBER_PAIRS[label]
                   for block, (holders, pattern) in enumerate(zip(incidences, patterns))
                   for cover, label in zip(holders, pattern)}
        options = []
        for cover, triple in enumerate(triples):
            by_parity = local_covers[tuple(pair_at[block, cover] for block in triple)]
            options.append(tuple(
                tuple(tuple(3 * block + member % 3 for block, member in zip(triple, law))
                      for law in by_parity[parity])
                for parity in (0, 1)
            ))
        for covers in product(*options):
            yield tuple(sorted(law for cover in covers for law in cover))


def witness_for_zero(laws):
    """Project out the third group by finding its least assignment for each first and second group."""
    assert all(0 <= a < 9 <= b < 18 <= c < 27 for a, b, c in laws)
    # Fix a zero-reading first group. Each law then forces a third-group bit if
    # its second-group bit agrees with its first. Use one mask for the 512
    # possible second-group assignments, on which requirements act in parallel.
    requirements = tuple((1 << a, MEMBER_ONE[b - 9], MEMBER_ZERO[b - 9], c - 18)
                         for a, b, c in laws)
    for first in ZERO_GROUP_STATES:
        force_one = [0] * 9
        force_zero = [0] * 9
        for first_bit, second_one, second_zero, third in requirements:
            if first & first_bit:
                force_zero[third] |= second_one
            else:
                force_one[third] |= second_zero
        eligible = GROUP_ZERO
        for needs_one, needs_zero in zip(force_one, force_zero):
            eligible &= ~(needs_one & needs_zero)
        if not eligible:
            continue

        # For each compatible second group, give a third-group distinction
        # value one only when forced. Majority is monotone in every distinction.
        least_third_reads_one = majority_bits(
            majority_bits(*force_one[:3]),
            majority_bits(*force_one[3:6]),
            majority_bits(*force_one[6:]),
        )
        eligible &= ~least_third_reads_one
        if eligible:
            second = (eligible & -eligible).bit_length() - 1
            third = sum(bit(mask, second) << member for member, mask in enumerate(force_one))
            raw = first | (second << 9) | (third << 18)
            assert read_top(raw) == (0, 0, 0) and allowed_state(raw, laws)
            return raw
    return None


def raw_reading(laws):
    witnesses = {}
    for word in UNEQUAL:
        raw = sum(((1 << 9) - 1) << (9 * group) for group, value in enumerate(word) if value)
        assert read_top(raw) == word and allowed_state(raw, laws)
        witnesses[word_text(word)] = raw
    equal = witness_for_zero(laws)
    if equal is not None:
        opposite = ((1 << 27) - 1) ^ equal
        assert read_top(opposite) == (1, 1, 1) and allowed_state(opposite, laws)
        witnesses['000'] = equal
        witnesses['111'] = opposite
    return witnesses


def read_archive():
    with (OUT / 'minimal.json').open() as stream:
        classes = [row for row in json.load(stream)['classes'] if row['size'] <= 6]
    with (OUT / 'bindcheck.json').open() as stream:
        rows = json.load(stream)
    assert len(rows) == len(classes)
    with (OUT / 'bindcheck.log').open() as stream:
        log_rows = [line.strip().split(' ', 1) for line in stream if line.strip()]
    assert [index for index, _ in log_rows] == list(map(str, range(len(classes))))
    assert {index: ast.literal_eval(body) for index, body in log_rows} == rows
    return classes, rows


def middle_triples(row):
    return tuple(tuple(3 * group + slot for group, slot in enumerate(triple))
                 for triple in row['representative'])


def audit(limit):
    started = perf_counter()
    classes, saved = read_archive()
    local_covers, local_report = reconstruct_local_covers()
    checked_classes = []
    word_sets = Counter()
    expected = tuple(map(word_text, UNEQUAL))
    for index, row in enumerate(classes):
        triples = middle_triples(row)
        words = Counter()
        mismatches = []
        digests = hashlib.sha256()
        count = 0
        for laws in rebuild_carriers(triples, local_covers):
            if limit is not None and count == limit:
                break
            count += 1
            digests.update(bytes(member for law in laws for member in law))
            witnesses = raw_reading(laws)
            observed = tuple(sorted(witnesses))
            words[' '.join(observed)] += 1
            word_sets[' '.join(observed)] += 1
            if expected != observed:
                mismatches.append({'laws': laws, 'witnesses': witnesses})
        archive_row = saved[str(index)]
        aggregate_agreement = archive_row == {
            'size': len(triples), 'carriers': count,
            'not exactly the six unequal top words': len(mismatches),
        }
        checked_classes.append({
            'representative_index': index,
            'crossing_triples': triples,
            'middle_reading': abstract_reading(triples),
            'tested_carriers': count,
            'allowed_top_word_sets': words,
            'mismatches': mismatches,
            'archived_summary': archive_row,
            'archive_agrees': aggregate_agreement if limit is None else None,
            'law_sequence_sha256': digests.hexdigest(),
        })
    input_paths = [OUT / 'minimal.json', OUT / 'bindcheck.json', OUT / 'bindcheck.log',
                   STUDY / 'bindcheck.py']
    return {
        'scope': 'Two levels of majority on 27 read distinctions, with unread distinctions free.',
        'assumption': 'Crossing reading, A334.',
        'prune': 'At least 4m + 1 used members for m four-law covers; A336 and A338.',
        'coverage': 'all deposited representatives with at most six triples' if limit is None
                    else f'up to {limit} carriers per deposited representative',
        'raw_state_method': 'Direct witnesses for the unequal words; exact projection of each equal word.',
        'source_sha256': {str(path.relative_to(STUDY)): hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in input_paths},
        'saved_log_agrees_with_saved_json': True,
        'local_cover_reconstruction': local_report,
        'allowed_top_word_sets': word_sets,
        'tested_carriers': sum(word_sets.values()),
        'crossing_triple_deletions_restoring_both_equal_words': sum(
            len(row['middle_reading']['single_triple_deletions']) for row in checked_classes
        ),
        'classes': checked_classes,
        'seconds': round(perf_counter() - started, 3),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit-per-class', type=int)
    options = parser.parse_args()
    result = audit(options.limit_per_class)
    print(json.dumps(result, indent=2))
    if any(row['mismatches'] or row['archive_agrees'] is False for row in result['classes']):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
