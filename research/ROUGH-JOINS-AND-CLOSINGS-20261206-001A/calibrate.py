"""Check the literal small rough feeder and the consecutive dense 47-name starts."""

from collections import Counter
from itertools import combinations, product
from time import perf_counter

from lower_frames import HERE, Growth, audit, dense_lower, object_sha, read, save
from literal_d3 import ARCHIVE_BY_SIZE, ROLLUP, archival_case, binding, run
from readout import Exact, literal_stage


def direct_words(rows, axes, fixed=()):
    missing = []
    states = {}
    with Exact(rows) as solver:
        for bits in product((0, 1), repeat=len(axes)):
            word = ''.join(map(str, bits))
            signed = tuple((v + 1) * (2 * b - 1) for v, b in (*fixed, *zip(axes, bits, strict=True)))
            state = solver.model(signed)
            if state is None:
                missing.append(word)
            else:
                states[word] = state
    return tuple(missing), states


def rough_feeder():
    rows = ((0, 1, 2), (0, 1, 3), (0, 2, 4), (0, 3, 4))
    assert Growth.replay(rows).knots == list(rows)
    structural = audit(rows)
    structural.pop('offered_knots')
    lost, actual = direct_words(rows, (1, 2, 3, 4))
    assert set(lost) == {'0011', '0101', '1010', '1100'} and len(actual) == 12
    for i in range(4):
        assert len({w[:i] + w[i+1:] for w in actual}) == 8
    axes = (1,)
    pins = ((2, 0), (4, 1), (3, 1))
    intact_missing, intact = direct_words(rows, axes, pins)
    omitted_missing, omitted = direct_words(rows[:-1], axes, pins)
    assert intact_missing == ('0',) and not omitted_missing
    assert any({1, 3} <= set(w) for w in rows[:-1])
    assert len({(int(omitted['0'], 16) >> v) & 1 for v in rows[-1]}) == 1
    stage_payers = set(p for row in rows[:-1] for p in combinations(row, 2))
    used_by_signed_control = {1, 2, 3, 4} | set(rows[-1])
    assert not any(set(p).isdisjoint(used_by_signed_control) for p in stage_payers)
    return {'rows': rows, 'whole_roster': structural, 'measured_axes': (1, 2, 3, 4),
            'exact_missing_words': lost, 'all_maximal_proper_projections_full': True,
            'held_feeder_pair': (1, 3), 'public_pair': (2, 4), 'pins': pins,
            'actual_name_1_states': intact, 'without_lower_034_name_1_states': omitted,
            'fixed_private_comparison_eligible_anchors': [],
            'paid_depth_three_grade': 'outside_size_fixture_has_one_feeder'}


def dense_chronology():
    dense = dense_lower(47)
    item, = (w for w in read(ROLLUP)['wins'] if w['roster'] == ARCHIVE_BY_SIZE[47])
    case = archival_case(47, dense, item)
    tape, axes = (case['proposal'][key] for key in ('tape', 'axes'))
    panels = []
    for age in (138, 139, 140):
        base = dense_lower(47, age=age)
        assert base.n == 47 and base.physical_names == dense.physical_names
        paid = run(base.rows, tape, native=True)
        before = literal_stage(base.rows, tape[:-1])
        after = literal_stage(base.rows, tape)
        with Exact(before) as pre, Exact(after) as post:
            pre_missing, post_missing = pre.missing(axes), post.missing(axes)
        missing_required = [k for _, k in case['eight_required'] if k not in base.rows]
        panels.append({'retained_birth': age, 'n': base.n, 'base_sha256': object_sha(base.rows),
                       'required_original_cause_missing': missing_required, 'real_tape_pays': paid['passes'],
                       'first_refusal': paid.get('first_refusal'), 'pre_missing': pre_missing,
                       'post_missing': post_missing, 'newly_missing': sorted(set(post_missing) - set(pre_missing))})
    assert not panels[0]['newly_missing'] and not panels[1]['newly_missing']
    assert panels[1]['real_tape_pays'] and panels[2]['real_tape_pays']
    assert panels[2]['newly_missing'] == sorted(case['proposal']['losses'])
    return {'archive': case['source'], 'panel': panels}


def main():
    start = perf_counter()
    output = HERE / 'calibration.json'
    res = {'rough_feeder': rough_feeder(), 'dense_47_chronological_control': dense_chronology(),
           'elapsed_seconds': perf_counter() - start}
    save(output, res)
    print(output, binding(output), res['elapsed_seconds'])


if __name__ == '__main__':
    main()
