#!/usr/bin/env python3
"""Exhaust the named small clock fixture using the complete positive dictionary."""

import argparse
import gzip
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'READ-PAIRS-20261206-001A'))
from rooted import FRESH, canonicalize, flag_labels, pairing


SEED = (0, 1, 2)
AC, BC = (0, 2), (1, 2)
LIMIT = 9
DICTIONARY = HERE.parent / 'GROWN-ORDER-20261206-001' / 'language' / 'active_language.json.gz'


@dataclass(frozen=True, order=True)
class Offer:
    payer: tuple
    third: int
    row: tuple


@dataclass(frozen=True)
class Trace:
    rows: tuple = (SEED,)
    steps: tuple = ()
    d: int | None = None
    e: int | None = None
    first: str = ''

    def write(self, offer):
        d, e, first = self.d, self.e, self.first
        if offer.third == FRESH:
            if offer.payer == AC and d is None:
                d, first = max(offer.row), first or 'ACD'
            if offer.payer == BC and e is None:
                e, first = max(offer.row), first or 'BCE'
        return Trace(tuple(sorted((*self.rows, offer.row))), (*self.steps, offer), d, e, first)


@cache
def bits(n):
    return tuple(sum(1 << w for w in range(1 << n) if w & (1 << i)) for i in range(n))


@cache
def models(rows):
    columns = bits(max(max(row) for row in rows) + 1)
    full = (1 << (1 << len(columns))) - 1
    allowed = full
    for i, j, k in rows:
        a, b, c = columns[i], columns[j], columns[k]
        allowed &= (a | b | c) & (full ^ (a & b & c))
    return allowed, columns


def words(allowed, columns, names):
    def extends(word):
        witness = allowed
        for bit, name in zip(word, names, strict=True):
            witness &= columns[name] if bit else ~columns[name]
        return bool(witness)
    return tuple(word for word in product((0, 1), repeat=len(names)) if extends(word))


@cache
def whole_gate(rows):
    owners = pairing(rows)
    n = max(max(row) for row in rows) + 1
    if any(len(owners[p]) > 2 for p in owners) or n - len(owners) + len(rows) != 1:
        return False
    links = [defaultdict(set) for _ in range(n)]
    for row in rows:
        for name in row:
            a, b = set(row) - {name}
            links[name][a].add(b)
            links[name][b].add(a)
    for link in links:
        if not link:
            return False
        degree = Counter(map(len, link.values()))
        count = sum(map(len, link.values())) // 2
        if set(degree) - {1, 2} or degree[1] not in (0, 2) or count > 6 or (degree[1] == 0) != (count == 6):
            return False
        visited = {next(iter(link))}
        pending = list(visited)
        while pending:
            new = link[pending.pop()] - visited
            visited.update(new)
            pending.extend(new)
        if visited != link.keys():
            return False
    allowed, columns = models(rows)
    if not allowed:
        return False
    for triple in combinations(range(n), 3):
        expected = 6 if triple in rows else 8
        if len(words(allowed, columns, triple)) != expected:
            return False
    return True


@cache
def local(rows, payer, radius):
    seen = set(payer)
    for _ in range(radius):
        next_seen = {v for row in rows if seen.intersection(row) for v in row}
        if next_seen == seen:
            break
        seen = next_seen
    return tuple(row for row in rows if set(row) <= seen)


@cache
def held(rows):
    return tuple(sorted(p for p, owners in pairing(rows).items() if len(owners) == 1))


def intrinsic_third(rows, payer, boundary):
    counts = Counter(v for row in rows for v in row)
    closings = set()
    for name in payer:
        if counts[name] == 5:
            (other_end,) = {v for pair in boundary if name in pair for v in pair} - set(payer)
            closings.add(other_end)
    if not closings:
        return FRESH
    (third,) = closings
    return third


def active_reader():
    with gzip.open(DICTIONARY, 'rt') as source:
        full = json.load(source)['allowed_third_images']
    assert len(full) == 461
    positive = {bytes.fromhex(key): choices for key, choices in full.items() if (len(key) - 4) // 12 <= LIMIT}
    assert len(positive) == 9

    @cache
    def menu(rows):
        result = set()
        boundary = held(rows)
        for payer in boundary:
            assert local(rows, payer, 10) == rows
            view = canonicalize(rows, payer)
            for image in positive.get(view.key, ()):
                thirds = {FRESH} if image == FRESH else {v for mapping in view.maps for v in mapping if mapping[v] == image}
                assert thirds == {intrinsic_third(rows, payer, boundary)}
                for third in thirds:
                    newest = max(max(row) for row in rows) + 1
                    row = tuple(sorted((*payer, newest if third == FRESH else third)))
                    if len(set(row)) == 3 and row not in rows and whole_gate(tuple(sorted((*rows, row)))):
                        result.add(Offer(payer, third, row))
        return tuple(sorted(result))

    return menu


@dataclass(frozen=True)
class Pulse:
    fresh: int
    old: int
    newborn: int
    common_pair: tuple
    names: frozenset
    strict: bool


@cache
def pulses(steps):
    events = []
    for old, follow in enumerate(steps):
        if follow.third == FRESH:
            continue
        for fresh, source in enumerate(steps[:old]):
            if source.third != FRESH:
                continue
            newborn = max(source.row)
            shared = tuple(sorted(set(source.row).intersection(follow.row)))
            if newborn in follow.row and len(shared) == 2:
                # A legal cap of two ensures this pair remains singly held until the reuse.
                assert sum(set(shared) <= set(born.row) for born in steps[:old]) == 1
                events.append(Pulse(fresh, old, newborn, shared, frozenset((*source.row, *follow.row)),
                                    follow.third == newborn))
    return tuple(events)


def longest(events):
    chains = []
    for pulse in events:
        previous = (path for path in chains if path[-1].old < pulse.fresh and path[-1].names & pulse.names)
        chains.append((*max(previous, key=len, default=()), pulse))
    return max(chains, key=len, default=())


@cache
def motifs(steps):
    events = pulses(steps)
    immediate = tuple(p for p in events if p.old == p.fresh + 1)
    delayed = tuple(p for p in events if p.old > p.fresh + 1)
    return {'immediate': longest(immediate), 'strict_immediate': longest(p for p in immediate if p.strict),
            'delayed': longest(delayed), 'strict_delayed': longest(p for p in delayed if p.strict),
            'any_spacing': longest(events), 'strict_any_spacing': longest(p for p in events if p.strict)}


def naming(trace):
    names = dict(enumerate('ABC'))
    if trace.d is not None:
        names[trace.d] = 'D'
    if trace.e is not None:
        names[trace.e] = 'E'
    extras = (v for v in range(max(max(row) for row in trace.rows) + 1) if v not in names)
    names.update((v, chr(ord('F') + j)) for j, v in enumerate(extras))
    return names


def show(group, names):
    return ''.join(sorted(names[v] for v in group))


def physical_menu(trace, menu):
    n = naming(trace)
    return [[show(p.payer, n), '+' if p.third == FRESH else n[p.third]] for p in menu(trace.rows)]


def chain_card(trace, sequence):
    names = naming(trace)
    return [{'fresh_stage': p.fresh + 2, 'old_stage': p.old + 2, 'shared_pair': show(p.common_pair, names),
             'fresh_payer': show(trace.steps[p.fresh].payer, names), 'old_payer': show(trace.steps[p.old].payer, names),
             'strict': p.strict, 'newborn': names[p.newborn]} for p in sequence]


def detail(trace, menu):
    names = naming(trace)
    sites = candidates(trace)
    return {'first_core': trace.first, 'rows': sorted(show(row, names) for row in trace.rows),
            'chronology': [[show(p.payer, names), '+' if p.third == FRESH else names[p.third], show(p.row, names)]
                           for p in trace.steps], 'complete_menu': physical_menu(trace, menu),
            'AD_BE_singly_held': [p in held(trace.rows) for p in sites] if sites is not None else None}


def candidates(trace):
    if trace.d is None or trace.e is None:
        return None
    return (0, trace.d), (1, trace.e)


def counts_at(rows, payer, radius):
    view = local(rows, payer, radius)
    count = Counter(v for row in view for v in row)
    a, b = payer
    (owning,) = (row for row in view if {a, b} <= set(row))
    (third,) = set(owning) - {a, b}
    result = (*sorted((count[a], count[b])), count[third])
    if radius >= 2:
        complete = Counter(v for row in rows for v in row)
        assert result == (*sorted((complete[a], complete[b])), complete[third])
    return result


@cache
def receiver_projection(rows, d, e):
    own = (0, 1, 2, d, e)
    allowed, columns = models(rows)
    physical = tuple(sorted(''.join(sorted('ABCDE'[own.index(v)] for v in row)) for row in rows if set(row) <= set(own)))
    binary = tuple(''.join(map(str, word)) for word in words(allowed, columns, own))
    return physical, binary


@cache
def anchored(rows, d, e):
    labels, connected = flag_labels(rows, pairing(rows), (0, 1), rows.index(SEED))
    assert connected and tuple(labels[i] for i in SEED) == SEED
    return tuple(sorted(tuple(sorted(labels[v] for v in row)) for row in rows)), labels[d], labels[e]


def receiver(trace, menu):
    sites = candidates(trace)
    if sites is None or not set(sites) <= set(held(trace.rows)):
        return None
    live = tuple(any(p.payer == site for p in menu(trace.rows)) for site in sites)
    small = tuple(counts_at(trace.rows, site, 2) for site in sites)
    full = tuple(canonicalize(trace.rows, site).key.hex() for site in sites)
    depth = {label: len(chain) for label, chain in motifs(trace.steps).items()}
    depth['fresh_releases'] = sum(offer.third == FRESH for offer in trace.steps)
    return live, small, full, depth, receiver_projection(trace.rows, trace.d, trace.e)


def display_receiver(trace, read, menu):
    live, small, exact, depth, own = read
    names = naming(trace)
    pair_views = [local(trace.rows, p, 2) for p in candidates(trace)]
    return {**detail(trace, menu), 'held_pairs': sorted(show(pair, names) for pair in held(trace.rows)),
            'AD_BE_allowed': live, 'AD_BE_two_step_counts': small, 'completed_linked_depths': depth,
            'AD_BE_two_step_rosters': [[show(row, names) for row in view] for view in pair_views],
            'AD_BE_radius_ten_keys': exact,
            'receiver_ABCDE_induced_rows': own[0], 'receiver_ABCDE_allowed_words': own[1]}


def comparison_card(left, lread, right, rread, menu):
    common = 0
    for a, b in zip(left.steps, right.steps, strict=True):
        if a != b:
            break
        common += 1
    assert common < len(left.steps)
    shared = Trace()
    for offer in left.steps[:common]:
        shared = shared.write(offer)
    offered = menu(shared.rows)
    next_steps = left.steps[common], right.steps[common]
    assert all(offer in offered for offer in next_steps)
    return {'shared_legal_prefix': detail(shared, menu),
            'next_distinct_legal_offers_by_physical_id': [[p.payer, p.third, p.row] for p in next_steps],
            'equal_size_receivers': [display_receiver(t, r, menu) for t, r in ((left, lread), (right, rread))]}


def walk_named(menu, sequence):
    trace = Trace()
    letters = dict(zip('ABC', SEED, strict=True))
    for payer, row in sequence:
        (new,) = set(row) - set(payer)
        paid = tuple(sorted(letters[v] for v in payer))
        third = letters.get(new, FRESH)
        (offer,) = (p for p in menu(trace.rows) if (p.payer, p.third) == (paid, third))
        if third == FRESH:
            letters[new] = max(offer.row)
        assert {letters[v] for v in row} == set(offer.row)
        trace = trace.write(offer)
    return trace


def named(menu):
    steps = (('AC', 'ACD'), ('AB', 'ABF'), ('BF', 'BFG'), ('BC', 'BCE'), ('BE', 'BEH'))
    reverse = str.maketrans('ABDE', 'BAED')

    def mirror(value):
        return ''.join(sorted(value.translate(reverse)))

    cases = {}
    for tag, translate in (('forward', lambda x: x), ('reverse', mirror)):
        convert = lambda seq: [(translate(p), translate(row)) for p, row in seq]
        five = walk_named(menu, convert(steps[:4]))
        six = walk_named(menu, convert(steps))
        strict = walk_named(menu, convert((*steps, ('BG', 'BGH'))))
        broad = walk_named(menu, convert((*steps, ('BH', 'BGH'))))
        assert strict.rows == broad.rows
        assert [len(motifs(t.steps)['immediate']) for t in (five, six, strict, broad)] == [0, 0, 1, 1]
        assert [len(motifs(t.steps)['strict_immediate']) for t in (strict, broad)] == [1, 0]
        assert receiver(five, menu) is not None and receiver(six, menu) is receiver(strict, menu) is None
        payer, foil = (tuple(sorted({v: k for k, v in naming(five).items()}[c] for c in translate(name)))
                        for name in ('BE', 'BG'))
        looks_same = [canonicalize(local(five.rows, p, radius), p).key for radius in (1, 2) for p in (payer, foil)]
        assert looks_same[0] == looks_same[1] and looks_same[2] != looks_same[3]
        local_counts = {show(p, naming(five)): counts_at(five.rows, p, 2) for p in held(five.rows)}
        assert [name for name, count in local_counts.items() if count == (1, 4, 3)] == [translate('BE')]
        cases[tag] = {'five': display_receiver(five, receiver(five, menu), menu), 'six': detail(six, menu),
                      'seven_strict': detail(strict, menu), 'seven_broad': detail(broad, menu),
                      'strict_reuse': chain_card(strict, motifs(strict.steps)['strict_immediate']),
                      'broad_reuse': chain_card(broad, motifs(broad.steps)['immediate']),
                      'same_final_rows': True, 'radius_one_collision_separated_at_two': True,
                      'two_step_counts_all_five_knot_held_pairs': local_counts}
    plain = (('AC', 'ACD'), ('BC', 'BCE'))
    direct, swapped = (walk_named(menu, seq) for seq in (plain, plain[::-1]))
    assert anchored(direct.rows, direct.d, direct.e) == anchored(swapped.rows, swapped.d, swapped.e)
    cases['unmarked_consecutive_core'] = [display_receiver(t, receiver(t, menu), menu) for t in (direct, swapped)]
    return cases


def run(menu):
    layer = [Trace()]
    stages = []
    witness = {}
    literal_menus = {}
    comparisons = Counter()
    other_comparisons = defaultdict(Counter)
    receiver_labels = {label: defaultdict(set) for label in ('exact', 'two_step', 'own')}
    strict_receiver_labels = {label: defaultdict(set) for label in receiver_labels}
    for age in range(1, LIMIT + 1):
        both = []
        depth_histogram = defaultdict(Counter)
        anchored_orders = defaultdict(set)
        exact_menu_sizes = Counter()
        raw_reuse = defaultdict(Counter)
        smaller_reader = Counter()
        for trace in layer:
            offers = menu(trace.rows)
            literal_menus.setdefault(trace.rows, [[p.payer, p.third, p.row] for p in offers])
            exact_menu_sizes[len(offers)] += 1
            actual = {offer.payer for offer in offers}
            eligible = set(held(trace.rows))
            indicated = {payer for payer in eligible if counts_at(trace.rows, payer, 2) == (1, 4, 3)}
            smaller_reader['whole_menu_match'] += actual == indicated
            smaller_reader['active_pairs_with_count_pattern'] += len(actual & indicated)
            smaller_reader['idle_pairs_with_count_pattern'] += len(indicated - actual)
            for payer in set(candidates(trace) or ()) & eligible:
                smaller_reader['named_pairs_physically_held'] += 1
                smaller_reader['named_payers_with_count_pattern'] += payer in indicated
                smaller_reader['named_payers_admitted'] += payer in actual
            patterns = motifs(trace.steps)
            raw = pulses(trace.steps)
            raw_reuse['immediate_source_followup_matches'][sum(p.old == p.fresh + 1 for p in raw)] += 1
            raw_reuse['delayed_source_followup_matches'][sum(p.old > p.fresh + 1 for p in raw)] += 1
            raw_reuse['distinct_old_writes_matching_any_pulse'][len({p.old for p in raw})] += 1
            raw_reuse['paid_old_writes'][sum(p.third != FRESH for p in trace.steps)] += 1
            for label, chain in patterns.items():
                depth_histogram[label][len(chain)] += 1
                if len(chain) >= 2 and label not in witness:
                    witness[label] = {**detail(trace, menu), 'linked_chain': chain_card(trace, chain)}
            if candidates(trace) is not None:
                anchored_orders[anchored(trace.rows, trace.d, trace.e)].add(trace.first)
            read = receiver(trace, menu)
            if read is None:
                continue
            both.append((trace, read))
            for kind, representation in zip(('exact', 'two_step', 'own'), (read[2], read[1], read[4]), strict=True):
                receiver_labels[kind][representation].add(read[3]['immediate'])
                strict_receiver_labels[kind][representation].add(read[3]['strict_immediate'])

        both_by_order_support = Counter()
        protected_read_paths = 0
        protected_read_rosters = set()
        for trace, read in both:
            anchor = anchored(trace.rows, trace.d, trace.e)
            order_count = len(anchored_orders[anchor])
            both_by_order_support[order_count] += 1
            indicated = (True, False) if trace.first == 'BCE' else (False, True)
            if order_count == 1 and read[0] == indicated and len(menu(trace.rows)) == 1:
                protected_read_paths += 1
                protected_read_rosters.add(anchor)

        for (left, lread), (right, rread) in combinations(both, 2):
            relationship = 'same_core_order' if left.first == right.first else 'reverse_core_order'
            choices_changed = lread[0] != rread[0]
            for kind in ('strict_immediate', 'delayed', 'strict_delayed', 'any_spacing', 'strict_any_spacing', 'fresh_releases'):
                if lread[3][kind] == rread[3][kind]:
                    continue
                other_comparisons[kind]['changed_count_' + relationship] += 1
                if choices_changed:
                    other_comparisons[kind]['changed_count_and_choice_' + relationship] += 1
                if lread[2] == rread[2]:
                    name = 'same_exact_views_different_' + kind
                    other_comparisons[kind]['changed_count_same_exact_views_' + relationship] += 1
                    if name not in witness:
                        witness[name] = comparison_card(left, lread, right, rread, menu)
            if lread[3]['fresh_releases'] == rread[3]['fresh_releases'] and choices_changed:
                other_comparisons['fresh_releases']['same_count_changed_choice_' + relationship] += 1
            if lread[3]['immediate'] == rread[3]['immediate']:
                if choices_changed:
                    name = 'equal_pulse_depth_changes_choice_' + relationship
                    comparisons[name] += 1
                    if name not in witness:
                        witness[name] = comparison_card(left, lread, right, rread, menu)
                if relationship == 'reverse_core_order' and lread[0] == rread[0][::-1] and lread[0] != rread[0]:
                    comparisons['equal_pulse_count_reverses_choice'] += 1
                    if 'equal_pulse_count_reverses_choice' not in witness:
                        witness['equal_pulse_count_reverses_choice'] = comparison_card(left, lread, right, rread, menu)
                continue
            comparisons['different_immediate_depth_' + relationship] += 1
            if lread[0] != rread[0]:
                comparisons['different_immediate_depth_changes_choice_' + relationship] += 1
            for code, test in (('different_immediate_depth', True), ('different_immediate_depth_changes_choice', choices_changed)):
                if test and (name := f'{code}_{relationship}') not in witness:
                    witness[name] = comparison_card(left, lread, right, rread, menu)

        stages.append({'written_knots': age, 'paid_paths': len(layer), 'physical_rosters': len({t.rows for t in layer}),
                       'both_candidates_live': len(both), 'complete_core_paths': sum(candidates(t) is not None for t in layer),
                       'anchored_rosters_by_core_order_count': dict(Counter(map(len, anchored_orders.values()))),
                       'both_live_paths_by_core_orders_reaching_the_roster': both_by_order_support,
                       'protected_named_read_paths': protected_read_paths, 'protected_named_read_rosters': len(protected_read_rosters),
                       'two_step_reader_counts_over_paths': smaller_reader,
                       'menus_by_size_per_path': dict(exact_menu_sizes), 'linked_depth_per_path': depth_histogram,
                       'raw_reuse_counts_per_path': raw_reuse,
                       'both_live_immediate_depths': dict(Counter(r[3]['immediate'] for _, r in both)),
                       'both_live_strict_depths': dict(Counter(r[3]['strict_immediate'] for _, r in both)),
                       'both_live_delayed_depths': dict(Counter(r[3]['delayed'] for _, r in both)),
                       'both_live_by_core_order_and_exact_choice': [list(record) for record in sorted(Counter(
                           (trace.first, read[3]['immediate'], read[0], read[1]) for trace, read in both).items())]})
        if age < LIMIT:
            layer = [trace.write(offer) for trace in layer for offer in menu(trace.rows)]

    def signature_histograms(labels):
        return {name: {str(counts): amount for counts, amount in Counter(tuple(sorted(counts)) for counts in variants.values()).items()}
                for name, variants in labels.items()}

    return {'stages': stages, 'matched_equal_size_pairs': comparisons, 'comparison_controls': other_comparisons,
            'witnesses': witness, 'receiver_signatures_by_immediate_linked_depth_set': signature_histograms(receiver_labels),
            'receiver_signatures_by_strict_immediate_linked_depth_set': signature_histograms(strict_receiver_labels),
            'literal_menu_by_roster': [[rows, offers] for rows, offers in sorted(literal_menus.items())]}


def check_against_b(stages):
    prior = HERE.parent / 'GROWN-ORDER-20261206-001B' / 'result.json'
    earlier = json.loads(prior.read_text())['allow_extras_before_both_core_writes']['stages']
    for new, old in zip(stages[1:], earlier, strict=True):
        assert new['written_knots'] == old['written_knots']
        assert new['paid_paths'] == sum(old['labelled_paths_per_selected_order'].values())
        assert new['complete_core_paths'] == sum(old['paths_with_both_core_writes_per_order'].values())
        assert dict(old['menu_sizes_over_all_paths']) == new['menus_by_size_per_path']
        assert old['distinct_five_name_fixed_completed_rosters'] == sum(new['anchored_rosters_by_core_order_count'].values())
    return len(earlier)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    start = perf_counter()
    menu = active_reader()
    probes = named(menu)
    if args.pilot:
        print(json.dumps({'known_controls': sorted(probes), 'wall_seconds': round(perf_counter() - start, 4)}))
        return
    report = run(menu)
    result = {'horizon': LIMIT, 'named_controls': probes, 'stage_denominators_and_menu_sizes_matched_to_B': check_against_b(report['stages']),
              'active_dictionary_sha256': sha256(DICTIONARY.read_bytes()).hexdigest(), **report,
              'scope': 'All legal paid paths through nine knots under the full positive dictionary. Named receiving pairs '
                       'are compared only while both remain singly held. The separate receiver test keeps only ABCDE.'}
    (HERE / 'small_clock.json').write_text(json.dumps(result, separators=(',', ':'), sort_keys=True) + '\n')
    print(json.dumps({'paid_paths_at_nine': report['stages'][-1]['paid_paths'],
                      'matched_equal_size_pairs': report['matched_equal_size_pairs'],
                      'wall_seconds': round(perf_counter() - start, 4)}))


if __name__ == '__main__':
    main()
