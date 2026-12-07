"""Propagate exact physical-payment probabilities from ABC through knot 23."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
import gzip
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
RANDOM = RESEARCH / 'RANDOM-ORDER-WEAVE-20261206-001'
EARLY = RANDOM / 'early_stops.json'

original_path = sys.path[:]
try:
    sys.path.insert(0, str(RESEARCH / 'RANDOM-ORDER-WEAVE-20261206-001A'))
    sys.path.insert(0, str(RANDOM / 'referee'))
    from native import EXCEPTION, FRESH, LANGUAGE, SEED, NativeLaw, Roster, gate, raw_action, whole_key
    from search import digest, read, save
    from physical_menu import Physical, Table, canonical
finally:
    sys.path[:] = original_path


SOURCE_AGE = 15
FINAL_AGE = 23
PARENT_CAP = 200000
PAYMENT_CAP = 800000
NEXT_CLASS_CAP = 50000


@dataclass(slots=True)
class ClassMass:
    identifier: int
    rows: tuple
    mass: Fraction
    first_paid_predecessor: object


# The two exact key implementations use different orientation and traversal
# orders. Only their equivalence classes are asserted to agree.
@lru_cache(maxsize=16384)
def exact_keys(rows):
    return whole_key(Roster(rows)), canonical(rows)


def ratio(x, y):
    return str(x / y) if y else None


def probabilities(incoming, dead, live, enrolled):
    assert dead + live == incoming
    data = {'incoming_unconditional': str(incoming), 'new_dead_unconditional': str(dead),
            'surviving_unconditional': str(live), 'cumulative_dead_unconditional': str(1 - live),
            'stop_given_incoming': ratio(dead, incoming), 'survive_given_incoming': ratio(live, incoming)}
    if enrolled is not None:
        assert enrolled
        data |= {'incoming_given_live_at_15': ratio(incoming, enrolled),
                 'new_dead_given_live_at_15': ratio(dead, enrolled),
                 'surviving_given_live_at_15': ratio(live, enrolled)}
    return data


def verify_old(result, early, first):
    h = result['written_knots']
    p = result['probabilities']
    if h <= 11:
        old = first['complete_levels'][h - 1]
        assert (old['written'], old['unlabelled_classes'], old['number_of_dead_classes']) == (
            h, result['arrived_classes'], result['terminal_classes']
        )
    if h in early:
        old = early[h]
        assert (old['first_dead'], old['live_menu']) == (p['new_dead_unconditional'], p['surviving_unconditional'])
        assert (old['dead_classes'], old['live_classes']) == (result['terminal_classes'], result['live_classes'])


def physical_menu(board, law, independent):
    primary = law.menu(board, details=True)
    actual, scans = Physical(board.rows).offers(independent, audit=True)
    got = [(o.payer, o.third, o.knot) for o in primary.offers]
    assert len(got) == len(set(got))
    assert sorted(got) == sorted(actual)
    assert [s['payer'] for s in primary.details] == [p for p, _, _ in scans] == list(board.boundary)
    assert all(sorted(s['endpoint_counts']) == list(degrees)
               for s, (_, degrees, _) in zip(primary.details, scans, strict=True))
    return primary, scans


def place_child(following, other_to_main, main_to_other, rows, mass, origin):
    key, other_key = exact_keys(rows)
    assert other_to_main.setdefault(other_key, key) == key
    assert main_to_other.setdefault(key, other_key) == other_key
    if key not in following:
        if len(following) >= NEXT_CLASS_CAP:
            return None
        following[key] = ClassMass(len(following), rows, Fraction(0), origin)
    target = following[key]
    target.mass += mass
    return target.identifier


def closed_receipts():
    prefix = read(RANDOM / 'referee/seed_exact.json')
    early_receipt = read(EARLY)
    assert early_receipt['seed_frontier_sha256'] == digest(RANDOM / 'referee/seed_exact.json')
    earlier = {a['knots']: a for a in early_receipt['native_six_birth_front_from_the_unique_nine']}
    return prefix, earlier


def census(write_ledger):
    t0 = perf_counter()
    first, earlier = closed_receipts()
    law, independent = NativeLaw(), Table()
    k0, _ = exact_keys((SEED,))
    current = {k0: ClassMass(0, (SEED,), Fraction(1), None)}
    previous_live = Fraction(1)
    enrolled = None
    survivors = []
    parent_count = action_count = payer_count = 0
    whole = []
    for age in range(1, FINAL_AGE + 1):
        begin = perf_counter()
        following = {}
        other_to_main, main_to_other = {}, {}
        classes = []
        partial_transition = None
        touched_mass = Fraction(0)
        dead, live = Fraction(0), Fraction(0)
        incoming = sum((node.mass for node in current.values()), Fraction(0))
        assert incoming == previous_live
        terminals, active = 0, 0
        histograms = Counter()
        paid_counts = Counter()
        for cell in current.values():
            if parent_count >= PARENT_CAP:
                partial = {'first_incomplete_age': age, 'arrived_classes': len(current),
                           'scanned_classes': len(classes), 'unclassified_incoming': str(incoming - touched_mass),
                           'verified_dead': str(dead), 'verified_live': str(live),
                           'survival_lower_bound': str(live), 'survival_upper_bound': str(incoming - dead)}
                write_ledger(age, classes, complete=False)
                return finish(whole, survivors, 'parent_cap', parent_count, action_count, payer_count, t0, partial)
            parent_count += 1
            touched_mass += cell.mass
            board = Roster(cell.rows)
            certificate = gate(board)
            menu, other = physical_menu(board, law, independent)
            payer_count += len(menu.details)
            payer_n = len(menu.offers)
            row_n = len({o.knot for o in menu.offers})
            histograms[payer_n, row_n] += 1
            actions = []
            if not payer_n:
                assert certificate['closed_at_six'] < certificate['names']
                terminals += 1
                dead += cell.mass
            else:
                active += 1
                live += cell.mass
                portion = cell.mass / payer_n
                for offer in menu.offers:
                    kind = ('three_three_fresh' if offer.source == EXCEPTION else
                            'inherited_fresh' if offer.third == FRESH else 'inherited_old')
                    paid_counts[kind] += 1
                    record = raw_action(offer) | {'kind': kind, 'outgoing_unconditional_mass': str(portion)}
                    if age < FINAL_AGE and partial_transition is None:
                        if action_count >= PAYMENT_CAP:
                            partial_transition = 'payment_cap'
                        else:
                            mapped = place_child(following, other_to_main, main_to_other, board.child(offer.knot),
                                                 portion, [cell.identifier, offer.payer, offer.third, offer.knot])
                            if mapped is None:
                                partial_transition = 'next_class_cap'
                            else:
                                action_count += 1
                                record['next_class'] = mapped
                    actions.append(record)
            classes.append({'id': cell.identifier, 'physical_roster': cell.rows,
                            'incoming_unconditional': str(cell.mass),
                            'first_paid_predecessor': cell.first_paid_predecessor,
                            'whole_gate': certificate, 'payment_count': payer_n, 'written_choice_count': row_n,
                            'native_menu_counts': menu.summary, 'independent_single_payer_reads': other,
                            'explicit_all_payer_checks_when_stopped': menu.details if not payer_n else None,
                            'payments': actions})
        if age == SOURCE_AGE:
            enrolled = live
            assert (active, enrolled) == (3, Fraction(1, 24))
            survivors = [{'id': s['id'], 'mass_from_ABC': s['incoming_unconditional'],
                          'mass_given_live_at_15': ratio(Fraction(s['incoming_unconditional']), enrolled),
                          'legal_payments': s['payment_count'], 'physical_roster': s['physical_roster']}
                         for s in classes if s['payment_count']]
        # Enrolled probability is the live part at 15. Old stops exactly at
        # that age are part of the published baseline, never its live sample.
        table = {'written_knots': age, 'arrived_classes': len(current), 'terminal_classes': terminals,
                 'live_classes': active, 'probabilities': probabilities(incoming, dead, live,
                                                                        enrolled if age > SOURCE_AGE else None),
                 'menu_sizes_paid_and_written': [[p, w, j] for (p, w), j in sorted(histograms.items())],
                 'total_payments_by_kind': paid_counts,
                 'complete_endpoint_menus': True, 'incoming_is_complete': True,
                 'seconds': perf_counter() - begin}
        if age != FINAL_AGE:
            next_mass = sum((cell.mass for cell in following.values()), Fraction(0))
            assert 0 <= next_mass <= live
            table['emitted_classes_at_next_age'] = len(following)
            table['emitted_unconditional_mass_at_next_age'] = str(next_mass)
            table['unexpanded_outgoing_mass_at_next_age'] = str(live - next_mass)
            assert partial_transition is not None or next_mass == live
        verify_old(table, earlier, first)
        write_ledger(age, classes, complete=True)
        whole.append(table)
        if age >= SOURCE_AGE:
            print('knots', age, 'states', len(current), 'live', active,
                  table['probabilities'], 'seconds', round(table['seconds'], 4), flush=True)
        if partial_transition is not None:
            return finish(whole, survivors, partial_transition, parent_count, action_count, payer_count, t0)
        current = following
        previous_live = live
    return finish(whole, survivors, 'all_eight_completed', parent_count, action_count, payer_count, t0)


def finish(whole, survivors, stop, parents, actions, payers, started, partial=None):
    final = whole[-1]
    paths = (EARLY, RANDOM / 'referee/seed_exact.json', LANGUAGE)
    return {'inputs_sha256': {str(p.relative_to(RESEARCH.parent)): digest(p) for p in paths},
            'study': 'exact propagation under uniform physical payer and third',
            'input_live_classes_at_fifteen': survivors, 'start_live_unconditional': '1/24',
            'final_complete_age': final['written_knots'], 'complete_ledger': whole, 'stop': stop,
            'incomplete_layer': partial,
            'unconditional_endless_growth_upper_bound': final['probabilities']['surviving_unconditional'],
            'conditional_endless_growth_upper_bound': final['probabilities'].get('surviving_given_live_at_15', '1'),
            'number_fully_classified_parents': parents, 'physical_transition_incidences_accounted': actions,
            'number_of_rooted_payers_dual_checked': payers,
            'budget': {'parent_cap': PARENT_CAP, 'payment_cap': PAYMENT_CAP, 'next_class_cap': NEXT_CLASS_CAP},
            'peak_rss_kib': getrusage(RUSAGE_SELF).ru_maxrss, 'seconds': perf_counter() - started}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=HERE / 'census.json.gz')
    parser.add_argument('--ledger', type=Path, default=HERE / 'literal_payments.jsonl.gz')
    args = parser.parse_args()
    args.ledger.parent.mkdir(parents=True, exist_ok=True)
    partial = args.ledger.with_name(args.ledger.name + '.partial')
    with partial.open('wb') as output:
        with gzip.GzipFile(filename='', mode='wb', fileobj=output, mtime=0) as receipts:
            def write_ledger(age, classes, *, complete):
                for row in classes:
                    document = {'age': age, 'scanned_layer_complete': complete, **row}
                    binary = json.dumps(document, separators=(',', ':'), sort_keys=True).encode('ascii')
                    receipts.write(binary + b'\n')

            data = census(write_ledger)
    partial.replace(args.ledger)
    data['literal_ledger_sha256'] = digest(args.ledger)
    data['literal_ledger'] = args.ledger.name
    save(args.out, data)
    print(args.out, digest(args.out), 'parents', data['number_fully_classified_parents'], 'seconds', data['seconds'])


if __name__ == '__main__':
    main()
