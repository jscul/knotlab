#!/usr/bin/env python3
"""Exact paid histories of the protected nines and their fixed continuations."""

import argparse
import gzip
import json
import sys
from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from time import perf_counter
from typing import NamedTuple


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
sys.path.insert(0, str(RESEARCH / 'GROWN-ORDER-20261206-001C'))
import small_clock as earlier_clock
from small_clock import FRESH, canonicalize, held, intrinsic_third, local, models, whole_gate, words


DICT = RESEARCH / 'GROWN-ORDER-20261206-001' / 'language' / 'active_language.json.gz'
SEED = ('ABC',)
CORE = ('ABC', 'ACD', 'BCE')
FORWARD = ('ABC', 'ACD', 'ADG', 'BCE', 'CDF', 'DFH', 'DGI', 'DHI', 'HIJ')
SWAP = str.maketrans('ABDE', 'BAED')
CORE_PAYERS = {'D': 'AC', 'E': 'BC'}


class Pay(NamedTuple):
    payer: str
    third: str
    row: str

    @property
    def added(self):
        (name,) = set(self.row) - set(self.payer)
        return name


SUFFIX = (Pay('BE', '+', 'BEK'), Pay('CE', '+', 'CEL'), Pay('CL', 'F', 'CFL'))


def mirror(value):
    return ''.join(sorted(value.translate(SWAP)))


def mirror_pay(pay):
    return Pay(*(mirror(word) for word in pay))


@cache
def dense(rows):
    names = tuple(sorted(set(''.join(rows))))
    return names, tuple(tuple(names.index(v) for v in row) for row in rows)


def reader():
    with gzip.open(DICT, 'rt') as source:
        positive = {bytes.fromhex(k): v for k, v in json.load(source)['allowed_third_images'].items()}
    assert len(positive) == 461

    @cache
    def menu(rows):
        names, numeric = dense(rows)
        boundary = held(numeric)
        offers = set()
        for payer in boundary:
            view = canonicalize(local(numeric, payer, 10), payer)
            for image in positive.get(view.key, ()):
                candidates = {FRESH} if image == FRESH else {v for label in view.maps for v in label if label[v] == image}
                (third,) = candidates
                assert third == intrinsic_third(numeric, payer, boundary)
                row = tuple(sorted((*payer, len(names) if third == FRESH else third)))
                new = tuple(sorted((*numeric, row)))
                if row not in numeric and whole_gate(new):
                    offers.add((''.join(names[v] for v in payer), '+' if third == FRESH else names[third]))
        return tuple(sorted(offers))

    return menu


def valid_payment(payer, third, row, names):
    if not set(payer) < set(row):
        return False
    pay = Pay(payer, third, row)
    return pay.added not in names if third == '+' else pay.added == third


def histories(target, menu):
    """All paths in the exact subset DAG, including other core payer spellings."""
    layers = [{SEED: [()]}]
    arcs = 0
    for _ in range(1, len(target)):
        following = defaultdict(list)
        for present, arrivals in layers[-1].items():
            names = set(''.join(present))
            for payer, third in menu(present):
                for row in target:
                    if row in present or not valid_payment(payer, third, row, names):
                        continue
                    arcs += 1
                    paid = Pay(payer, third, row)
                    child = tuple(sorted((*present, row)))
                    following[child].extend((*prior, paid) for prior in arrivals)
        layers.append(following)
    return {rows: paths for layer in layers for rows, paths in layer.items()}, arcs


@cache
def core_writes(path):
    return tuple((pay.added, pay.payer, pay.row, i + 2) for i, pay in enumerate(path)
                 if pay.third == '+' and pay.added in CORE_PAYERS)


@cache
def order(path):
    writes = core_writes(path)
    if any(CORE_PAYERS[name] != payer for name, payer, _, _ in writes):
        return 'different_spelling'
    if len(writes) < 2:
        return 'core_incomplete'
    return writes[0][2]


@cache
def literal_order(path):
    written = [pay.row for pay in path if pay.row in ('ACD', 'BCE')]
    return written[0] if len(written) == 2 else 'core_incomplete'


def protected(rows, paths):
    kinds = set(map(order, paths.get(rows, ()))) & {'ACD', 'BCE'}
    return len(kinds) == 1


class Pulse(NamedTuple):
    source_stage: int
    completion_stage: int
    common_pair: str
    sending: Pay
    completing: Pay

    @property
    def names(self):
        return set(self.sending.row + self.completing.row)

    @property
    def strict(self):
        return self.sending.added == self.completing.third


@cache
def pulses(path, include_delayed=False):
    found = []
    for end, old in enumerate(path):
        if old.third == '+':
            continue
        for start in range(0 if include_delayed else max(0, end - 1), end):
            fresh = path[start]
            common = set(fresh.row) & set(old.row)
            if fresh.third == '+' and fresh.added in old.row and len(common) == 2:
                assert sum(common <= set(receipt.row) for receipt in path[:end]) == 1
                found.append(Pulse(start + 2, end + 2, ''.join(sorted(common)), fresh, old))
    return tuple(found)


@cache
def links(path, include_delayed=False):
    return tuple((earlier, later) for earlier, later in combinations(pulses(path, include_delayed), 2)
                 if earlier.completion_stage < later.source_stage and earlier.names & later.names)


def stage_rows(path, age):
    return tuple(sorted((*SEED, *(pay.row for pay in path[:age - 1]))))


def pulse_card(pulse):
    return {'fresh_write_at': pulse.source_stage, 'old_write_at': pulse.completion_stage,
            'fresh': pulse.sending, 'old': pulse.completing, 'shared_pair': pulse.common_pair,
            'old_third_is_newborn': pulse.strict, 'intervening_writes': pulse.completion_stage - pulse.source_stage - 1,
            'position_relative_to_nine': ('before_or_at_nine' if pulse.completion_stage <= 9 else
                                          'cross_nine' if pulse.source_stage <= 9 else 'after_nine')}


def link_cards(path, paths, menu, *, include_delayed=False):
    linked = []
    for early, later in links(path, include_delayed):
        if include_delayed and all(p.completion_stage == p.source_stage + 1 for p in (early, later)):
            continue
        cutoff = later.completion_stage
        before = stage_rows(path, cutoff - 1)
        after = stage_rows(path, cutoff)
        next_paid = path[cutoff - 1] if len(path) >= cutoff else None
        support = set(early.completing.row) & set(later.sending.payer)
        linked.append({'first': pulse_card(early), 'second': pulse_card(later),
                       'shared_names_between_events': ''.join(sorted(early.names & later.names)),
                       'previous_closing_knot_names_on_next_fresh_payer': ''.join(sorted(support)),
                       'previous_closing_knot_holds_next_fresh_payer': ''.join(sorted(support)) == later.sending.payer,
                       'protected_before_receipt': protected(before, paths),
                       'protected_after_receipt': protected(after, paths),
                       'menu_before_receipt': menu(before), 'menu_after_receipt': menu(after),
                       'new_readers_held_by_closing_knot': [payer for payer, third in menu(after)
                            if set(payer) <= set(later.completing.row) and (payer, third) not in menu(before)],
                       'actual_paid_reader_after_receipt': next_paid})
    return linked


def path_card(path, nine, paths, menu):
    events = pulses(path)
    uses = []
    for pulse in events:
        made = pulse.completion_stage
        for age, pay in enumerate(path[made - 1:], made + 1):
            if set(pay.payer) <= set(pulse.completing.row):
                at = stage_rows(path, age - 1)
                uses.append({'completion': pulse.completing, 'completion_written_stage': made,
                             'later_paid_use': pay, 'paid_use_written_stage': age,
                             'core_complete_and_protected_before_use': protected(at, paths), 'before_complete_menu': menu(at)})
    return {'source_order': order(path), 'literal_core_knot_order': literal_order(path),
            'paid_core_introductions': core_writes(path), 'paid_writes': path,
            'passes_fixed_nine': len(path) >= 8 and stage_rows(path, 9) == nine,
            'pulses': [pulse_card(p) for p in events],
            'delayed_source_matches': [pulse_card(p) for p in pulses(path, True) if p.completion_stage > p.source_stage + 1],
            'linked_pulse_pairs': link_cards(path, paths, menu),
            'linked_pairs_involving_delay': link_cards(path, paths, menu, include_delayed=True),
            'later_paid_uses_on_pair_held_by_immediate_closing_knot': uses}


def profile(arrivals):
    return {
        'orders': dict(Counter(map(order, arrivals))),
        'literal_core_knot_orders': dict(Counter(map(literal_order, arrivals))),
        'birth_sources_by_core_role': {name: dict(Counter(p for path in arrivals for v, p, _, _ in core_writes(path) if v == name))
                                      for name in CORE_PAYERS},
        'pulse_count_by_order': {name: dict(Counter(len(pulses(p)) for p in arrivals if order(p) == name))
                                 for name in sorted(set(map(order, arrivals)))},
        'by_order_with_two_linked_pulses': dict(Counter(order(p) for p in arrivals if links(p))),
        'by_order_with_no_pulse': dict(Counter(order(p) for p in arrivals if not pulses(p))),
    }


def same_size_control(paths, nine, menu):
    by_age_order = defaultdict(list)
    for rows, all_paths in sorted(paths.items()):
        if len(rows) < 9:
            continue
        for path in all_paths:
            kind = order(path)
            if kind in ('ACD', 'BCE'):
                by_age_order[len(rows), kind].append((rows, path))

    outcomes = Counter()
    examples = {}
    for cases in by_age_order.values():
        for (left, lp), (right, rp) in combinations(cases, 2):
            shared = left == right
            states = ((left, lp), (right, rp))
            prefix = 'same_named_roster' if shared else 'different_named_rosters'
            measures = {'immediate_pulse_count': [len(pulses(p)) for _, p in states],
                        'strict_immediate_pulse_count': [sum(x.strict for x in pulses(p)) for _, p in states],
                        'linked_immediate_pair': [bool(links(p)) for _, p in states]}
            for metric, (lc, rc) in measures.items():
                if lc == rc:
                    continue
                key = f'{prefix}_different_{metric}'
                outcomes[key] += 1
                if min(lc, rc) == 0:
                    outcomes[key + '_absent_versus_present'] += 1
                if key not in examples:
                    examples[key] = [{'roster': rows, 'complete_menu': menu(rows), 'protected': protected(rows, paths),
                                      'history': path_card(path, nine, paths, menu)} for rows, path in states]
    return {'comparison_counts': outcomes, 'examples': examples}


def pair_status(rows, payer, menu):
    owners = sum(set(payer) <= set(row) for row in rows)
    option = dict(menu(rows)).get(payer)
    record = {'written_holders': owners, 'offered_third': option}
    if owners == 1:
        names, numeric = dense(rows)
        pair = tuple(names.index(v) for v in payer)
        viewed = local(numeric, pair, 10)
        record['radius_ten_key_hex'] = canonicalize(viewed, pair).key.hex()
        record['radius_ten_rows'] = [''.join(names[v] for v in row) for row in viewed]
    return record


def five_name_projection(rows):
    names, numeric = dense(rows)
    allowed, columns = models(numeric)
    return [''.join(map(str, w)) for w in words(allowed, columns, tuple(names.index(v) for v in 'ABCDE'))]


def sweep(nine, suffix, menu):
    targets = [nine]
    for paid in suffix:
        from_rows = targets[-1]
        assert menu(from_rows) == ((paid.payer, paid.third),)
        assert valid_payment(*paid, set(''.join(from_rows)))
        targets.append(tuple(sorted((*from_rows, paid.row))))
    paths, arcs = histories(targets[-1], menu)
    # This exact subset comparison permits arbitrary renaming of non-core names
    # onto the target. The score keeps the paid names A through E fixed.
    cards = []
    for i, target in enumerate(targets):
        actual = menu(target)
        opposite = tuple(sorted(mirror(row) for row in target))
        assert set(menu(opposite)) == {(mirror(p), mirror(third)) for p, third in actual}
        chosen = suffix[i] if i < len(suffix) else None
        arrivals = paths[target]
        sites = ('AD', 'BE') if i == 0 else ('CD', 'CE') if i == 1 else ('CL',)
        cards.append({'rows': target, 'next_paid_suffix_write': chosen, 'complete_menu': actual,
                      'same_named_payer_in_mirror': {p: pair_status(opposite, p, menu) for p, _ in actual},
                      'paired_receivers': {p: {'here': pair_status(target, p, menu), 'mirror': pair_status(opposite, p, menu)}
                                           for p in sites},
                      'histories': [path_card(path, nine, paths, menu) for path in arrivals], **profile(arrivals),
                      'retains_core_order': protected(target, paths), 'ABCDE_projection': five_name_projection(target)})

    deletes = []
    for row in sorted(set(nine) - set(CORE)):
        smaller = tuple(t for t in nine if t != row)
        deletes.append({'removed': row, 'legal_continuation_from_nine': False,
                        'reached_from_seed': bool(paths.get(smaller)), 'source_orders': profile(paths.get(smaller, ()))['orders']})
    return {'distinct_subsets_reached': len(paths), 'paid_subset_arcs': arcs, 'targets_in_order': cards,
            'same_size_same_core_order_controls': same_size_control(paths, nine, menu), 'deletions': deletes,
            'literal_menu_for_each_reached_subset': [[rows, menu(rows)] for rows in sorted(paths)]}


def selected_summary(cards):
    return [{'written': len(card['rows']), 'order_counts': card['orders'],
             'paths_through_nine_by_number_of_pulses': dict(Counter(len(s['pulses']) for s in card['histories']
                                                                  if s['passes_fixed_nine'])),
             'paths_through_nine_with_linked_pair': sum(bool(s['linked_pulse_pairs']) for s in card['histories']
                                                       if s['passes_fixed_nine']),
             'paths_through_nine_with_linked_pair_allowing_delay': sum(
                 bool(s['linked_pulse_pairs'] or s['linked_pairs_involving_delay']) for s in card['histories']
                 if s['passes_fixed_nine']),
             'paths_through_nine_with_any_cross_nine_match': sum(
                 any(p['position_relative_to_nine'] == 'cross_nine' for p in (*s['pulses'], *s['delayed_source_matches']))
                 for s in card['histories'] if s['passes_fixed_nine']),
             'linked_after_nine_paths_protected_after_completion': sum(
                 any(link['protected_after_receipt'] and link['second']['old_write_at'] >= 10
                     for link in (*s['linked_pulse_pairs'], *s['linked_pairs_involving_delay']))
                 for s in card['histories'] if s['passes_fixed_nine'])} for card in cards]


def archived_controls(menu):
    old = json.loads((RESEARCH / 'G1-MARK-AND-PAYER-20261206-001B' / 'checks.json').read_text())
    paths, _ = histories(CORE, menu)
    assert Counter(map(order, paths[CORE])) == {'ACD': 1, 'BCE': 1}
    first_outputs = {}
    for offer, referee in old['mark_erased_first_read_only'].items():
        assert (offer, '+') in menu(CORE)
        dest = tuple(referee['rows'])
        assert menu(dest) == tuple(map(tuple, referee['menu']))
        first_outputs[offer] = {'rows': dest, 'menu': menu(dest),
                                'CD_and_CE': {p: pair_status(dest, p, menu) for p in ('CD', 'CE')}}

    # Re-enrol the existing equal-size panel as a control, using its exact rooted matcher.
    small_menu = earlier_clock.active_reader()
    trials = [earlier_clock.Trace()]
    for _ in range(8):
        trials = [prior.write(pay) for prior in trials for pay in small_menu(prior.rows)]
    groups = defaultdict(list)
    for trial in trials:
        if trial.d is not None and trial.e is not None:
            groups[earlier_clock.anchored(trial.rows, trial.d, trial.e)].append(trial)

    known = old['previous_nine_class_control']
    assert len(groups) == known['checks']['rosters']
    admissions = []
    for group in groups.values():
        trial = group[0]
        names = earlier_clock.naming(trial)
        rows = tuple(sorted(earlier_clock.show(row, names) for row in trial.rows))
        ((payer, mode),) = menu(rows)
        assert mode == '+'
        (holder,) = [row for row in rows if set(payer) <= set(row)]
        counts = Counter(''.join(rows))
        (tip,) = [name for name in payer if counts[name] == 1]
        (third,) = set(holder) - set(payer)
        after_read = tuple(sorted((*rows, ''.join(sorted(payer + 'K')))))
        assert menu(after_read) == ((''.join(sorted(tip + third)), '+'),)
        orders = sorted({t.first for t in group})
        pulse_histogram = Counter(len(earlier_clock.pulses(t.steps)) for t in group)
        admissions.append({'rows': rows, 'paid_paths': len(group), 'source_orders': orders, 'first_complete_menu': menu(rows),
                           'first_old_holder': holder, 'next_complete_menu_after_first_output': menu(after_read),
                           'broad_source_match_counts_allowing_delay': pulse_histogram,
                           'immediate_pulse_count': Counter(len(earlier_clock.motifs(t.steps)['immediate']) for t in group)})
    assert sum(len(x['source_orders']) == 2 for x in admissions) == known['checks']['no_protected_core_order']
    return {'unmarked': {'rows': CORE, 'complete_menu': menu(CORE), 'legal_as_deletion': False,
                         'legal_unmarked_arrival_through_both_orders': True},
            'legal_first_output_on_unmarked': first_outputs, 'equal_size_nine_knot_classes': admissions}


def check_prior_anchored_counts(forward, reverse):
    previous = json.loads((RESEARCH / 'G1-MARK-AND-PAYER-20261206-001B' / 'result.json').read_text())
    for f, r, stage in zip(forward, reverse, previous['levels'], strict=True):
        (state,) = stage['states']
        assert tuple(state['roster']) == f['rows']
        for card, field in ((f, 'counts_from_ABC'), (r, 'opposite_counts_from_ABC')):
            assert {o: count for o, count in card['orders'].items() if o in ('ACD', 'BCE')} == state[field]
    return len(forward) + len(reverse)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--pilot', action='store_true', help='check the previously published nine-knot menu')
    modes.add_argument('--produce', action='store_true', help='write the frozen finite panel')
    args = parser.parse_args()
    start = perf_counter()
    menu = reader()
    if args.pilot:
        assert menu(FORWARD) == (('BE', '+'),)
        print(json.dumps({'published_menu_reproduced': True, 'wall_seconds': perf_counter() - start}))
        return

    forwards = sweep(FORWARD, SUFFIX, menu)
    reverse = tuple(sorted(mirror(row) for row in FORWARD))
    backwards = sweep(reverse, tuple(map(mirror_pay, SUFFIX)), menu)
    for f, r in zip(forwards['targets_in_order'], backwards['targets_in_order'], strict=True):
        assert {mirror(word) if word in ('ACD', 'BCE') else word: n for word, n in f['orders'].items()} == r['orders']
        assert len(f['histories']) == len(r['histories'])
        assert f['ABCDE_projection'] == r['ABCDE_projection'] == five_name_projection(CORE)
    summaries = {'forward': selected_summary(forwards['targets_in_order']),
                 'reverse': selected_summary(backwards['targets_in_order'])}
    result = {'active_dictionary_sha256': sha256(DICT.read_bytes()).hexdigest(), 'forward': forwards, 'reverse': backwards,
              'summaries': summaries, 'matched_controls': archived_controls(menu),
              'prior_anchored_targets_matched': check_prior_anchored_counts(forwards['targets_in_order'], backwards['targets_in_order']),
              'order_fields': {'orders': 'Requires D introduced on AC and E on BC. A different fresh payer leaves this order undefined.',
                       'literal_core_knot_orders': 'The order of the written ACD and BCE knots, independent of fresh birth spelling.',
                       'core_incomplete': 'The respective reading has not registered both of its core births.'},
              'scope': 'Append-only histories whose written knots lie in the two fixed twelve-knot targets. Core names '
                       'A through E are anchored. Other spellings of the designated core births are disclosed separately.'}
    (HERE / 'small_renewal.json').write_text(json.dumps(result, separators=(',', ':'), sort_keys=True) + '\n')
    print(json.dumps({'summaries': summaries, 'wall_seconds': round(perf_counter() - start, 5)}))


if __name__ == '__main__':
    main()
