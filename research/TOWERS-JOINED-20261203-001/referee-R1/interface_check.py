"""Effects of changing one slot on a group reading. Run --trial before the census."""

import argparse
import json
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
LISTS = ((0, 1, 4, 5, 6), (0, 2, 3, 7, 8))


def upper_laws():
    for p, q in product(range(9), repeat=2):
        if all((y - x) % 3 <= 1 for x, y in zip(divmod(p, 3), divmod(q, 3))):
            yield 1 + p, 10 + p, 19 + q


def stage(order, pattern):
    result = list(upper_laws())
    if pattern == 'unheld':
        return result
    result.extend((p + 1, p + 10, 28) for p in range(9))
    for j, ps in enumerate(LISTS):
        for i, left in enumerate(ps):
            right = ps[(i + 1) % len(ps)]
            def member(p):
                role = ((i + j) % 2) ^ (order >> p & 1)
                return p + 1 + 9 * role
            result.append((member(left), member(right), 28))
    return result


def counterfactual_readings():
    """Only the readings see the toggles. The knots continue to see the actual outputs."""
    clauses = []
    toggles = list(range(29, 56))
    inputs = list(range(56, 83))
    for x, toggle, read in zip(range(1, 28), toggles, inputs):
        clauses.extend([[-x, -toggle, -read], [x, toggle, -read],
                        [-x, toggle, read], [x, -toggle, read]])
    new = inputs[-1]
    level = inputs
    while len(level) > 3:
        parents = []
        for i in range(0, len(level), 3):
            new += 1
            for x, y in combinations(level[i:i+3], 2):
                clauses.extend([[-x, -y, new], [x, y, -new]])
            parents.append(new)
        level = parents
    return clauses, toggles, level


def slot_check(order, pattern='held'):
    clauses, toggles, tops = counterfactual_readings()
    for triple in stage(order, pattern):
        clauses.extend([list(triple), [-v for v in triple]])
    with Solver(bootstrap_with=clauses) as s:
        assert s.solve()   # Both uniform words are equivalent by global complement.
        assert not s.solve(assumptions=tops + [-v for v in toggles])
        def permits_failure(changed):
            return s.solve(assumptions=tops + [v if i == changed else -v for i, v in enumerate(toggles)])
        return [i for i in range(27) if not permits_failure(i)]


def best_order_gate(order):
    """Exact gate for upper distinctions plus the upper held output, in the written order.

    First establish the terminal projections. At a prefix projections only grow,
    so only a still missing final knot might fail to gain its uniform words.
    Complementation supplies the other orientation in both tests.
    """
    knots = stage(order, 'held')
    named = {tuple(sorted(triple)) for triple in knots}
    clauses = []
    enables = list(range(29, 29 + len(knots)))
    for t, e in zip(knots, enables):
        clauses.extend([[-e, *t], [-e, *(-v for v in t)]])
    with Solver(bootstrap_with=clauses) as s:
        if not s.solve(assumptions=enables):
            return False, None
        for a, b, c in combinations(range(1, 29), 3):
            for sb, sc in product((-1, 1), repeat=2):
                observed = s.solve(assumptions=enables + [-a, sb*b, sc*c])
                expected = (a, b, c) not in named or (sb, sc) != (-1, -1)
                if observed != expected:
                    return False, None
        for i in range(36, len(knots)):
            for t in knots[i:]:
                if not s.solve(assumptions=enables[:i] + list(t)):
                    return True, i - 36
    return True, 19


def distinct_but_not_deciding():
    # Two legal assignments, differing at only B[00]. The two upper A/B readings
    # already disagree, so flipping that distinction preserves the bound.
    examples = []
    for ys in ((1, 5), (0, 1, 5)):
        ones = {1 + i for i in (3, 4, 6, 7)} | {10 + i for i in ys} | set(range(19, 29))
        assert all(0 < sum(v in ones for v in t) < 3 for t in stage(0, 'held'))
        examples.append(sorted(v - 1 for v in ones))
    assert set(examples[0]) ^ set(examples[1]) == {9}
    return examples


def first_growth(accepted_pairs, accepted_triples):
    """The next accepted birth at nine separate completed towers, W_one(0.6).

    For two old distinctions from one tower, an old distinction from another
    tower is equivalent at the gate to one fresh distinction.  The other tower
    attaches through that single free distinction.  For three distinct towers
    all triples pass. Two fresh distinctions always pass.
    """
    b = Fraction(3, 5)
    n = 9 * 28
    allowed_three = comb(9, 3)*28**3 + 9*accepted_pairs*(8*28) + 9*accepted_triples
    allowed_two = comb(9, 2)*28**2 + 9*accepted_pairs
    total_mass = ((1-b)**2 + allowed_two * 4*b*(1-b)/n**2 + allowed_three * 6*b**2/n**3)
    joining_mass = comb(9, 3)*6*b**2/n**3
    return {'accepted_new_triples_with_three_old': allowed_three,
            'accepted_old_pairs_with_one_fresh': allowed_two,
            'local_accepted_old_pairs': accepted_pairs, 'local_accepted_old_triples': accepted_triples,
            'accepted_proposal_mass': str(total_mass), 'join_raw': str(joining_mass),
            'join_per_proposal': float(joining_mass), 'join_given_birth': str(joining_mass/total_mass),
            'join_per_birth': float(joining_mass/total_mass), 'pair_weighting_join_per_birth': 0}


def projected_output_words():
    """Each legal word on separate outputs extends by choosing a local tower state per output."""
    choices = {'P6': ((0, 1), (1, 2), (2, 0)), 'S6': ((0, 1), (0, 1), (0, 2))}
    words = {}
    result = {}
    for name, rows in choices.items():
        laws = [(p, 3+p, 6+q) for p in range(3) for q in rows[p]]
        words[name] = {w for w in product((0, 1), repeat=9)
                       if all(len({w[i] for i in t}) == 2 for t in laws)}
        result[name] = {'allowed_output_words': len(words[name]),
                        'three_group_readings': len({tuple(int(sum(w[i:i+3]) >= 2) for i in (0, 3, 6))
                                                    for w in words[name]})}
    result['only_P6'] = len(words['P6'] - words['S6'])
    result['only_S6'] = len(words['S6'] - words['P6'])
    result['examples_in_only_one_named_order'] = {name: min(words[name] - words[other])
                                                  for name, other in [('P6', 'S6'), ('S6', 'P6')]}
    return result


def upper_birth_support():
    # Before the upper stage, no lower knot holds two different tower outputs.
    # Each later upper birth must use a pair now held by an earlier upper birth.
    digits = ((0, 0, 0), (1, 1, 1), (2, 2, 2), (0, 0, 1), (1, 1, 2), (2, 2, 0))
    alternate = ((0, 0, 0), (0, 0, 1), (1, 1, 0), (1, 1, 1), (2, 2, 0), (2, 2, 2))
    result = {}
    for name, basic, depth in [('P6', digits, 1), ('S6', alternate, 1), ('P6^2', digits, 2)]:
        held = set()
        unpaired = []
        for i, choices in enumerate(product(basic, repeat=depth), start=1):
            slots = [3**depth * g + sum(t[g] * 3**(depth-1-j) for j, t in enumerate(choices))
                     for g in range(3)]
            pairs = set(combinations(slots, 2))
            if held.isdisjoint(pairs):
                unpaired.append(i)
            held.update(pairs)
        result[name] = {'total': 6**depth, 'births_without_previously_held_pair_one_based': unpaired}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--trial', action='store_true')
    parser.add_argument('--growth', type=int, nargs=2, metavar=('PAIRS', 'TRIPLES'))
    args = parser.parse_args()
    start = perf_counter()
    count = 4 if args.trial else 512
    outcomes = [slot_check(mask) for mask in range(count)]
    best = min(map(len, outcomes))
    by_order = {str(mask): missing for mask, missing in enumerate(outcomes) if len(missing) == best}
    elapsed = perf_counter() - start
    gate_start = perf_counter()
    if args.trial:
        print('role orders', count, 'seconds', elapsed, 'written missing', outcomes[0], flush=True)
        print('one terminal and prefix gate', best_order_gate(0), 'seconds', perf_counter()-gate_start)
        return
    gates = {mask: best_order_gate(int(mask)) for mask in by_order}
    counts = {'order_bits': 'bit j exchanges A and B at every occurrence of pair j in both fixed lists',
              'orders': count, 'held_missing_by_order': by_order, 'best_orders_gate_final_and_prefixes': gates,
              'histogram_of_missing_slots': dict(sorted(Counter(map(len, outcomes)).items())),
              'written_missing': outcomes[0], 'no_upper_holding_missing': slot_check(0, 'unheld'),
              'written_pair_of_states_ones_zero_based_including_O_at_27': distinct_but_not_deciding(),
              'words_on_nine_outputs': projected_output_words(), 'upper_birth_support': upper_birth_support(),
              'census_seconds': elapsed, 'best_gates_seconds': perf_counter() - gate_start}
    assert outcomes[0] == [9, 14] and counts['no_upper_holding_missing'] == []
    if args.growth:
        counts['joining_three_of_nine_held_outputs_at_the_next_birth'] = first_growth(*args.growth)
    (HERE / 'interface_counts.json').write_text(json.dumps(counts, indent=2) + '\n')
    print('orders', count, 'best', best, 'attained', len(by_order), 'seconds', perf_counter() - start)


if __name__ == '__main__':
    main()
