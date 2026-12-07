"""Archived paid checks with a new exact reading and a literal substitute cause."""

from dataclasses import asdict, replace
from itertools import combinations, product
import sys

from panels import panels
from substitution import laws, menus, object_sha, prior


reads = sys.modules['readout']
paid = prior.matched_width


def candidate_axes(source, tape, nominal, cuts):
    """Original and upper names carried by the actual source or its measured roles."""
    return tuple(sorted(set(nominal) | {v for row in laws(tape) for v in row} |
                        {v for i in cuts for v in source.base[i]}))


def paid_leaf_slices(source, leaf, ordinal):
    result = []
    for start, end, names, missing, low in leaf.leaf_checks:
        if ordinal is None or not start < ordinal <= end:
            result.append([(start, end, names, missing, low)])
            continue
        before = source.base + laws(leaf.moves[start:end - 1])
        after = before + laws(leaf.moves[end-1:end])
        # These are the original logical slices, with both designated lower cuts.
        own_scope = set(v for k in after for v in k)
        expanded = set(candidate_axes(source, leaf.moves[start:end], names, low)) & own_scope
        changed, _, _ = panels(before, after, names, original_prime_points=expanded)
        accepts = []
        full_slice = laws(leaf.moves[start:end])
        for row in changed:
            restored = []
            for index, knot in enumerate(source.base):
                # A paid retained suffix cannot use a payer whose sole
                # physical donor is precisely the erased original knot.
                if prior.chronology(source.base[:index] + source.base[index + 1:], leaf.moves):
                    continue
                erased = source.base[:index] + source.base[index + 1:] + full_slice
                with reads.Exact(erased) as arm:
                    if all(arm.model(reads.units(row.axes, word)) is not None for word in row.losses):
                        restored.append(index)
            accepts.extend((start, end, row.axes, row.losses, cuts)
                           for cuts in combinations(restored, len(low)))
        result.append(accepts)
    return tuple(result)


def same_old_shape(raw, width):
    if not raw['passes']:
        return False
    table = raw['table']
    return table['width'] == width and table['before_full'] and table['after_count'] == (1 << width) - 2 and table['newly_excluded_exactly_signed_pair']


def actual_cause(source, tape, axes, raw, age):
    """An earlier substitute must itself restore the later lost pair when cut."""
    if age is None or age == len(tape):
        return {'status': 'the_designated_final_write_or_unaffected_side', 'raw': raw}
    label = f'birth_{age}'
    if label in raw['interventions']:
        assert all(row['cuts'][label]['crossed'] is not None for row in raw['signs'])
        return {'status': 'substitute_already_an_archived_cause', 'raw': raw, 'cut': label}
    before = source.base + laws(tape[:-1])
    absent = source.base + laws(tape[:age-1] + tape[age:])
    missing_knot = menus.law(tape[age-1])
    signs = []
    for archived in raw['signs']:
        bits = reads.units(axes, archived['word'])
        with reads.Exact(absent) as arm:
            static_return = arm.model(bits)
        if static_return is None:
            return {'status': 'unchanged_without_substitute', 'first_word': archived['word'],
                    'substitute': missing_knot, 'cohort_sha256': object_sha(absent)}
        same = reads.same_original(source.n, ((before, bits), (absent, bits)))
        if same is None:
            return {'status': 'static_substitute_essential_without_common_original', 'first_word': archived['word'],
                    'substitute': missing_knot, 'cohort_sha256': object_sha(absent), 'static_return': static_return}
        constraints = bits + reads.fixed_original(source.n, same)
        with reads.Exact(absent) as arm, reads.Exact(before) as full:
            returned = arm.model(constraints)
            old = full.model(constraints)
        assert returned is not None and old is not None and not prior.faithful.realizes((missing_knot,), int(returned, 16))
        signs.append(archived | {'cuts': archived['cuts'] | {label: {'crossed': returned, 'same_original': hex(same),
                                                                     'actual_before_at_same_original': old, 'removed': missing_knot}}})
    cuts = raw['interventions'] | {label: (None, age)}
    return {'status': 'explicit_chronological_substitute_cause', 'cut': label, 'raw': raw | {'signs': signs, 'interventions': cuts}}


def retained_control(source, tape, axes, raw, native, ordinal):
    causal = actual_cause(source, tape, axes, raw, ordinal)
    if 'raw' not in causal and causal['status'] != 'unchanged_without_substitute':
        return {'status': causal['status'], 'cause': causal}
    proved = causal.get('raw', raw)
    literal = prior.earliest_cut_refusal(source.base, tape, proved['interventions'])
    if literal:
        return {'status': 'literal_cut_payment_refused', 'raw': proved, 'cause': causal['status'], 'physical': literal}
    checked = paid.paid_controls(native, source.n, source.base, tape, axes, proved['signs'], proved['interventions'])
    if not checked['passes']:
        return {'status': checked['stage'], 'cause': causal['status'], 'raw': proved, 'paid': checked}
    assert checked['decoded_comparisons'] == 2 * (1 + 4 * len(proved['interventions']))
    return {'status': 'fully_paid', 'cause': causal['status'], 'raw': proved, 'paid': checked}


def remeasure(leaf, selected, new_output, slices):
    axes = tuple(v for v in selected.axes if v != new_output) + (new_output,)
    words = tuple(''.join(w[selected.axes.index(v)] for v in axes) for w in selected.losses)
    return replace(leaf, axes=axes, losses=words, output=new_output, leaf_checks=slices)


def paid_constituents(source, branch, ordinal, native, *, breadth=None):
    before = source.base + laws(branch.moves[:-1])
    after = before + laws(branch.moves[-1:])
    possible, ledger, total = panels(before, after, branch.axes, additions=breadth,
                                      original_prime_points=candidate_axes(source, branch.moves, branch.axes, branch.cuts))
    slices = paid_leaf_slices(source, branch, ordinal)
    hits, rejected = [], []
    for row in possible:
        if len(row.axes) != len(branch.axes):
            continue
        for output in (v for v in row.axes if v >= source.n):
            for physical_slices in product(*slices):
                cut_ids = tuple(i for candidate in physical_slices for i in candidate[-1])
                if len(set(cut_ids)) != len(branch.cuts):
                    continue
                option = replace(remeasure(branch, row, output, physical_slices), cuts=cut_ids)
                raw = prior.faithful.search.parent_raw(source.n, source.base, option)
                info = {'axes': option.axes, 'output': option.output, 'excluded': option.losses, 'found_by': row.found_by}
                if not same_old_shape(raw, len(branch.axes)):
                    rejected.append(info | {'status': raw.get('stage', 'different_signed_projection')})
                    continue
                receipt = retained_control(source, option.moves, option.axes, raw, native, ordinal)
                if receipt['status'] == 'fully_paid':
                    hits.append((option, info | receipt))
                else:
                    rejected.append(info | {'status': receipt['status'], 'failed_cut': receipt.get('paid', {}).get('failed_role')})
    return hits, {'panels_examined': total, 'pre_paid_exact_panels': [asdict(row) for row in possible],
                   'temporal_or_word_dispositions': ledger, 'unpaid_after_word_match': rejected,
                   'leaf_slices_with_all_required_lower_returns': [len(s) for s in slices]}
