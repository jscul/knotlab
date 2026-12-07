"""Recheck the whole output and reconcile the two physical interface readers."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from time import perf_counter

import interface_report as iface
import run_alternatives as runner
import same_payer_replay as replay


def enclosing(key):
    n, age, third, fresh = key
    s = runner.CHECKS[n]
    tape, name = replay.insertion(s.tape, age, s.tape[age-1][0], third, fresh)
    target = s.leaves[0].output if n == 47 else s.root['third']
    whole = replace(s.leaves[0], moves=tape, output=name(target))
    return iface.interface(s.base, n, whole)


def main():
    begun = perf_counter()
    here = runner.HERE
    first, second = here/'comparisons.json.gz', here/'interface.json.gz'
    observed = replay.read(first)
    logical = replay.read(second)
    assert logical['bound_paid_ledger_sha256'] == replay.file_sha(first)
    local = logical['concrete_alt_controls']
    independent, receipts = {}, []
    for n in (47, 139):
        prior = here.parent / 'referee' / f'reusable_{n}.json'
        receipts.append({'file': str(prior.relative_to(replay.ROOT)), 'sha256': replay.file_sha(prior)})
        for item in replay.read(prior):
            independent[(n, item['age'], item['third'], item['fresh'])] = item
    picked = []
    for finite, extra in zip(observed, local, strict=True):
        strong = finite['verdict'] == 'harmless'
        weak = extra.get('archived_logical_slice_sensitivity', {}).get('full_verdict') == 'harmless'
        if strong or weak:
            picked.append((strong, weak, extra))
    runner.work_source()
    with ProcessPoolExecutor(max_workers=4, initializer=runner.work_source) as pool:
        results = list(pool.map(enclosing, [r['case'] for _, _, r in picked], chunksize=4))
    counts = Counter()
    rows = []
    for (strong, weak, altered), joint in zip(picked, results, strict=True):
        key = tuple(altered['case'])
        n, age, third, fresh = key
        referee = independent[key]
        leaf = altered['affected_leaf']
        local_gate = leaf.get('literal_interface') or leaf.get('archived_slice_only_interface')
        contextual = altered['later_leaf_in_actual_context']
        top_pass = joint['same_original_all_four_on_both_signs']
        part_pass = local_gate is None or local_gate['same_original_all_four_on_both_signs']
        later_pass = contextual is None or contextual['same_original_all_four_on_both_signs']
        assert top_pass == bool(referee['root'][1]) and referee['root'][0]
        if local_gate is not None:
            assert part_pass == bool(referee['affected_part'][1]) and referee['affected_part'][0]
        passed = top_pass and part_pass and later_pass
        if not passed:
            assert not fresh and third < n and (n, age) in ((47, 10), (139, 10), (139, 20), (139, 22))
            output = joint if (n, age) in ((47, 10), (139, 22)) else local_gate
            assert not output['same_original_all_four_on_both_signs']
            assert not any(q['passes'] for q in output['fixed_original_fibers'])
        counts[((n, age, fresh), 'finite_actual' if strong else 'archived_extra_only')] += 1
        counts[((n, age, fresh), 'all_reusable' if passed and strong else
                'finite_paid_but_interface_lost' if strong else 'archived_extra_reusable' if passed else 'archived_extra_interface_lost')] += 1
        rows.append({'case': key, 'primary_finite_harmless': strong, 'only_archived_logical_slice_harmless': weak,
                     'all_reusable_interfaces_pass': passed, 'enclosing_actual_interface': joint,
                     'affected_leaf_interface': local_gate, 'later_context_interface': contextual})
    assert len(rows) == 927 and sum(n for ((_, _, _), c), n in counts.items() if c == 'finite_paid_but_interface_lost') == 379
    receipt = {'paid_comparisons_sha256': replay.file_sha(first), 'direct_local_product_sha256': replay.file_sha(second),
               'independent_enclosing_receipts': receipts, 'all_reusable_specimens': rows,
               'counts': [{'n_age_fresh': k, 'grade': g, 'count': v} for (k, g), v in sorted(counts.items())],
               'mechanism': 'With original third t fixed, the inserted knot on the output and its companion forces t=1 in 00 and t=0 in 11.',
               'seconds': perf_counter() - begun}
    dest = here/'reusable_results.json.gz'
    print(dest, runner.save(dest, receipt), receipt['seconds'], flush=True)


if __name__ == '__main__':
    main()
