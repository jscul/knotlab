"""Replay the two reported rounds and compare with the record after evaluation."""

import argparse
import json
import os
import subprocess
import sys
from itertools import combinations
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'research/NAE-LAYER-20261127-001/referee-R1'))
from growth_rule import advance, supports_of


BLOCKS = ((0, 5, 6), (1, 9, 10), (2, 3, 4))
WORDS = [1, 2, 3, 4, 5, 6]
CHUNK = 1 << 20


def bits_at(states, names):
    key = np.zeros(states.size, dtype=np.uint8)
    for name in names:
        key <<= 1
        key |= (states >> name) & 1
    return key


def majority(states, support):
    total = np.zeros(states.size, dtype=np.uint8)
    for distinction in support:
        total += (states >> distinction) & 1
    return total >= 2


def words_on(states, blocks):
    words = np.zeros(states.size, dtype=np.uint8)
    for block in blocks:
        words <<= 1
        words |= majority(states, block)
    return words


def full_image(counts):
    return np.flatnonzero(counts).tolist()


def enumerate_stage(supports, blocks=BLOCKS, *, pilot=False, capture_states=False):
    distinctions = sorted({name for support in supports for name in support})
    if distinctions != list(range(len(distinctions))):
        raise ValueError('Renumber the supports contiguously before enumerating')
    size = 1 << len(distinctions)
    patterns = [(1 << i, np.uint32(sum(1 << name for name in support))) for i, support in enumerate(supports)]
    counts = np.zeros((1 << len(supports), 8), dtype=np.int64)
    examples = np.full(counts.shape, -1, dtype=np.int64)
    views = [np.zeros((1 << len(support), 8), dtype=np.int64) for support in supports]
    view_examples = [np.full(view.shape, -1, dtype=np.int64) for view in views]
    captured = []
    for start in range(0, min(size, CHUNK) if pilot else size, CHUNK):
        states = np.arange(start, min(start + CHUNK, size), dtype=np.uint32)
        violations = np.zeros(states.size, dtype=np.uint16)
        for flag, mask in patterns:
            values = states & mask
            violations |= ((values == 0) | (values == mask)).astype(np.uint16) * flag

        # Keep all exact zero- and one-violation assignments. Each one-law
        # deletion adds precisely the assignments violating that law alone.
        relevant = (violations & (violations - 1)) == 0
        selected = states[relevant]
        categories = violations[relevant].astype(np.int32)
        words = words_on(selected, blocks)
        combined = 8 * categories + words
        counts += np.bincount(combined, minlength=counts.size).reshape(counts.shape)
        np.maximum.at(examples.ravel(), combined, selected)

        allowed = selected[categories == 0]
        if capture_states:
            captured.append(allowed)
        if allowed.size:
            allowed_words = words[categories == 0]
            for support, view, witnesses in zip(supports, views, view_examples, strict=True):
                local = 8 * bits_at(allowed, support).astype(np.int32) + allowed_words
                view += np.bincount(local, minlength=view.size).reshape(view.shape)
                np.maximum.at(witnesses.ravel(), local, allowed)
    return counts, examples, views, view_examples, captured


def summarize(supports, blocks, start_count, summary):
    counts, examples, views, view_examples, _ = summary
    needed = [i for i in range(len(supports)) if (counts[1 << i, [0, 7]] > 0).any()]
    pairs = []
    for block_index in range(3):
        upper_bit = 1 << (2 - block_index)
        witnesses = []
        for support_index, by_value in enumerate(view_examples):
            for local_word, row in enumerate(by_value):
                low = next((int(s) for word, s in enumerate(row) if s >= 0 and not word & upper_bit), None)
                high = next((int(s) for word, s in enumerate(row) if s >= 0 and word & upper_bit), None)
                if low is not None and high is not None:
                    witnesses.append({'knot': support_index, 'local word': local_word, 'states': [low, high]})
                    break
        pairs.append(witnesses)

    image = full_image(counts[0])
    stage_record = {
        'knots': [list(support) for support in supports],
        'start knots': start_count,
        'states': int(counts[0].sum()),
        'words': image,
        'exactly not-all-equal': image == WORDS,
        'laws needed': needed,
        'births needed': [list(supports[i]) for i in needed if i >= start_count],
        'read at a single knot': [len(witnesses) < len(supports) for witnesses in pairs],
    }
    evidence = {
        'word counts': counts[0].tolist(),
        'deletions': [
            {
                'law': i,
                'added word counts': counts[1 << i].tolist(),
                'missing-word witnesses': {str(word): int(examples[1 << i, word]) for word in (0, 7)
                                           if examples[1 << i, word] >= 0},
            }
            for i in range(len(supports))
        ],
        'same-knot-value pairs with differing block majority': pairs,
        'single-knot assignments retaining all six outputs': [
            int(sum(full_image(row) == WORDS for row in view)) for view in views
        ],
        'feasible local assignments': [int(np.count_nonzero(view.sum(axis=1))) for view in views],
        'strict block failures': [
            [i for i, support in enumerate(supports) if len(set(block) & set(support)) > 1]
            for block in blocks
        ],
    }
    return stage_record, evidence


def validate_witnesses(stage, evidence, blocks):
    def violates(states):
        return [i for i, support in enumerate(stage['knots']) if len({states >> x & 1 for x in support}) == 1]

    def reads(state, block):
        return int(sum(state >> x & 1 for x in block) >= 2)

    for deletion in evidence['deletions']:
        for word, state in deletion['missing-word witnesses'].items():
            assert violates(state) == [deletion['law']]
            assert sum(reads(state, block) << (2 - j) for j, block in enumerate(blocks)) == int(word)
    for j, pairs in enumerate(evidence['same-knot-value pairs with differing block majority']):
        for pair in pairs:
            low, high = pair['states']
            support = stage['knots'][pair['knot']]
            assert not violates(low) and not violates(high)
            assert [low >> x & 1 for x in support] == [high >> x & 1 for x in support]
            assert reads(low, blocks[j]) == 0 and reads(high, blocks[j]) == 1


def canonical(image, clauses=None, witnesses=()):
    names = ('a', 'b', 'c')
    if clauses is None:
        clauses = [' '.join('~' + name if word & (1 << (2 - j)) else name for j, name in enumerate(names))
                   for word in range(8) if word not in image]
    result = subprocess.run(
        [sys.executable, '-B', '-m', 'knotlab', 'check', '--cnf', '; '.join(clauses),
         '--loops', 'a', 'b', '--contact', 'c', '--witnesses', *witnesses, '--json'],
        cwd=ROOT,
        env=dict(os.environ, PYTHONPATH=str(ROOT / 'tools')),
        check=True, capture_output=True, text=True,
    )
    report = json.loads(result.stdout)
    assert sorted(int(word, 2) for word in report['allowed']) == image
    return report


def canonical_fixed_system(supports, blocks, image):
    clauses = []
    for support in supports:
        clauses.append(' '.join(f'x{x}' for x in support))
        clauses.append(' '.join(f'~x{x}' for x in support))
    for output, block in zip(('a', 'b', 'c'), blocks, strict=True):
        for first, second in combinations(block, 2):
            clauses.append(f'~x{first} ~x{second} {output}')
            clauses.append(f'x{first} x{second} ~{output}')
    witnesses = [f'x{x}' for x in sorted({x for block in blocks for x in block})]
    return canonical(image, clauses, witnesses)


def catalogue(supports, allowed):
    blocks = list(combinations(range(1 + max(max(support) for support in supports)), 3))
    local_keys = [bits_at(allowed, support) for support in supports]
    kept = []
    for block in blocks:
        value = majority(allowed, block)
        if any(len(np.unique(key)) == len(np.unique(2 * key + value)) for key in local_keys):
            continue
        kept.append((block, sum(1 << x for x in block), int.from_bytes(np.packbits(value), 'big'), value))

    # Global complementation exchanges 000 and 111. A nonempty 111
    # intersection disqualifies a triple. Confirm every other word directly.
    triples = []
    disjoint = 0
    avoids_111 = 0
    for i, (first, first_mask, first_bits, first_values) in enumerate(kept):
        for j, (second, second_mask, second_bits, second_values) in enumerate(kept[i + 1:], start=i + 1):
            if first_mask & second_mask:
                continue
            used = first_mask | second_mask
            intersection = first_bits & second_bits
            for third, third_mask, third_bits, third_values in kept[j + 1:]:
                if third_mask & used:
                    continue
                disjoint += 1
                if intersection & third_bits:
                    continue
                avoids_111 += 1
                image = np.unique(4 * first_values + 2 * second_values + third_values).tolist()
                if image == WORDS:
                    triples.append([list(first), list(second), list(third)])
    return {'blocks': len(blocks), 'blocks passing locality': len(kept),
            'disjoint triples passing locality': disjoint, 'triples avoiding 111': avoids_111,
            'bound triples': triples}


def projection(supports, later_round, round1_counts, round2_counts):
    old_size = 1 + max(max(support) for support in supports)
    old_inputs = []
    fresh_sets = []
    for birth in later_round.births:
        assert set(birth.inputs) <= set(range(old_size))
        assert birth.fresh and set(birth.fresh).isdisjoint(range(old_size))
        old_inputs.append(birth.inputs)
        fresh_sets.append(birth.fresh)
    assert sum(map(len, fresh_sets)) == len({x for fresh in fresh_sets for x in fresh})

    # Exercise the symbolic argument on every relevant old assignment,
    # including those satisfying only a single deletion among the old laws.
    states = np.arange(1 << old_size, dtype=np.uint32)
    weights = np.ones(len(states), dtype=np.int64)
    for inputs, fresh in zip(old_inputs, fresh_sets, strict=True):
        old_word = bits_at(states, inputs)
        monochromatic = (old_word == 0) | (old_word == (1 << len(inputs)) - 1)
        weights *= (1 << len(fresh)) - monochromatic
    old_violations = np.zeros(len(states), dtype=np.uint16)
    for i, support in enumerate(supports):
        word = bits_at(states, support)
        old_violations |= ((word == 0) | (word == (1 << len(support)) - 1)).astype(np.uint16) << i
    old_words = words_on(states, BLOCKS)
    matches = []
    for i, category in enumerate([0, *(1 << j for j in range(len(supports)))]):
        selected = old_violations == category
        weighted_counts = np.zeros(8, dtype=np.int64)
        np.add.at(weighted_counts, old_words[selected], weights[selected])
        round1_image = full_image(round1_counts[category])
        round2_image = full_image(round2_counts[category])
        assert weighted_counts.tolist() == round2_counts[category].tolist()
        assert round1_image == round2_image
        matches.append({'sole law violated': None if i == 0 else i - 1, 'image': round1_image,
                        'extension word counts': weighted_counts.tolist()})
    return {'old inputs': old_inputs, 'independent fresh distinctions': fresh_sets,
            'minimum extensions of any old assignment': int(weights.min()),
            'maximum extensions of any old assignment': int(weights.max()),
            'intact and exact single old-law violations': matches}


def clause_deletions(supports, blocks):
    states = np.arange(1 << (1 + max(max(support) for support in supports)), dtype=np.uint32)
    violations = np.zeros(states.size, dtype=np.uint16)
    for i, support in enumerate(supports):
        values = bits_at(states, support)
        violations |= (values == 0).astype(np.uint16) << (2 * i)
        violations |= (values == (1 << len(support)) - 1).astype(np.uint16) << (2 * i + 1)
    words = words_on(states, blocks)
    assert np.unique(words[violations == 0]).tolist() == WORDS
    tests = []
    for i, support in enumerate(supports):
        for forbidden in (0, 1):
            violates_only_here = violations == 1 << (2 * i + forbidden)
            added = np.bincount(words[violates_only_here], minlength=8).tolist()
            assert added[0] > 0 or added[7] > 0
            tests.append({'knot': i, 'clause forbids all': forbidden, 'added word counts': added})
    return tests


def locality_projection_control(start, growth):
    """Show that preserving old states can still create a new local reading."""
    first_join = growth.births[0]
    joined_pair = first_join.inputs
    assert len(joined_pair) == 2
    states = np.arange(1 << (1 + max(max(support) for support in start)), dtype=np.uint32)
    allowed = np.ones(states.size, dtype=np.bool_)
    for support in start:
        values = bits_at(states, support)
        allowed &= (values != 0) & (values != (1 << len(support)) - 1)
    states = states[allowed]
    parity = ((states >> joined_pair[0]) ^ (states >> joined_pair[1])) & 1
    pairs = []
    for old_support in start:
        local = bits_at(states, old_support)
        for key in np.unique(local):
            agreeing = states[(local == key) & (parity == 0)]
            differing = states[(local == key) & (parity == 1)]
            if agreeing.size and differing.size:
                pairs.append([int(agreeing[0]), int(differing[0])])
                break
    assert len(pairs) == len(start)
    assert set(joined_pair) <= set(growth.supports[first_join.knot])
    return {'old reading': 'whether the two input distinctions differ', 'inputs': joined_pair,
            'new knot': growth.supports[first_join.knot], 'counterexamples for every old knot': pairs}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    start = supports_of((3, ((0, 1, 1), (0, 2, 1)), (1, 2, 2)))
    rounds = (advance(start),)
    rounds += (advance(rounds[0].supports),)
    assert all(round_.status == 'funded' for round_ in rounds)
    if args.pilot:
        data = enumerate_stage(rounds[1].supports, pilot=True)
        print(json.dumps({'round 2 assignments scanned': CHUNK, 'pilot allowed states': int(data[0][0].sum())}))
        return

    replay = {}
    evidence = {}
    stage_summaries = []
    for number, grown in enumerate(rounds, start=1):
        label = f'round {number}'
        summary = enumerate_stage(grown.supports, capture_states=number == 1)
        stage_summaries.append(summary)
        replay[label], evidence[label] = summarize(grown.supports, BLOCKS, len(start), summary)
        validate_witnesses(replay[label], evidence[label], BLOCKS)
        evidence[label]['canonical checker on measured image'] = canonical(replay[label]['words'])

    replay['knot checker on not-all-equal of the three majorities'] = evidence['round 1'][
        'canonical checker on measured image']['is_knot']
    recorded = json.loads((HERE.parent / 'post/first_hit.json').read_text())
    assert replay == recorded, 'Independent replay differs from post/first_hit.json'
    exact_catalogue = catalogue(rounds[0].supports, np.concatenate(stage_summaries[0][4]))
    with (HERE.parent / 'out/maj_0.jsonl').open() as raw_stream:
        first_raw = json.loads(next(raw_stream))
    assert first_raw['start'] == 0
    raw_round1 = first_raw['rounds'][1]
    assert [ex['blocks'] for ex in raw_round1['examples']] == exact_catalogue['bound triples']
    assert len(exact_catalogue['bound triples']) == raw_round1['bound triples']
    assert exact_catalogue['bound triples'][0] == [list(block) for block in BLOCKS]
    for example in raw_round1['examples']:
        blocks = example['blocks']
        comparison, _ = summarize(rounds[0].supports, blocks, len(start), enumerate_stage(rounds[0].supports, blocks))
        assert comparison['laws needed'] == example['laws needed']
        assert bool(comparison['births needed']) == example['a birth needed']
    assert raw_round1['with a birth needed'] == sum(row['a birth needed'] for row in raw_round1['examples'])
    evidence['first census start, round 1 catalogue'] = exact_catalogue
    evidence['projection'] = projection(rounds[0].supports, rounds[1], stage_summaries[0][0], stage_summaries[1][0])
    evidence['locality projection limit'] = locality_projection_control(start, rounds[0])
    local_laws = replay['round 1']['laws needed']
    local_supports = tuple(rounds[0].supports[i] for i in local_laws)
    names = {old: j for j, old in enumerate(sorted({x for support in local_supports for x in support}))}
    assert set(names) == {x for block in BLOCKS for x in block}
    local_blocks = tuple(tuple(names[x] for x in block) for block in BLOCKS)
    local_supports = tuple(tuple(names[x] for x in support) for support in local_supports)
    local_summary = enumerate_stage(local_supports, local_blocks)
    local_replay, local_evidence = summarize(local_supports, local_blocks, len(local_supports), local_summary)
    assert local_replay['words'] == replay['round 1']['words']
    assert local_replay['laws needed'] == list(range(len(local_laws)))
    assert local_replay['read at a single knot'] == [False] * 3
    validate_witnesses(local_replay, local_evidence, local_blocks)
    local_evidence['canonical checker on four laws and three majority definitions'] = canonical_fixed_system(
        local_supports, local_blocks, WORDS)
    local_evidence['canonical checker after deleting the corresponding birth law'] = canonical_fixed_system(
        local_supports[:-1], local_blocks, list(range(8)))
    assert local_evidence['canonical checker on four laws and three majority definitions']['is_knot']
    assert not local_evidence['canonical checker after deleting the corresponding birth law']['is_knot']
    evidence['fixed four-law system'] = {'retained law indices': local_laws, 'original to packed': names,
                                        'blocks': local_blocks, 'replay': local_replay, 'evidence': local_evidence,
                                        'individual CNF clause deletions': clause_deletions(local_supports, local_blocks)}
    print(json.dumps({'all fields match': True, 'replay': replay, 'evidence': evidence}, indent=2))


if __name__ == '__main__':
    main()
