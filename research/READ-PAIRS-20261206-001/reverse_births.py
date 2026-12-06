"""Compare two orders of the bootstrap on exactly the same five physical names."""

from itertools import combinations, product
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'research' / 'WEAVE-MEMORY-20261206-001' / 'nine_labels'
sys.path.insert(0, str(SOURCE))
import bootstrap
import replay


def marked_menu(births):
    return sorted(
        (tuple(sorted(birth.payer)), 'fresh' if birth.fresh_label is not None else
         str(next(iter(set(birth.names) - birth.payer))))
        for birth in births
    )


def run_order(order, table):
    seed = frozenset((0, 1, 2))
    physical_third = {(0, 2): 3, (1, 2): 4}
    physical = {i: i for i in seed}
    stored, rows = dict.fromkeys(seed, replay.ORIGIN), {seed}
    chronology = []
    for payer in order:
        offers, incidences, _ = bootstrap.menu(stored, rows, table)
        chosen, = [b for b in offers if b.payer == frozenset(payer)]
        assert chosen.fresh_label is not None
        physical[len(stored)] = physical_third[payer]
        stored, rows, row = bootstrap.write(chosen, stored, rows, incidences)
        chronology.append({'payer': payer, 'legal_new_knot': sorted(physical[x] for x in row)})
    final_rows = {frozenset(physical[x] for x in row) for row in rows}
    final_stored = {physical[x]: s for x,s in stored.items()}
    offers, incidences, _ = bootstrap.menu(final_stored, final_rows, table)
    candidates = sorted(tuple(sorted(p)) for p, owners in incidences.at_pair.items() if len(owners) == 1)
    return {
        'births_after_the_seed': chronology,
        'stored_values_for_comparison_only': final_stored,
        'rows': sorted(sorted(row) for row in final_rows),
        'all_candidate_pairs': candidates,
        'continued_payer_menu': marked_menu(offers),
    }


def main():
    table = replay.head_table()
    pairs = [(0, 2), (1, 2)]
    fwd = run_order(pairs, table)
    rev = run_order(list(reversed(pairs)), table)
    assert fwd['rows'] == rev['rows'] == [[0, 1, 2], [0, 2, 3], [1, 2, 4]]
    assert fwd['all_candidate_pairs'] == rev['all_candidate_pairs']
    assert (1, 4) in fwd['all_candidate_pairs']
    assert fwd['continued_payer_menu'] == [((1, 4), 'fresh')]
    assert rev['continued_payer_menu'] == [((0, 3), 'fresh')]
    rows = fwd['rows']
    assigns = [''.join(word) for word in product('01', repeat=5)
               if all(len({word[i] for i in row}) == 2 for row in rows)]
    assert len(assigns) == 16
    for triple in combinations(range(5), 3):
        proj={''.join(word[i] for i in triple) for word in assigns}
        assert len(proj) == (6 if list(triple) in rows else 8)
    result = dict(
        fixed_initial_names=[0,1,2], fixed_observed_payer=[1,4],
        common_complete_binary_states=assigns,
        chronological_cases=[fwd,rev],
        equality='After the allowed renaming of the two fresh names, both rosters, their binary relations, the initial names individually, and the marked payer agree by the identity on all five names. The first of the two pays at that pair, the other stays silent there.'
    )
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__ == '__main__':
    main()
