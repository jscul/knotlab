"""Complete reachable fronts and ordinary uniform draws on physical payments."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from time import perf_counter

from native import CHANGED, HERE, LANGUAGE, SEED, NativeLaw, Roster, digest, gate, raw_action, read, row_hash, whole_key


SOURCE = CHANGED / 'controls.json.gz'
START_NAMES = ('ABC', 'BE78', 'AD78', 'top280', 'right284')
DOMAIN = 'RANDOM-ORDER-WEAVE-20261206-001A'


@dataclass(frozen=True, slots=True)
class Start:
    name: str
    rows: tuple
    paid_opening: tuple


def starts():
    controls = read(SOURCE)
    reference = controls['source_control']
    result = {'ABC': Start('ABC', (SEED,), ())}
    for name, panel in zip(START_NAMES[1:], controls['old_endpoints'], strict=True):
        opening = tuple(reference[:len(panel['common_knots']) - 1] + panel['history'])
        rows = rows_after(opening)
        assert row_hash(rows) == panel['rows_sha256']
        result[name] = Start(name, rows, opening)
    opening = tuple(reference[:64])
    assert len(opening) == 64
    result['reference65'] = Start('reference65', rows_after(opening), opening)
    return result


def rows_after(actions):
    return tuple(sorted((SEED, *(tuple(row_of(action)) for action in actions))))


def row_of(action):
    return action['knot'] if 'knot' in action else action['written_knot']


def save(path, result):
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.name + '.partial')
    blob = json.dumps(result, separators=(',', ':'), sort_keys=True).encode('ascii')
    partial.write_bytes(gzip.compress(blob, mtime=0))
    partial.replace(path)


def rational(number):
    return [number.numerator, number.denominator]


def transport_action(offers, raw):
    chosen, = [action for action in offers if action.knot == tuple(row_of(raw))
               and action.payer == tuple(raw['payer']) and action.third == raw['third']]
    return chosen


def audit_write(board, menu, offer, ordinal):
    after = board.child(offer.knot)
    assert menu.offers[ordinal] == offer
    related = [a for a in menu.offers if a.knot == offer.knot]
    different_knot_count = len({a.knot for a in menu.offers})
    outcome = gate(Roster(after))
    return after, raw_action(offer) | {
        'number_of_knot_written': board.m + 1,
        'menu_size': len(menu.offers), 'distinct_literal_writes': different_knot_count,
        'same_write_alternative_payers': [a.payer for a in related],
        'action_index': ordinal, 'menu_counts': menu.summary,
        'after_gate': outcome, 'after_roster_sha256': row_hash(after),
    }


def replay(physical_rows, law, path):
    exact, literal, row_uniform = Fraction(1), Fraction(1), Fraction(1)
    history = []
    for raw in path:
        board = Roster(physical_rows)
        menu = law.menu(board)
        action = transport_action(menu.offers, raw)
        physical_rows, evidence = audit_write(board, menu, action, menu.offers.index(action))
        exact /= evidence['menu_size']
        literal *= Fraction(len(evidence['same_write_alternative_payers']), evidence['menu_size'])
        row_uniform /= evidence['distinct_literal_writes']
        history.append(evidence)
    return physical_rows, history, {
        'exact_payer_third_sequence_under_action_uniform': rational(exact),
        'literal_write_sequence_under_action_uniform': rational(literal),
        'literal_write_sequence_under_row_uniform': rational(row_uniform),
    }


def certify_terminal(physical_rows, law):
    board = Roster(physical_rows)
    menu = law.menu(board, details=True)
    assert not menu.offers and len(menu.details) == len(board.boundary)
    profile = gate(board)
    return {'roster': physical_rows, 'sha256': row_hash(physical_rows),
            'all_payer_readings': menu.details, 'menu_counts': menu.summary, 'whole_gate': profile,
            'unfinished': profile['closed_at_six'] < board.n}


def opening_receipt(start, law):
    final, history, weighting = replay((SEED,), law, start.paid_opening)
    assert final == start.rows
    return {'starting_labels': start.name, 'stage_size': len(final), 'physical_prefix': history,
            'starting_roster_sha256': row_hash(final), 'reference_path_probabilities_from_ABC': weighting}


def witness(start, law, actions, final_rows):
    reached, trace, conditionally = replay(start.rows, law, actions)
    assert reached == final_rows
    assert conditionally['exact_payer_third_sequence_under_action_uniform'][0] == 1
    prefix = opening_receipt(start, law)
    unconditional = Fraction(*prefix['reference_path_probabilities_from_ABC'][
        'exact_payer_third_sequence_under_action_uniform'
    ]) * Fraction(*conditionally['exact_payer_third_sequence_under_action_uniform'])
    return {'conditioned_start': prefix, 'paid_tail': trace, 'conditional_payer_probabilities': conditionally,
            'full_payer_path_probability_from_ABC': rational(unconditional),
            'terminal': certify_terminal(reached, law)}


@dataclass(slots=True)
class Node:
    rows: tuple
    parent: 'Node | None' = None
    incoming: object = None

    def path(self):
        result = []
        stage = self
        while stage.parent is not None:
            result.append(raw_action(stage.incoming))
            stage = stage.parent
        return list(reversed(result))


@dataclass(frozen=True, slots=True)
class Budget:
    layers: int
    unique_per_layer: int
    parents: int
    edges: int


def budget_for(start, end=64):
    if start.name == 'ABC':
        return Budget(end, 24576, 150000, 750000)
    if len(start.rows) == 78:
        return Budget(end, 4096, 16000, 120000)
    return Budget(end, 2048, 4000, 60000)


def class_set_hash(frontier):
    hh = sha256()
    for key in sorted(frontier):
        hh.update(len(key).to_bytes(4, 'big'))
        hh.update(key)
    return hh.hexdigest()


def first_alias(board, menu):
    grouped = {}
    for action in menu.offers:
        grouped.setdefault(action.knot, []).append(action)
    for raw, actions in grouped.items():
        if len(actions) > 1:
            return {'roster': board.rows, 'total_paid_actions': len(menu.offers),
                    'total_distinct_writes': len(grouped), 'same_written_knot': raw,
                    'payers_for_same_knot': [raw_action(a) for a in actions],
                    'one_specific_payer_mass': rational(Fraction(1, len(menu.offers))),
                    'same_write_total_mass': rational(Fraction(len(actions), len(menu.offers))),
                    'row_uniform_mass': rational(Fraction(1, len(grouped)))}
    return None


def next_frontier(plans, budget, used_edges):
    children = {}
    finish_reason = None
    total_entering = Fraction(0)
    allowed_actions = sum(len(offers) for _, _, offers in plans)
    for parent, mass, offers in plans:
        generated = Counter()
        share = mass / len(offers)
        for offer in offers:
            if used_edges >= budget.edges:
                finish_reason = 'tested_action_cap'
                break
            raw = tuple(sorted((*parent.rows, offer.knot)))
            child = Roster(raw)
            key = whole_key(child)
            if key not in children:
                if len(children) >= budget.unique_per_layer:
                    finish_reason = 'retained_class_cap'
                    break
                children[key] = [Node(raw, parent, offer), Fraction(0)]
            generated[key] += 1
            used_edges += 1
        # One edge per literal payer/third before any coalescence.
        for key, multiplicity in generated.items():
            paid_mass = share * multiplicity
            children[key][1] += paid_mass
            total_entering += paid_mass
        if finish_reason:
            break
    return children, used_edges, finish_reason, total_entering, allowed_actions


def breadth_first(start, law, budget):
    begin = perf_counter()
    first = Node(start.rows)
    frontier = {whole_key(Roster(first.rows)): [first, Fraction(1)]}
    parents_seen = 0
    edges_seen = 0
    tables = []
    first_alias_control = None
    terminal_witness = None
    last_complete = -1
    live_at_64 = None
    for level in range(budget.layers + 1):
        age = len(start.rows) + level
        plans = []
        terminal_mass = Fraction(0)
        raw_histogram = Counter()
        knot_histogram = Counter()
        distinct_no_more_births = 0
        stop_node = None
        first_representative_with_action = None
        observed_parents = 0
        for node, weight in frontier.values():
            if parents_seen >= budget.parents:
                break
            parents_seen += 1
            observed_parents += 1
            board = Roster(node.rows)
            menu = law.menu(board)
            count = len(menu.offers)
            raw_histogram[count] += 1
            written_counts = {item.knot for item in menu.offers}
            knot_histogram[len(written_counts)] += 1
            if first_alias_control is None and len(written_counts) != count:
                first_alias_control = first_alias(board, menu) | {'paid_path_from_conditioned_start': node.path()}
            if not count:
                distinct_no_more_births += 1
                terminal_mass += weight
                if stop_node is None:
                    stop_node = node
                continue
            if first_representative_with_action is None:
                first_representative_with_action = node
            plans.append((node, weight, menu.offers))
        all_seen = observed_parents == len(frontier)
        if all_seen:
            last_complete = level
        if level == 64 and first_representative_with_action is not None:
            live_at_64 = first_representative_with_action.path()
        tables.append({
            'additional_births': level, 'written_knots': age, 'complete_arrived_classes': len(frontier),
            'exact_key_manifest_sha256': class_set_hash(frontier),
            'fully_scanned': all_seen, 'total_scanned': observed_parents,
            'payer_action_count_histogram': sorted(raw_histogram.items()),
            'literal_write_count_histogram': sorted(knot_histogram.items()),
            'observed_terminal_classes': distinct_no_more_births,
            'terminal_probability' if all_seen else 'terminal_probability_lower_bound': rational(terminal_mass),
            'total_entering_probability': rational(sum((value[1] for value in frontier.values()), Fraction(0))),
        })
        if stop_node is not None:
            finish_reason = 'first_terminal_size'
            terminal_witness = witness(start, law, stop_node.path(), stop_node.rows)
            break
        if not all_seen:
            finish_reason = 'scanned_parent_cap'
            break
        if level == budget.layers:
            finish_reason = 'fixed_depth'
            break
        old_edges_seen = edges_seen
        child, edges_seen, cap, partial_mass, outgoing = next_frontier(plans, budget, edges_seen)
        tables[-1]['outgoing_paid_actions'] = outgoing
        tables[-1]['outgoing_paid_actions_included'] = edges_seen - old_edges_seen
        tables[-1]['known_next_classes'] = len(child)
        tables[-1]['known_next_probability'] = rational(partial_mass)
        if cap:
            finish_reason = cap
            break
        assert partial_mass == 1 and child
        frontier = child
    return {
        'start': start.name, 'start_roster_sha256': row_hash(start.rows), 'start_knots': len(start.rows),
        'budget': {v: getattr(budget, v) for v in ('layers', 'unique_per_layer', 'parents', 'edges')},
        'scanned_parents': parents_seen, 'occupied_action_edges': edges_seen,
        'complete_menus_through_additional_birth': last_complete,
        'stop': finish_reason, 'layers': tables, 'earliest_terminal': terminal_witness,
        'predecessor_layers_complete_if_terminal': terminal_witness is not None,
        'first_alias_control': first_alias_control, 'first_complete_frontier_live_at_64': live_at_64,
        'seconds': perf_counter() - begin,
    }


def seed(start, replicate, *, conditional=False):
    sample = 'conditional-uniform-tail' if conditional else 'uniform-paid-birth'
    phrase = f'{DOMAIN}|{sample}|{start}|{replicate}'
    key = sha256(phrase.encode('ascii')).digest()
    return phrase, key


def draw_tail(start, law, replicate, horizon=384, *, conditional=False):
    started = perf_counter()
    phrase, key = seed(start.name, replicate, conditional=conditional)
    rng = Random(int.from_bytes(key, 'big'))
    rows = start.rows
    tape = []
    product_actions = 1
    product_writes = Fraction(1)
    product_rows_uniform = 1
    checkpoints = {}
    first_alias_control = None
    for moves in range(horizon + 1):
        board = Roster(rows)
        menu = law.menu(board)
        if moves in (64, 65, horizon):
            checkpoints[moves] = {'reached': True, 'has_legal_next': bool(menu.offers),
                                  'roster_sha256': row_hash(rows), 'menu_size': len(menu.offers)}
        if not menu.offers:
            stop = 'terminal'
            terminal = certify_terminal(rows, law)
            break
        if moves == horizon:
            stop = 'fixed_horizon_alive'
            terminal = None
            break
        pick = rng.randrange(len(menu.offers))
        if first_alias_control is None and len({a.knot for a in menu.offers}) < len(menu.offers):
            first_alias_control = first_alias(board, menu) | {'additional_births': moves}
        rows, event = audit_write(board, menu, menu.offers[pick], pick)
        tape.append(event)
        product_actions *= event['menu_size']
        product_writes *= Fraction(len(event['same_write_alternative_payers']), event['menu_size'])
        product_rows_uniform *= event['distinct_literal_writes']
    for number in (64, 65, horizon):
        checkpoints.setdefault(number, {'reached': False, 'has_legal_next': False})
    return {'start': start.name, 'starting_roster_sha256': row_hash(start.rows), 'start_knots': len(start.rows),
            'seed_label': phrase, 'seed_sha256': key.hex(), 'replicate': replicate,
            'conditional': conditional, 'horizon': horizon, 'births_taken': len(tape),
            'stop': stop, 'last_knots': board.m, 'last_roster_sha256': row_hash(rows),
            'last_menu_counts': menu.summary, 'tape': tape,
            'action_path_probability_given_start': [1, product_actions],
            'literal_write_path_probability_given_start': rational(product_writes),
            'row_uniform_literal_path_probability_given_start': [1, product_rows_uniform],
            'checkpoints': checkpoints,
            'first_alias_control': first_alias_control, 'terminal': terminal,
            'seconds': perf_counter() - started}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('kind', choices=('opening', 'bfs', 'tail'))
    parser.add_argument('--start', required=True, choices=(*START_NAMES, 'reference65'))
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--extra', type=int)
    parser.add_argument('--replicate', type=int, default=0)
    args = parser.parse_args()
    case = starts()[args.start]
    law = NativeLaw()
    if args.kind == 'opening':
        result = opening_receipt(case, law)
        summary = (result['stage_size'], result['starting_roster_sha256'])
    elif args.kind == 'bfs':
        result = breadth_first(case, law, budget_for(case, 64 if args.extra is None else args.extra))
        summary = (result['stop'], result['complete_menus_through_additional_birth'],
                   [(row['written_knots'], row['complete_arrived_classes'], row['observed_terminal_classes'])
                    for row in result['layers']])
    else:
        result = draw_tail(case, law, args.replicate, horizon=384 if args.extra is None else args.extra,
                           conditional=args.start == 'reference65')
        summary = (result['stop'], result['last_knots'], result['births_taken'])
    result['input_files'] = {str(path.relative_to(HERE.parents[1])): digest(path) for path in (SOURCE, LANGUAGE)}
    save(args.out, result)
    print(case.name, args.kind, summary, args.out, digest(args.out), 'seconds', result.get('seconds'))


if __name__ == '__main__':
    main()
