"""Check the archived instant and first exposure without calling either reuse."""

from collections import Counter
from time import perf_counter
import json

from payments import native, omitted_roster
from search import verify_design, write_result
from semantics import SharedOriginal, State, WordFloor, equal_clause, flip, pins, words
from sources import ARTIFACTS, Offer, load_parents


def zero(parent):
    counts = Counter()
    pre = parent.written[:-1]
    post = parent.written
    with State(pre, len(parent.names)) as before, State(post, len(parent.names)) as after, SharedOriginal((pre, post), len(parent.names)) as both:
        for axes in parent.panels():
            old = set(before.table(axes))
            new = set(after.table(axes))
            lost = old-new
            counts['panels'] += 1
            counts['new_complementary_word_pairs_at_archived_top'] += len(lost)//2
            proper = all(len({w[:j]+w[j+1:] for w in new}) == 1 << (len(axes)-1) for j in range(len(axes)))
            counts['new_proper_loss_panels_at_archived_top'] += bool(lost) and proper
            for word in sorted(w for w in lost if w[0] == '0'):
                mate = both.models((pins(axes, word), pins(axes, word[:-1]+flip(word[-1]))))
                counts['same_original_sibling_pairs_at_archived_top'] += mate is not None
                counts['proper_same_original_sibling_pairs_at_archived_top'] += proper and mate is not None
    return {'archived_readouts': dict(counts), 'qualifying_extensions': 0,
            'reason': 'The archived closing is the ancestral cut itself. Zero additional births cannot retain a later determining birth.'}


def same_constant_pair(reader, assumed, first, payer):
    a, b = payer
    x, y = first >> a & 1, first >> b & 1
    if x != y:
        return None
    is_fixed = all(reader.model(assumed+((1-2*x)*(v+1),)) is None for v in payer)
    return x if is_fixed else None


def first_exposure(parent):
    counts = Counter()
    possible = []
    grown = len(parent.names)
    for_reading = parent.panel_contexts()
    scope = len(for_reading)*(1 << (len(parent.axes)-2))*len(parent.common_payers)
    with WordFloor(parent) as floor:
        for context in for_reading:
            for word in words(len(context), canonical=True):
                counts['old_contexts'] += 1
                fate, first = floor.potential(context, word, needs_mate=False)
                counts[fate] += 1
                if first is None:
                    continue
                fixed = pins(context, word)
                for p in parent.common_payers:
                    counts['payer_checks_after_earlier_defects'] += 1
                    violated = same_constant_pair(floor.reader, fixed, first, p)
                    if violated is None:
                        continue
                    counts['forced_first_exposure'] += 1
                    axes, missing = context+(grown,), word+str(violated)
                    chosen = Offer(p, grown, True)
                    after = parent.written + (chosen.knot,)
                    with State(after, grown+1) as outcome:
                        table = outcome.table(axes)
                    proper = all(len({w[:j]+w[j+1:] for w in table}) == 1 << (len(axes)-1) for j in range(len(axes)))
                    if not proper:
                        counts['improper_after_exposure'] += 1
                        continue
                    required = pins(axes, missing)
                    for cut in parent.cuts:
                        prior_cut = parent.starting_stage(cut) + (chosen.knot,)
                        defect = equal_clause(cut.knot)
                        if cut.lower is not None:
                            with State(prior_cut, grown+1, extra=defect) as cut_arm:
                                restored = cut_arm.model(required)
                        else:
                            with SharedOriginal((parent.written, prior_cut), grown+1, extra=((), defect)) as cut_arm:
                                restored = cut_arm.models((fixed, required))
                        if restored is None:
                            counts[f'cannot_return_{cut.name}'] += 1
                            break
                    else:
                        age = len(parent.events)+1
                        actual = parent.events + (chosen.event(age),)
                        all_arms = all(native.run(omitted_roster(parent, cut), actual, omit=None if cut is None else cut.birth)['passes']
                                       for cut in (None, *parent.cuts))
                        counts['all_literal_and_native_arms' if all_arms else 'native_refusal'] += 1
                        possible.append({'axes': axes, 'word': missing, 'offer': chosen.event(age), 'all_native_arms': all_arms})
    return {'diagnostic_only': True, 'raw_payer_context_signed_choices': scope, 'counts': dict(counts), 'offers': possible,
            'genuinely_present_before': False, 'can_pay_a_same_sign_next_close_from_the_held_context': False,
            'why_no_next_same_sign_payer': 'Its only current neighbors are the names of its introducing payer, both at the lost value.'}


def main():
    start = perf_counter()
    evidence = {'design': verify_design(), 'new_raw_draws': 0, 'profiles': [{'parent': parent.label, 'zero': zero(parent),
                                                                             'fresh_one': first_exposure(parent)} for parent in load_parents()]}
    elapsed = perf_counter()-start
    path = ARTIFACTS / 'old-and-first-exposure.json.gz'
    digest = write_result(path, evidence, elapsed)
    print(json.dumps({'out': str(path), 'sha256': digest, 'elapsed_seconds': elapsed, 'results': evidence['profiles']}, separators=(',', ':')))


if __name__ == '__main__':
    main()
