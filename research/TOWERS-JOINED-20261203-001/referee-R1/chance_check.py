"""Recount proposal weights, gate admission and orders for the 19-birth recipe."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
import json
from math import comb, factorial, isclose, log10, prod
from pathlib import Path
from random import Random
import resource
from time import monotonic

import numpy as np
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
OUTPUT = 27
BIASES = (Fraction(3, 10), Fraction(3, 5))
PARAMETERS = tuple(product(('one', 'pair'), BIASES))


def tower():
    return tuple((3 * i + j, 9 + 3 * i + j, 18 + 3 * u + v)
                 for i, j in product(range(3), repeat=2)
                 for u, v in product((i, (i + 1) % 3), (j, (j + 1) % 3)))


BASE = tower()
ANCHORS = tuple((a, a + 9, OUTPUT) for a in range(9))
LISTS = ((0, 1, 4, 5, 6), (0, 2, 3, 7, 8))
CHAINS = tuple(tuple(sorted((left + role, right + role, OUTPUT)))
               for tag, row in enumerate(LISTS)
               for step, (left, right) in enumerate(zip(row, row[1:] + row[:1]))
               for role in (9 * ((step + tag) % 2),))
RECIPE = ANCHORS + CHAINS


def clauses(knots):
    for knot in knots:
        yield [x + 1 for x in knot]
        yield [-(x + 1) for x in knot]


def word_literals(t, w):
    return [(x + 1) * (1 if w >> i & 1 else -1) for i, x in enumerate(reversed(t))]


def full_gate(knots):
    """For every triple, require its full projection up to value exchange."""
    named = set(knots)
    m = max(max(t) for t in knots) + 1
    with Solver(bootstrap_with=clauses(knots)) as solver:
        for t in combinations(range(m), 3):
            for w in range(1 if t in named else 0, 4):
                if not solver.solve(assumptions=word_literals(t, w)):
                    return False
    # Full triple and not-all-equal projections both imply free pairs.
    return True


def witness_sample(knots, size):
    """Generate known tower states, then filter them through the recipe knots."""
    rng = Random(78113)
    c_places = [[c - 18 for a, _, c in BASE if a == p] for p in range(9)]
    bound = knots[len(BASE):]
    rows = []
    while len(rows) < 768:
        # Constant C words give many witnesses with agreeing A and B.
        c = [rng.randrange(2) for _ in range(9)] if rng.randrange(2) else [rng.randrange(2)] * 9
        row = [0] * 18 + c + [rng.randrange(2)]
        for p, places in enumerate(c_places):
            options = [(0, 1), (1, 0)]
            if all(c[q] == c[places[0]] for q in places):
                v = 1 - c[places[0]]
                options.append((v, v))
            row[p], row[p + 9] = rng.choice(options)
        if all(row[a] != row[b] or row[a] != row[c] for a, b, c in bound):
            rows.append(row[:size])
            rows.append([1 - x for x in row[:size]])
    return np.array(rows, dtype=np.uint8)


def old_census(knots, m):
    """Check all old-only candidate knots against every required projected word.

    For each word, intersect sets of proposals violating its witness assignments.
    Only candidates left in that intersection need a satisfiability query.
    """
    triples = list(combinations(range(m), 3))
    named = set(knots)
    possible = sum(1 << i for i, t in enumerate(triples) if t not in named)
    survivors = possible
    rows = witness_sample(knots, m)
    a, b, c = np.array(triples).T
    words = (4 * rows[:, a]) | (2 * rows[:, b]) | rows[:, c]
    monochrome = [int.from_bytes(bits, 'little') for bits in
                  np.packbits((words == 0) | (words == 7), axis=1, bitorder='little')]
    calls = 0
    selectors = {}
    with Solver(bootstrap_with=clauses(knots)) as solver:
        for i, t in enumerate(triples):
            for w in range(1 if t in named else 0, 4):
                uncertain = survivors & ~(1 << i) if w == 0 else survivors
                for r in np.flatnonzero(words[:, i] == w):
                    uncertain &= monochrome[r]
                    if uncertain == 0:
                        break
                if uncertain == 0:
                    continue
                fixed = word_literals(t, w)
                while uncertain:
                    bit = uncertain & -uncertain
                    j = bit.bit_length() - 1
                    uncertain ^= bit
                    if j not in selectors:
                        sel = m + len(selectors) + 1
                        for cl in clauses((triples[j],)):
                            solver.add_clause([-sel] + cl)
                        selectors[j] = sel
                    calls += 1
                    if solver.solve(assumptions=fixed + [selectors[j]]):
                        model = np.array(solver.get_model()[:m]) > 0
                        still_fails = (model[a] == model[b]) & (model[a] == model[c])
                        uncertain &= int.from_bytes(np.packbits(still_fails, bitorder='little'), 'little')
                    else:
                        survivors ^= bit
    return {t for i, t in enumerate(triples) if survivors >> i & 1}, calls


def held_pairs(knots):
    return {p for t in knots for p in combinations(t, 2)}


def fresh_obstructions(knots):
    """A faithful old pair forces precisely the opposite thirds of its own knots.

    A fresh-output triple (x,y,new) can remove a required word exactly when
    some other old pair forces both x and y to the fresh output's value. Two
    fresh distinctions in a proposal always preserve the required projections.
    """
    thirds = defaultdict(set)
    for t in knots:
        for p in combinations(t, 2):
            thirds[p].update(set(t).difference(p))
    return {p for xs in thirds.values() for p in combinations(sorted(xs), 2)}


def elementary_counts(knots, m, pairs):
    """Count distinct, previously unlaid proposals directly from draw slots."""
    named = set(knots)
    counts = {}
    for weight, starts, draws in (
        ('one', ((i,) for i in range(m)), 2), ('pair', sorted(pairs), 1)
    ):
        seen = Counter()
        for start in starts:
            for draw in product(range(m + 1), repeat=draws):
                new = iter(range(m, m + draws))
                t = tuple(sorted(next(new) if x == m else x for x in draw))
                t = tuple(sorted(start + t))
                if len(set(t)) == 3 and t not in named:
                    seen[t] += 1
        counts[weight] = seen
    return counts


def census(extras, target=None):
    checked = monotonic()
    knots = BASE + tuple(extras)
    assert full_gate(knots)
    m = OUTPUT + bool(extras)
    pairs = held_pairs(knots)
    bad_fresh = fresh_obstructions(knots)
    fresh = set(combinations(range(m), 2)).difference(bad_fresh)
    accepted, solver_calls = old_census(knots, m)
    multiplicity = lambda t: sum(p in pairs for p in combinations(t, 2))
    old_offers = set(combinations(range(m), 3)).difference(knots)
    accepted_counts = {
        'one': (6 * len(accepted), 4 * len(fresh), m),
        'pair': (sum(map(multiplicity, accepted)), len(pairs & fresh)),
    }
    legal_counts = {
        'one': (6 * len(old_offers), 4 * comb(m, 2), m),
        'pair': (sum(map(multiplicity, old_offers)), len(pairs)),
    }
    elementary = elementary_counts(knots, m, pairs)
    rows = {}
    for weight, b in PARAMETERS:
        draws = len(accepted_counts[weight]) - 1
        starts = m if weight == 'one' else len(pairs)
        draw_mass = [((b / m) ** (draws - n)) * ((1 - b) ** n) / starts
                     for n in range(draws + 1)]
        raw_accept = sum(x * p for x, p in zip(accepted_counts[weight], draw_mass))
        raw_legal = sum(x * p for x, p in zip(legal_counts[weight], draw_mass))
        direct_legal = sum(number * draw_mass[sum(x >= m for x in t)]
                           for t, number in elementary[weight].items())
        assert raw_legal == direct_legal
        values = {'raw legal': str(raw_legal), 'raw accepted': str(raw_accept),
                  'raw repeated': str(1 - raw_legal), 'raw refused': str(raw_legal - raw_accept)}
        if target is not None:
            n = sum(x >= m for x in target)
            kept = target in accepted if n == 0 else target[:2] in fresh
            assert kept
            raw_target = elementary[weight][target] * draw_mass[n]
            values.update({'raw target': str(raw_target), 'next birth': str(raw_target / raw_accept)})
        rows[f'{weight}({float(b)})'] = values
    return {'laid outside knots': len(extras), 'target': target, 'distinctions': m, 'held pairs': len(pairs),
            'accepted distinct old triples': len(accepted), 'accepted distinct old pairs with one fresh': len(fresh),
            'accepted elementary draws by number fresh': accepted_counts,
            'nonrepeated elementary draws by number fresh': legal_counts,
            'exact queries for old proposal projections': solver_calls,
            'weightings': rows, 'seconds': round(monotonic() - checked, 4)}


def anchor_requirements():
    """Find the anchors each subset of chain knots already implies.

    Fix o=1. Violating anchor p means both of its A/B distinctions are 1.
    Then no other A/B pair can be both 0: any two rows share a C distinction.
    For a witness it suffices to choose exactly one 1 in every other pair and
    all C=0. Decreasing a 1 only helps each chain knot. No chain knot is ever
    implied while absent: set only its two endpoints to 1, all C=1 and o=1.
    """
    sets = []
    for p in range(9):
        rest = sorted(set(range(9)) - {p})
        violations = set()
        for roles in product((0, 9), repeat=8):
            ones = {p, p + 9} | {i + role for i, role in zip(rest, roles)}
            violations.add(sum(1 << j for j, (a, b, _) in enumerate(CHAINS) if a in ones and b in ones))
        sets.append(violations)
    return [sum(1 << p for p, masks in enumerate(sets) if all(mask & v for v in masks))
            for mask in range(1 << len(CHAINS))]


def check_implications(requirements):
    selectors = tuple(range(OUTPUT + 2, OUTPUT + 2 + len(CHAINS)))
    with Solver(bootstrap_with=clauses(BASE)) as solver:
        for sel, t in zip(selectors, CHAINS):
            for clause in clauses((t,)):
                solver.add_clause([-sel] + clause)
        for mask, required in enumerate(requirements):
            active = [sel if mask >> j & 1 else -sel for j, sel in enumerate(selectors)]
            for p, t in enumerate(ANCHORS):
                implied = not solver.solve(assumptions=active + [x + 1 for x in t])
                assert implied == bool(required >> p & 1)
    for t in CHAINS:
        with Solver(bootstrap_with=clauses(BASE + tuple(x for x in RECIPE if x != t))) as solver:
            assert solver.solve(assumptions=[x + 1 for x in t])


def order_counts():
    """Count all legal first-19 orders by a dynamic program over placed knots."""
    requirements = anchor_requirements()
    check_implications(requirements)
    a_mask = (1 << len(ANCHORS)) - 1
    end = (1 << len(RECIPE)) - 1
    # A subset of the faithful final stage can only fail by already implying
    # a missing knot. The final stage witnesses every other required word.
    legal = [requirements[s >> 9] & s == requirements[s >> 9] for s in range(end + 1)]
    # Any earlier occurrence of an endpoint co-knots it with o.
    enabling = [sum(1 << j for j, other in enumerate(RECIPE)
                    if set(t[:2]).intersection(other[:2])) for t in RECIPE]
    completions = [[0] * (end + 1) for _ in range(2)]
    completions[0][end] = completions[1][end] = 1
    for placed in range(end - 1, -1, -1):
        if not legal[placed]:
            continue
        todo = end ^ placed
        pair_ready = 0
        for j, starts in enumerate(enabling):
            bit = 1 << j
            if not (todo & bit):
                continue
            if j < len(ANCHORS) or placed & starts:
                pair_ready |= bit
        while todo:
            bit = todo & -todo
            todo ^= bit
            next_mask = placed | bit
            completions[0][placed] += completions[0][next_mask]
            if pair_ready & bit:
                completions[1][placed] += completions[1][next_mask]
    # Check every distinct first proposal and selected forced-anchor prefixes
    # directly against the full projection gate.
    assert all(full_gate(BASE + (t,)) for t in RECIPE)
    gate_controls = [a_mask, end, end ^ 1, (1 << 9) | (1 << 10), end ^ (1 << 9)]
    for mask in gate_controls:
        knots = BASE + tuple(t for i, t in enumerate(RECIPE) if mask >> i & 1)
        assert full_gate(knots) == legal[mask]
    result = {
        'all permutations': factorial(len(RECIPE)), 'gate passing subsets': sum(legal),
        'subsets checked with full gate': 19 + len(gate_controls),
        'anchor implication checks with exact satisfiability': len(requirements) * len(ANCHORS),
        'chain deletion checks with exact satisfiability': len(CHAINS),
        'chain subsets that imply at least one anchor': sum(bool(x) for x in requirements),
        'legal orders': dict(zip(('one', 'pair'), (row[0] for row in completions))),
        'legal orders per first knot in recipe order': {
            name: [row[1 << j] if i == 0 or j < len(ANCHORS) else 0 for j in range(len(RECIPE))]
            for i, (name, row) in enumerate(zip(('one', 'pair'), completions))
        },
    }
    for name, by_first in result['legal orders per first knot in recipe order'].items():
        assert sum(by_first) == result['legal orders'][name]
    return result


def compare(saved, rows, reordered):
    comparisons = {}
    for name, before in saved.items():
        if name == 'births':
            continue
        steps = [Fraction(r['weightings'][name]['next birth']) for r in rows]
        exact = prod(steps)
        written = log10(exact.numerator) - log10(exact.denominator)
        assert all(isclose(float(p), q, rel_tol=1e-10) for p, q in zip(steps, before['chance of each birth'], strict=True))
        assert isclose(written, before['log10 chance, written order'], abs_tol=1e-10)
        scaled = written + log10(factorial(18))
        assert isclose(scaled, before['log10 of 18! times it (rough upper estimate over orders)'], abs_tol=1e-10)
        swap_exact = prod(steps[:-1]) * Fraction(reordered['weightings'][name]['next birth'])
        min_accept = min(Fraction(r['weightings'][name]['raw accepted']) for r in rows)
        comparisons[name] = {
            'exact written order': str(exact), 'log10 written order': written,
            'log10 written order times 18 factorial': scaled,
            'largest relative saved step error': max(abs(float(p) / q - 1)
                                                     for p, q in zip(steps, before['chance of each birth'])),
            'first step': float(steps[0]),
            'minimum remaining step': float(min(steps[1:])), 'maximum remaining step': float(max(steps[1:])),
            'swapping last two steps changes route probability by factor': str(swap_exact / exact),
            'least raw acceptance mass in written order': str(min_accept),
            'upper bound on relative chance lost to 2400-proposal cap at first 19 births':
                19 * (1 - float(min_accept)) ** (2400 // 19),
        }
    return comparisons


def order_probability_lower_bounds(rows, orders):
    """Bound the all-orders event for this exact set in the first 19 births.

    Under the one-distinction weighting the initial knot has the same raw
    mass whichever recipe knot comes first. At later positions all recipe
    proposals are old-only. The raw mass of nonrepeated proposals depends
    only on the number of distinctions and the number of laid knots, which
    are the same for all these orders. That mass bounds gate acceptance from
    above. Dividing the common raw target mass by it bounds each conditional
    chance from below. Different orders are disjoint events.
    """
    bounds = {}
    for b in BIASES:
        name = f'one({float(b)})'
        weights = [r['weightings'][name] for r in rows]
        per_order_factor = prod(Fraction(w['raw accepted']) / Fraction(w['raw legal']) for w in weights[1:])
        route = prod(Fraction(w['next birth']) for w in weights)
        total = orders['legal orders']['one'] * route * per_order_factor
        scaled = total / (factorial(18) * route)
        bounds[name] = {'lower bound on all-orders probability': str(total),
                        'lower bound divided by 18 factorial times written probability': str(scaled),
                        'ratio to scaled written probability as a decimal': float(scaled),
                        'scaled written probability is below the lower bound': scaled > 1}
    return bounds


def check_fresh_projections(extras):
    knots = BASE + extras
    m = OUTPUT + bool(extras)
    bad = fresh_obstructions(knots)
    possible = set(combinations(range(m), 2))
    rng = Random(16)
    refused = rng.sample(sorted(bad), 6)
    admitted = rng.sample(sorted(possible - bad), 6)
    for p in refused:
        assert not full_gate(knots + ((*p, m),))
    for p in admitted:
        assert full_gate(knots + ((*p, m),))
    assert full_gate(knots + ((m - 1, m, m + 1),))
    return {'laid outside knots': len(extras), 'one fresh refused': refused,
            'one fresh accepted': admitted, 'two fresh accepted': (m - 1, m, m + 1)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    began = monotonic()
    saved = json.loads((HERE.parent / 'out/chance.json').read_text())
    assert tuple(map(tuple, saved['births'])) == RECIPE
    if args.pilot:
        for i in (0, 9, 19):
            row = census(RECIPE[:i], RECIPE[i] if i < 19 else None)
            print(json.dumps(row), flush=True)
        return
    rows = [census(RECIPE[:i], target) for i, target in enumerate(RECIPE)]
    complete = census(RECIPE)
    # The two final chain knots have identical proposal weights at their common
    # preceding stage. Their second steps can have different acceptance mass.
    joint = rows[-2]['weightings']
    down = elementary_counts(BASE + RECIPE[:-2], 28, held_pairs(BASE + RECIPE[:-2]))
    assert all(d[RECIPE[-2]] == d[RECIPE[-1]] for d in down.values())
    assert full_gate(BASE + RECIPE[:-2] + (RECIPE[-1],))
    reordered = census(RECIPE[:-2] + (RECIPE[-1],), RECIPE[-2])
    assert all(Fraction(v['raw target']) > 0 for v in joint.values())
    orders = order_counts()
    result = {
        'event': 'The next 19 accepted births beside the named P6 squared start are this recipe in the written order.',
        'birth chances': compare(saved, rows, reordered), 'recipe': RECIPE,
        'orders': orders, 'written prefixes before each birth': rows,
        'lower bounds for the named recipe in all legal orders in the first 19 births':
            order_probability_lower_bounds(rows, orders),
        'completed stage': complete, 'swapping the last two births': reordered,
        'fresh proposal controls decided by full projections': [check_fresh_projections(RECIPE[:i])
                                                                 for i in (0, 9, 18, 19)],
        'acceptance scope': 'Distinct triples, repeats redrawn, refused proposals absent, one exact gate per birth.',
        'other histories': 'Exact aggregate probability across all orders or placements among forty births was not computed.',
        'wall seconds': round(monotonic() - began, 3),
        'peak resident memory KiB': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    (HERE / 'chance_counts.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: result[k] for k in ('orders', 'completed stage', 'wall seconds')}, indent=2))


if __name__ == '__main__':
    main()
