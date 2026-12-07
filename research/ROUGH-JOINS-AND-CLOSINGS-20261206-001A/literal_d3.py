"""Carry every issued paid depth-three case by the fixed original-name bijection."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import replace
from time import perf_counter
import sys

from lower_frames import D_ART, HERE, ROOT, dense_lower, file_sha, object_sha, read, rough_lower, save
from paid_join import PAID_C, PAID_D


saved_path = sys.path[:]
try:
    sys.path[:0] = (str(PAID_D), str(PAID_C))
    import trace_paid as prior_trace
    from paid_top import run
    from readout import original_projection_obstruction, parent_raw, top_raw
    from verify_top import verify
finally:
    sys.path[:] = saved_path


ROLLUP = D_ART / 'paid_native/rollup.json.gz'
ENROLLMENT_51 = D_ART / 'sample_distance_stream-0-51-full-48006-113019.json.gz'
PROVEN_47 = D_ART / 'trace_51/age-140.json.gz'
ARCHIVE_BY_SIZE = {47: 'stream-0-51', 80: 'stream-2-thinned', 81: 'stream-0-thinned'}


def binding(path):
    return {'path': str(path.relative_to(ROOT)), 'sha256': file_sha(path)}


def archival_case(size, lower, item):
    path = ROOT / item['receipt']
    ref = binding(path)
    assert ref['sha256'] == item['receipt_sha256']
    previous = read(path)
    assert previous['paid_top']
    panel, = previous['results']
    winner = panel['top']['winner']
    if size == 47:
        source = read(ENROLLMENT_51)['base_source']['physical_name_for_original_index']
        raw = read(ROOT / lower.source['path'])['all_retained_raw_knots'][:140]
        proper = prior_trace.Transport(source, raw)
        assert proper.base == lower.rows
        earlier = read(PROVEN_47)
        assert earlier['passes'] and earlier['archive_passes']
        proposal = proper.proposal(winner['proposal'])
        shared = (proper.name(panel['shared_public_original_and_value'][0]), panel['shared_public_original_and_value'][1])
        controls = earlier['paid']['receipt']
        parents = tuple((proper.branch(p['physical_parent']), earlier['parents'][i]['paid']['receipt'])
                        for i, p in enumerate(winner['both_paid_parents']))
        ref |= {'47_trace': binding(PROVEN_47)}
    else:
        assert previous['base_sha256'] == object_sha(lower.rows)
        identity = prior_trace.Transport(lower.physical_names,
                                         tuple(tuple(lower.physical_names[v] for v in k) for k in lower.rows))
        assert identity.base == lower.rows
        proposal = identity.proposal(winner['proposal'])
        shared = tuple(panel['shared_public_original_and_value'])
        controls = winner['paid']
        parents = tuple((identity.branch(p['physical_parent']), p['paid']) for p in winner['both_paid_parents'])
    needed = tuple(sorted({c for p in proposal['parents'] for c in p['cuts']}))
    assert len(needed) == 8
    return {'case_id': item['case_id'], 'source': ref, 'proposal': proposal, 'shared': shared,
            'parents': parents, 'controls': controls, 'eight_required': tuple((i, lower.rows[i]) for i in needed)}


def translated_controls(previous, translate):
    result = {}
    for group in ('final_forks', 'earlier_forks', 'nested_forks'):
        selected = {}
        for name, value in previous[group].items():
            prefix, *pieces = name.split('_')
            if prefix == 'lower':
                pieces[0] = str(translate[int(pieces[0])])
            selected['_'.join((prefix, *pieces))] = value
        result[group] = selected
    return result


def remapped_branch(branch, translate):
    own = tuple(translate[i] for i in branch.cuts)
    leaves = tuple((*args, tuple(translate[i] for i in cuts)) for *args, cuts in branch.leaf_checks)
    return replace(branch, cuts=own, leaf_checks=leaves)


def literal_comparison(fixed, target):
    position = {knot: i for i, knot in enumerate(target.rows)}
    absent = tuple((i, knot) for i, knot in fixed['eight_required'] if knot not in position)
    rec = {'lower': target.name, 'lower_sha256': object_sha(target.rows), 'case_id': fixed['case_id'],
           'archive': fixed['source'], 'required_eights_present': 8 - len(absent)}
    if absent:
        return rec | {'status': 'required_original_cause_absent', 'missing_exact_knots': absent}

    matched_cuts = {i: position[knot] for i, knot in fixed['eight_required']}
    inherited = fixed['proposal']
    tape = inherited['tape']
    proof = run(target.rows, tape, native=True)
    if not proof['passes']:
        return rec | {'status': 'literal_paid_chronology_refused', 'first_paid_refusal': proof['first_refusal']}
    original_axes = tuple(sorted(v for v in inherited['axes'] if v < target.n))
    obstructed = original_projection_obstruction(target.rows, original_axes)
    if obstructed:
        return rec | {'status': 'literal_old_word_block', 'original_word_certificate': obstructed}
    proposal = inherited | {'parents': tuple(p | {'cuts': tuple(matched_cuts[i] for i in p['cuts'])}
                                            for p in inherited['parents'])}
    n = target.n
    raw = top_raw(n, target.rows, proposal, fixed['shared'])
    if not raw['passes'] or not raw['width_above_both_parent_readings']:
        return rec | {'status': raw.get('stage') or 'literal_width_refused', 'raw': raw}

    identity = prior_trace.Transport(tuple(range(n)), target.rows)
    parents = []
    for old_branch, old_paid in fixed['parents']:
        branch = remapped_branch(old_branch, matched_cuts)
        local = parent_raw(n, target.rows, branch)
        if not local['passes']:
            return rec | {'status': 'literal_standalone_parent_signs_refused', 'failed_parent': branch.mark, 'raw': local}
        baseline = translated_controls(old_paid, matched_cuts)
        paid, _ = prior_trace.exact_controls(identity, target.rows, branch.moves, branch.axes, local['signs'],
                                            local['interventions'], baseline)
        if not paid['passes']:
            return rec | {'status': 'literal_standalone_parent_archive_anchor_refused', 'failed_parent': branch.mark,
                          'paid': paid}
        parents.append({'literal_raw': local, 'literal_paid': paid})
    baseline = translated_controls(fixed['controls'], matched_cuts)
    paid, _ = prior_trace.exact_controls(identity, target.rows, tape, proposal['axes'], raw['signs'], raw['interventions'], baseline)
    if not paid['passes']:
        return rec | {'status': 'literal_top_archive_anchor_refused', 'paid': paid}
    checked = verify(n, target.rows, proposal, raw)
    assert checked['passes']
    return rec | {'status': 'literal_paid_depth_three', 'proposal': proposal, 'raw': raw,
                  'standalone_parents': parents, 'comparison': paid, 'independent': checked}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--size', required=True, type=int, choices=ARCHIVE_BY_SIZE)
    cli.add_argument('--dense-control', action='store_true')
    a = cli.parse_args()
    t0 = perf_counter()
    archive = read(ROLLUP)
    docket = [w for w in archive['wins'] if w['roster'] == ARCHIVE_BY_SIZE[a.size]]
    assert len(docket) == {47: 1, 80: 203, 81: 10}[a.size]
    lower = dense_lower(a.size)
    if a.dense_control:
        targets = (lower,)
        # The first item in the sealed list is the predetermined positive.
        docket = docket[:1]
    else:
        targets = tuple(rough_lower(seed, a.size) for seed in range(16))
    outcomes = []
    for item in docket:
        fixed = archival_case(a.size, lower, item)
        for target in targets:
            outcomes.append(literal_comparison(fixed, target))
    counts = Counter(row['status'] for row in outcomes)
    if a.dense_control:
        assert counts['literal_paid_depth_three'] == 1
    out = HERE / 'literal' / (f'{a.size}-dense-calibration.json.gz' if a.dense_control else f'{a.size}.json.gz')
    answer = {'n': a.size, 'dense_control': a.dense_control, 'cohort': [x.source for x in targets],
              'archive': binding(ROLLUP), 'distinct_paid_archive_rows': len(docket),
              'candidate_by_target_count': len(outcomes), 'counts': dict(counts), 'rows': outcomes,
              'elapsed_seconds': perf_counter() - t0}
    save(out, answer)
    print(a.size, 'control' if a.dense_control else 'transplant', len(outcomes), counts,
          'seconds', answer['elapsed_seconds'], out, file_sha(out))


if __name__ == '__main__':
    main()
