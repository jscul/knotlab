"""Reconstruct the supplied fourth-level witness and test the wider replay."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from sys import modules
from time import perf_counter
from unittest.mock import patch

from earlier import file_sha, object_sha, save
from faithful_replay import NativeReplay, engine, exact_gate, menus, private_gate, search
from matched_width import paid_controls
from wide_reading import exact_table, independent_words


def private_agreement():
    shapes = (
        ((0, 1, 2),),
        ((0, 1, 2), (0, 1, 3), (1, 2, 4), (0, 2, 5)),
        ((0, 1, 2), (0, 1, 3), (0, 2, 4), (1, 2, 5), (2, 4, 6), (4, 6, 7)),
        ((0, 1, 2), (0, 1, 3), (2, 3, 4), (2, 3, 5)),
        ((0, 1, 2), (0, 1, 3), (0, 2, 3)),
    )
    counts = Counter()
    for base in shapes:
        p = max(v for k in base for v in k) + 1
        q = p + 1
        actual, _ = exact_gate(base)
        reference = engine.native_gate(base)
        assert actual['passes'] == reference['passes']
        if not actual['passes']:
            continue
        for a, b in engine.held_pairs(base):
            anchor = (a, b)
            one = base + ((a, b, p),)
            two = one + ((a, p, q),)
            for source, q_name in ((one, None), (two, q)):
                expected = engine.native_gate(tuple(sorted(source)))
                predicted = private_gate(base, anchor, p, q_name)
                assert predicted['passes'] == expected['passes'], (anchor, predicted, expected)
                counts['sponsorship_pass' if predicted['passes'] else 'sponsorship_fail'] += 1
            for z in set(range(p)) - set(anchor):
                supplied = two + ((z, p, q),)
                expected = engine.native_gate(tuple(sorted(supplied)))
                predicted = private_gate(base, anchor, p, q, z)
                assert predicted['passes'] == expected['passes'], (anchor, z, predicted, expected)
                counts['neutral_pass' if predicted['passes'] else 'neutral_fail'] += 1
    return dict(counts)


def supplied_fixture(extra_copies=0):
    archived = modules['check']
    old_lower, old_tape, axes, labels, cut_ids, _, _ = archived.fixture()
    original_n = max(v for t in old_lower for v in t) + 1
    assert original_n == 53
    shared = 11
    old_count = len(old_lower)
    parents, lower = [], ()
    n = (2 * original_n - 1) + 26 * extra_copies
    score = 1 - int(labels[0][-1])
    pins = {}
    for side in (0, 1):
        orig = {i: i for i in range(original_n)} if not side else {shared: shared} | {
            v: original_n + index for index, v in enumerate(i for i in range(original_n) if i != shared)}

        def mapping(v):
            return orig[v] if v < original_n else n + (v - original_n)

        remapped = tuple(tuple(sorted(orig[v] for v in row)) for row in old_lower)
        lower += remapped
        physical = menus.translate(old_tape, mapping)
        names = tuple(map(mapping, axes))
        for v, bit in zip(names[:-1], labels[0][:-1], strict=True):
            assert v not in pins or pins[v] == int(bit)
            pins[v] = int(bit)
        parents.append(menus.Branch(physical, names[-1], names, labels, tuple(i + side * old_count for i in cut_ids),
                                   len(old_tape), (10, 20), (), None, 'supplied_depth_three'))
    for copy in range(extra_copies):
        orig = {shared: shared} | {v: 2 * original_n - 1 + 26 * copy + i
                                   for i, v in enumerate(v for v in range(27) if v != shared)}
        lower += tuple(tuple(sorted(orig[v] for v in row)) for row in old_lower[:old_count // 2])
    base = tuple(lower)
    assert len({v for row in base for v in row}) == n and len(pins) == 21
    top = None
    for candidate in menus.top_menu(n, base, parents, pins, score):
        if candidate['serial_order'] != (0, 1):
            continue
        left = candidate['parents'][0]['output']
        mate = next(v for v in candidate['tape'][len(old_tape)-1][0] if v != left)
        if candidate['tape'][-2][0] == tuple(sorted((left, mate))) and left in candidate['tape'][-1][0]:
            top = candidate
            break
    assert top is not None and len(top['axes']) == 22 and len(top['tape']) == 46
    return n, base, top, (shared, pins[shared])


def supplied(extra_copies=0):
    start = perf_counter()
    n, base, proposal, shared = supplied_fixture(extra_copies)
    with patch.object(modules['readout'], 'exact_table', exact_table):
        raw = search.top_raw(n, base, proposal, shared)
    assert raw['passes'], raw
    assert raw['table']['before_full'] and raw['table']['newly_excluded_exactly_signed_pair']
    assert raw['table']['before_count'] == 1 << 22 and raw['table']['after_count'] == (1 << 22) - 2
    assert len(raw['interventions']) == 18
    first_seconds = perf_counter() - start
    verified = independent_words(n, base, proposal, raw)
    paid = paid_controls(NativeReplay(base), n, base, proposal['tape'], proposal['axes'], raw['signs'], raw['interventions'])
    assert paid['passes'], {k: v for k, v in paid.items() if k in ('stage', 'failed_role')}
    assert (len(paid['final_forks']), len(paid['earlier_forks']), len(paid['nested_forks'])) == (19, 18, 36)
    return {'status': 'supplied_positive_full_paid_fourth_level', 'source': 'four copies of the closed 27-name J lower',
            'additional_unmeasured_copies_for_price_only': extra_copies,
            'real_original_count': n, 'base': base, 'base_sha256': object_sha(base), 'proposal': proposal,
            'raw': raw, 'independent': verified, 'paid': paid, 'raw_projection_seconds': first_seconds,
            'total_seconds': perf_counter() - start}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--out', required=True, type=Path)
    cli.add_argument('--tiny-only', action='store_true')
    cli.add_argument('--extra-copies', type=int, default=0)
    args = cli.parse_args()
    got = private_agreement()
    assert got['neutral_pass'] and got['neutral_fail']
    print('literal ternary calibration', got, flush=True)
    result = {'private_gate_vs_literal': got}
    if not args.tiny_only:
        result['supplied'] = supplied(args.extra_copies)
        print('supplied positive / seconds / decoded comparisons', result['supplied']['total_seconds'],
              result['supplied']['paid']['decoded_comparisons'], flush=True)
    save(args.out, result)
    print(args.out, file_sha(args.out), flush=True)


if __name__ == '__main__':
    main()
