"""Requalify the exact paid W and its two parents on a larger nested lower."""

from argparse import ArgumentParser
from sys import modules
from time import perf_counter
from unittest.mock import patch

from fifth_growth import OUT as GROWTH
from fifth_source import OLD_W
from fourth_archive import RESULTS, faithful_replay, file_sha, matched_width, object_sha, paid_search, read, save, wide_reading


menus, search = faithful_replay.menus, faithful_replay.search


def transfer(proposal, n):
    def name(v):
        return v+n-320 if v >= 320 else v

    return proposal | {'tape': menus.translate(proposal['tape'], name), 'axes': tuple(map(name, proposal['axes'])),
                       'outputs': tuple(map(name, proposal['outputs'])), 'third': name(proposal['third']),
                       'parents': [side | {'output': name(side['output']), 'axes': tuple(map(name, side['axes']))}
                                   for side in proposal['parents']]}


def same_tape(n, base, old, context):
    start = perf_counter()
    move = transfer(old['proposal'], n)
    with patch.object(modules['readout'], 'exact_table', wide_reading.exact_table):
        exact = search.top_raw(n, base, move, context)
    result = {'proposal': move, 'raw': exact}
    if not (exact['passes'] and exact['table']['before_full'] and len(exact['table']['after_missing']) == 2):
        return result | {'status': 'literal_signed_or_complete_projection_refusal', 'seconds': perf_counter()-start}
    if any(not s['distinct_fixed_original_four_to_three']['passes'] or
           s['distinct_fixed_original_four_to_three']['complete_original'] == s['original'] for s in exact['signs']):
        return result | {'status': 'distinct_fixed_original_refusal', 'seconds': perf_counter()-start}
    paid = matched_width.paid_controls(faithful_replay.NativeReplay(base), n, base, move['tape'], move['axes'],
                                      exact['signs'], exact['interventions'])
    result['paid'] = paid
    if not paid['passes']:
        return result | {'status': paid['stage'], 'seconds': perf_counter()-start}
    final = wide_reading.independent_words(n, base, move, exact)
    return result | {'status': 'passed', 'independent': final,
                     'surviving_output_and_recurrence': paid_search.surviving_output(base, move, exact),
                     'seconds': perf_counter()-start}


def run(n):
    start = perf_counter()
    native = read(GROWTH)['checkpoints'][str(n)]
    base = tuple(map(tuple, native['base']))
    assert object_sha(base) == native['base_sha256']
    prior = read(OLD_W)
    top = prior['verified']
    shared = prior['conditional_route_row']['shared']
    labels = dict(prior['conditional_route_row']['signed']['nominated_original_pins'])
    fourth = same_tape(n, base, top, (shared, labels[shared]))
    sides = []
    if fourth['status'] == 'passed':
        for ancestor in prior['parent_checks']:
            one, = ancestor['results']
            assert one['outcome'] == 'paid_top'
            sides.append(same_tape(n, base, one['top']['winner'], tuple(one['shared_public_original_and_value'])))
    return {'n': n, 'base_sha256': native['base_sha256'], 'old_W_sha256': file_sha(OLD_W), 'growth_sha256': file_sha(GROWTH),
            'real_width21_read': fourth, 'previous_depth3_parents_on_this_lower': sides,
            'fully_requalified_W': fourth['status'] == 'passed' and len(sides) == 2 and all(x['status'] == 'passed' for x in sides),
            'seconds': perf_counter()-start}


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('--names', type=int, choices=(640, 1280), required=True)
    n = p.parse_args().names
    answer = run(n)
    path = RESULTS / 'sources' / f'w100-s00-n{n}-W-port.json.gz'
    assert not path.exists()
    save(path, answer)
    print(path, file_sha(path), answer['real_width21_read']['status'], answer['fully_requalified_W'], answer['seconds'], flush=True)


if __name__ == '__main__':
    main()
