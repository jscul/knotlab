"""Exhaust the queried pre-merger and post-merger histories of the positive erased ten-step payer law."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cache
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter
import sys

HERE = Path(__file__).resolve().parent
FIRST_PART = HERE.parent / 'GROWN-ORDER-20261206-001A'
sys.path.insert(0, str(FIRST_PART))
import grow

FRESH = grow.FRESH
ABC = (0, 1, 2)
AC = (0, 2)
BC = (1, 2)


@dataclass
class Trace:
    rows: tuple
    first: str
    d: int | None
    e: int | None
    closed: int | None
    steps: tuple


def small_full_law(limit):
    instrument = grow.Instrument()
    for row, knots in grow.archived_rosters(limit):
        board = grow.Roster(knots)
        for payer, third, _, _ in row['labelled_offers']:
            p = tuple(payer)
            canon = grow.canonicalize(board.local(p), p)
            images = canon.action_images((third,))
            assert len(images) == len(images[0]) == 1
            instrument.add(canon.key, images[0][0], ('full_reference_unclipped', row['written'], p))
    released = grow.read(HERE.parent / 'GROWN-ORDER-20261206-001/language/active_language.json.gz')['allowed_third_images']
    full_small = {bytes.fromhex(key): tuple(thirds) for key, thirds in released.items()
                  if (len(bytes.fromhex(key)) - 2) // 6 <= limit}
    assert full_small == {key: (value[0],) for key, value in instrument.positive.items()}
    return instrument


@cache
def physical(rows):
    return grow.Roster(rows)


@cache
def anchored(rows, d, e):
    board = physical(rows)
    start = rows.index(ABC)
    labels, connected = grow.flag_labels(rows, board.owners, (0, 1), start)
    assert connected and [labels[i] for i in ABC] == [0, 1, 2]
    # A pointwise-fixed seed forces the name mapping knot by knot across each shared pair.
    encoded = tuple(sorted(tuple(sorted(labels[v] for v in t)) for t in rows))
    return encoded, -1 if d is None else labels[d], -1 if e is None else labels[e]


@cache
def projected(rows, d, e):
    n = physical(rows).n
    reindex = (0, 1, 2, d, e)
    rowmasks = [sum(1 << i for i in t) for t in rows]
    words = set()
    for state in range(1 << n):
        if all(0 < state & mask < mask for mask in rowmasks):
            words.add(''.join(str((state >> i) & 1) for i in reindex))
    return tuple(sorted(words))


def complete(trace):
    return trace.d is not None and trace.e is not None


def scoring_pair(trace, desired):
    answer = (1, trace.e) if trace.first == 'ACD' else (0, trace.d)
    other = (0, trace.d) if trace.first == 'ACD' else (1, trace.e)
    return answer if desired else other


def advance(trace, offer):
    old = physical(trace.rows)
    d, e = trace.d, trace.e
    first = trace.first
    if offer.third == FRESH:
        if d is None and offer.payer == AC:
            d = old.n
            first = first or 'ACD'
        if e is None and offer.payer == BC:
            e = old.n
            first = first or 'BCE'
    closed = trace.closed
    if d is not None and e is not None and closed is None:
        closed = old.m + 1
    action = (offer.payer, offer.third, offer.knot)
    return Trace(old.child(offer.knot), first, d, e, closed, trace.steps + (action,))


def source_menu(instrument):
    @cache
    def menu(rows):
        board = physical(rows)
        assert board.whole_gate()['whole_gate_passes']
        assert all(board.local(p) == rows for p in board.boundary)
        offers, _, _ = instrument.menu(board)
        return tuple(offers)
    return menu


def trace_card(trace):
    core = [0, 1, 2, trace.d, trace.e]
    labels = {i: letter for i, letter in zip(core, 'ABCDE') if i is not None}
    board = physical(trace.rows)
    index, full = grow.flag_labels(trace.rows, board.owners, (0, 1), trace.rows.index(ABC))
    assert full
    extras = sorted((v for v in range(board.n) if v not in labels), key=index.get)
    labels.update((v, chr(ord('F') + j)) for j, v in enumerate(extras))
    def show(group):
        return ''.join(sorted(labels[x] for x in group))
    return {'first': trace.first, 'second_core_at_knots': trace.closed,
            'roster': sorted(show(t) for t in trace.rows),
            'steps_after_ABC': [{'payer': show(p), 'third': 'fresh' if third == FRESH else labels[third],
                                 'row': show(t)} for p, third, t in trace.steps]}


def uses_read(offer, after, prior):
    fresh = set(range(physical(after.rows).n)) - set(range(physical(prior.rows).n))
    if fresh & set(offer.knot):
        return True
    new_pairs = physical(after.rows).owners.keys() - physical(prior.rows).owners.keys()
    return offer.payer in new_pairs


def run(limit, include_extras_first=False):
    law = small_full_law(limit)
    menu = source_menu(law)
    base = (ABC,)
    first_offers = menu(base)
    assert {o.payer for o in first_offers} == set(combinations(ABC, 2))
    layer = []
    for first in first_offers:
        if include_extras_first or first.payer in (AC, BC):
            layer.append(advance(Trace(base, '', None, None, None, ()), first))
    unmarked = tuple(sorted((ABC, (0, 2, 3), (1, 2, 4))))
    base_projection = projected(unmarked, 3, 4)
    assert len(base_projection) == 16
    report = []
    witnesses = {}
    stage_projections = {}
    all_masks = defaultdict(set)
    for number in range(2, limit + 1):
        targets = [t for t in layer if complete(t)]
        raw_groups = defaultdict(list)
        for t in targets:
            key = anchored(t.rows, t.d, t.e)
            raw_groups[key].append(t)
        classes = Counter()
        relations_by_order = defaultdict(set)
        for key, traces in raw_groups.items():
            which = {t.first for t in traces}
            classes['same_roster_both_orders' if len(which) == 2 else 'same_roster_only_one_order'] += 1
            for order in sorted(which):
                t = next(t for t in traces if t.first == order)
                proj = projected(t.rows, t.d, t.e)
                assert set(proj) <= set(base_projection)
                relations_by_order[order].add(proj)
                all_masks[order].add(proj)
                reads = [o for o in menu(t.rows) if o.payer == scoring_pair(t, True) and o.third == FRESH]
                opposite = [o for o in menu(t.rows) if o.payer == scoring_pair(t, False)]
                tag = 'protected' if len(which) == 1 else 'reverse_reachable'
                classes[f'{tag}_order_class'] += 1
                if tag == 'protected' and 'first_order_protected_roster' not in witnesses:
                    witnesses['first_order_protected_roster'] = {'stage': number, 'roster_and_trace': trace_card(t),
                                                                'allowed_five_name_words': proj}
                if not reads or opposite:
                    continue
                if number == limit:
                    classes[f'{tag}_prospective_only_at_cap'] += 1
                    continue
                classes[f'{tag}_desired_only'] += 1
                assert len(reads) == 1
                outcome = advance(t, reads[0]) if number < limit else None
                followers = [o for o in menu(outcome.rows) if uses_read(o, outcome, t)] if number + 2 <= limit else []
                if followers:
                    classes[f'{tag}_desired_then_further_use'] += 1
                kind = f'{tag}_desired' + ('_then_further_use' if followers else '')
                if kind not in witnesses:
                    reverse = next((x for x in traces if x.first != t.first), None)
                    final = advance(outcome, followers[0]) if followers else (outcome or t)
                    witnesses[kind] = {'registered_prefix': trace_card(t), 'witness_with_read': trace_card(final),
                                       'matched_other_order': None if reverse is None else trace_card(reverse),
                                       'allowed_five_name_words': proj, 'stage': number,
                                       'supplement': 'Current eligibility only. The prospective birth is outside the horizon.' if number+1 > limit else ''}
        options = Counter(len(menu(t.rows)) for t in layer)
        cutoff = Counter(t.closed for t in targets)
        stage_projections[number] = {side: sorted(map(list, masks)) for side,masks in sorted(relations_by_order.items())}
        report.append({'written_knots': number,'labelled_paths_per_selected_order':dict(Counter(t.first for t in layer)),
                       'paths_with_both_core_writes_per_order':dict(Counter(t.first for t in targets)),
                       'all_complete_paths_by_second_core_stage': sorted(cutoff.items()),
                       'distinct_five_name_fixed_completed_rosters':len(raw_groups),'classes':dict(sorted(classes.items())),
                       'menu_sizes_over_all_paths':sorted(options.items()),
                       'distinct_five_name_projections_by_order':{side:len(masks) for side,masks in relations_by_order.items()}})
        if number < limit:
            layer = [advance(t, o) for t in layer for o in menu(t.rows)]
    return {'registered_total_knots':limit,'extra_knots_over_completed_core':limit-3,
            'unmarked_five_name_words':base_projection,'stages':report,'witnesses':witnesses,
            'distinct_five_name_projections_by_order_and_stage':stage_projections,
            'all_sizes_five_name_projections':{order:len(masks) for order,masks in all_masks.items()},
            'five_name_projections_feasible_on_both_orders':len(all_masks['ACD'] & all_masks['BCE']),
            'five_name_projections_feasible_at_only_one_order':len(all_masks['ACD'] ^ all_masks['BCE']),
            'positive_donor_physical_classes_used':len(law.positive)}


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--limit', type=int, default=9)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    assert 3 <= args.limit <= 9
    start = perf_counter()
    data = run(args.limit)
    if args.limit == 9:
        wider = run(args.limit, include_extras_first=True)
        data['allow_extras_before_both_core_writes'] = {key: wider[key] for key in ('stages', 'witnesses', 'all_sizes_five_name_projections', 'five_name_projections_feasible_on_both_orders')}
    data['seconds'] = round(perf_counter()-start,5)
    if args.output: args.output.write_text(json.dumps(data, indent=1)+'\n')
    for r in data['stages']:
        print(r['written_knots'],r['labelled_paths_per_selected_order'],r['classes'])
    print('witnesses',list(data['witnesses']),data['seconds'])
