"""Read the issued physical ledger and verify its exact probability transport."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
import json
from pathlib import Path

from census import FINAL_AGE, HERE, SEED, SOURCE_AGE, canonical, digest, read


def sum_mass(weights, picked):
    return sum((weights[i] for i in picked), Fraction(0))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--census', type=Path, default=HERE / 'census.json.gz')
    parser.add_argument('--out', type=Path, default=HERE / 'reconciliation.json')
    args = parser.parse_args()
    summary = args.census
    receipt = read(summary)
    assert receipt['stop'] == 'all_eight_completed'
    data = summary.parent / receipt['literal_ledger']
    assert digest(data) == receipt['literal_ledger_sha256']
    levels = defaultdict(dict)
    with gzip.open(data, 'rt', encoding='ascii') as file:
        for row in map(json.loads, file):
            age, identifier = row['age'], row['id']
            assert row['scanned_layer_complete'] and identifier not in levels[age]
            levels[age][identifier] = row
    catalogues = {age: {identifier: canonical(tuple(map(tuple, row['physical_roster'])))
                        for identifier, row in level.items()}
                  for age, level in levels.items()}
    assert levels[1][0]['physical_roster'] == [list(SEED)]
    whole_weight = Counter({0: Fraction(1)})
    source_weights = {}
    transitions, openings, paid_from_15 = 0, 0, 0
    armed = []
    for expected in receipt['complete_ledger']:
        age = expected['written_knots']
        current = levels[age]
        following = levels.get(age + 1, {})
        assert current.keys() == whole_weight.keys()
        active = [identifier for identifier, row in current.items() if row['payments']]
        assert len(current) == expected['arrived_classes']
        assert len(active) == expected['live_classes']
        assert len(current) - len(active) == expected['terminal_classes']
        incoming = sum_mass(whole_weight, current)
        live = sum_mass(whole_weight, active)
        dead = incoming - live
        p = expected['probabilities']
        assert str(incoming) == p['incoming_unconditional']
        assert str(dead) == p['new_dead_unconditional']
        assert str(live) == p['surviving_unconditional']
        if age == SOURCE_AGE:
            source_weights = {identifier: Counter({identifier: whole_weight[identifier]}) for identifier in active}
        if age >= SOURCE_AGE:
            share = {origin: sum_mass(flow, active) for origin, flow in source_weights.items()}
            assert sum(share.values(), Fraction(0)) == live
            armed.append({'written_knots': age, 'seed_mass_by_live_source_at_15':
                          {origin: str(mass) for origin, mass in share.items()}})

        out = Counter()
        source_next = {origin: Counter() for origin in source_weights}
        for identifier, cell in current.items():
            assert str(whole_weight[identifier]) == cell['incoming_unconditional']
            rows = tuple(map(tuple, cell['physical_roster']))
            counts = Counter(v for row in rows for v in row)
            offers = cell['payments']
            actions = {(tuple(item['payer']), item['third']) for item in offers}
            assert len(actions) == len(offers) == cell['payment_count']
            assert len({tuple(item['knot']) for item in offers}) == cell['written_choice_count']
            if age > 1:
                parent, payer, third, born = cell['first_paid_predecessor']
                old = levels[age - 1][parent]
                assert any((a['payer'], a['third'], a['knot'], a['next_class']) ==
                           (payer, third, born, identifier) for a in old['payments'])
                actual_parent = tuple(map(tuple, old['physical_roster']))
                assert tuple(sorted((*actual_parent, tuple(born)))) == rows
                openings += 1
            for act in offers:
                payer, third, knot = tuple(act['payer']), act['third'], tuple(act['knot'])
                assert sum(set(payer) <= set(row) for row in rows) == 1
                assert knot == tuple(sorted((*payer, len(counts) if third == -1 else third)))
                assert knot not in rows and len(set(knot)) == 3
                if act['kind'] == 'three_three_fresh':
                    assert third == -1 and all(counts[v] == 3 for v in payer)
                elif act['kind'] == 'inherited_fresh':
                    assert third == -1
                else:
                    assert act['kind'] == 'inherited_old' and third in counts
                portion = whole_weight[identifier] / len(offers)
                assert str(portion) == act['outgoing_unconditional_mass']
                if age >= SOURCE_AGE:
                    paid_from_15 += 1
                if age == FINAL_AGE:
                    assert 'next_class' not in act
                    continue
                child = act['next_class']
                after = tuple(sorted((*rows, knot)))
                assert canonical(after) == catalogues[age + 1][child]
                transitions += 1
                out[child] += portion
                for origin, flow in source_weights.items():
                    source_next[origin][child] += flow.get(identifier, Fraction(0)) / len(offers)
        if age < FINAL_AGE:
            assert out.keys() == following.keys()
            assert sum(out.values(), Fraction(0)) == live
            whole_weight, source_weights = out, source_next

    assert transitions == receipt['physical_transition_incidences_accounted']
    assert openings == receipt['number_fully_classified_parents'] - 1
    verdict = {'census_sha256': digest(summary), 'ledger_sha256': digest(data),
               'physical_payments_reconciled_between_layers': transitions,
               'first_legal_predecessors_reconciled': openings,
               'physical_slots_at_15_through_23_including_last_menu': paid_from_15,
               'conditional_source_decomposition_at_every_size': armed}
    out = args.out
    out.write_text(json.dumps(verdict, indent=2) + '\n', encoding='ascii')
    print(out, digest(out), 'final classes by source', armed[-1])


if __name__ == '__main__':
    main()
