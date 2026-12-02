"""Check whether top necessity suffices for faithfulness and test the forced-law allowance."""

import argparse
from collections import Counter
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from random import Random
from time import perf_counter

from ancillary import (
    EARLIER, FIXED, RESEARCH, UNEQUAL, WORDS, Readings, component_sizes,
    crossing_law_read, labelled_substitution, literal_read, nae, read, tower_readings,
)


def registered_evaluator():
    source = RESEARCH.parent / ('experiments/KNOTS-ALONE-20261111-001A/'
                                'KNOTS-ALONE-20261111-001A-E001_knots_alone_census/knots_alone.py')
    assert sha256(source.read_bytes()).hexdigest() == 'aee9a2eda0907064b89eae4fe4badddb22b80fecb62bd91d5a5fa448397010de'
    spec = spec_from_file_location('registered_gate', source)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)

    def gate(laws):
        held = sorted(set().union(*map(set, laws)))
        names = {v: i for i, v in enumerate(held)}
        return module.read_law_sat(len(held), [tuple(names[v] for v in law) for law in laws], module.LAWS['NAE'])

    return gate


def allowance(template, height):
    layouts = labelled_substitution(template, height, 0)
    n = 3 ** (height + 1)
    laws = layouts[height]
    levels, rules = tower_readings(n)
    top = levels[-1]
    with Readings(laws, rules, top[-1] + 1) as reader:
        assert reader.image(reader.switches, top) == UNEQUAL
        necessary = []
        forced = []
        for i, law in enumerate(laws):
            others = reader.without(i)
            if reader.equal(others, top):
                necessary.append(i)
            if not reader.equal(others, [1 + v for v in law]):
                forced.append(i)
        other = sorted(set(range(len(laws))) - set(necessary) - set(forced))
        assert not set(necessary) & set(forced)
        law = laws[other[0]]
        assert reader.image(reader.without(other[0]), top) == UNEQUAL
        assert reader.image(reader.without(other[0]), [1 + v for v in law]) == WORDS
    all_layers_binding = []
    for depth in range(height - 1, 0, -1):
        level_index = height - depth
        level = levels[level_index]
        cross = [tuple(level[v] for v in row) for row in layouts[depth]]
        upper = ([tuple(levels[level_index + 1][v] for v in row) for row in layouts[depth - 1]]
                 if depth > 1 else [tuple(top)])
        # Rules from this reading upwards, with no restrictions on the lower distinctions.
        encoded = [clause for clause in rules if min(map(abs, clause)) >= level[0]]
        with Readings([], encoded + [cl for triple in cross for cl in nae(triple)], top[-1] + 1) as direct:
            assert all(direct.image([], target) == UNEQUAL for target in upper)
        all_layers_binding.append({'crossings used': len(cross), 'crossings or top bound': len(upper)})
    return {'laws': len(laws), 'height': height, 'direct layer-by-layer binding': all_layers_binding,
            'top-necessary indices': necessary, 'forced indices': forced, 'unforced top-dispensable indices': other,
            'example unforced top-dispensable law': law}


def prune(reader, laws, top, crosses, seed, rule):
    permutation = list(range(len(laws)))
    Random(seed).shuffle(permutation)
    retained = set(permutation)
    preserve = [top, *crosses] if rule == 'top and all crossings' else [top]
    for i in permutation:
        subset = sorted(retained - {i})
        switches = [reader.switches[j] for j in subset]
        if any(reader.equal(switches, target) for target in preserve):
            continue
        if rule == 'top and pair connectivity' and len(component_sizes([laws[j] for j in subset])) != 1:
            continue
        retained.remove(i)
    return sorted(retained)


def pair_order(laws):
    pending = set(range(1, len(laws)))
    order = [0]
    for i in order:
        for j in sorted(pending):
            if len(set(laws[i]) & set(laws[j])) == 2:
                pending.remove(j)
                order.append(j)
    assert not pending
    return order


def witness(reader, laws, selected, top, crosses, extras, n):
    deletion_raw_states = {}
    for i in selected:
        assert reader.equal([reader.switches[j] for j in selected if i != j], top)
        state = tuple(int(v > 0) for v in reader.solver.get_model()[:n])
        assert [j for j in selected if len({state[v] for v in laws[j]}) == 1] == [i]
        deletion_raw_states[i] = ''.join(map(str, state))
    active = [reader.switches[j] for j in selected]
    assert reader.image(active, top) == UNEQUAL
    full = [laws[i] for i in selected]
    order = pair_order(full)
    prefixes = [[full[j] for j in order[:k]] for k in range(1, len(order) + 1)]
    assert all(any(len(set(new[-1]) & set(law)) == 2 for law in new[:-1]) for new in prefixes[1:])
    gate = registered_evaluator()
    registered = gate(full)
    assert not registered['faithful'] and registered['extra_bonds3'] == len(extras)
    return {'raw laws': full, 'pool law indices': selected, 'held distinctions': sorted(set().union(*map(set, full))),
            'extra raw bonds': extras, 'registered endpoint gate': registered,
            'pair-legal order on local indices': order, 'legal births': len(order) - 1,
            'bound crossing triples on the middle readings': [[v - 28 for v in target] for target in crosses
                                                             if reader.image(active, target) == UNEQUAL],
            'top words': UNEQUAL, 'raw states witnessing top 000 after each single deletion': deletion_raw_states}


def endpoint_sample(template, relabel_count, deletion_count):
    levels, clauses = tower_readings(27)
    mid, top = levels[1:]
    crosses = [[mid[v] for v in triple] for triple in template]
    controls = read(FIXED / 'spare_witness.json')
    raw_control = controls['top-necessary witness']['birth order by first-arrival naming']
    assert registered_evaluator()(raw_control)['faithful']
    results = Counter()
    strongest = {}
    seen = set()
    modes = ('top only', 'top and pair connectivity', 'top and all crossings')
    for relabel in range(1, relabel_count + 1):
        laws = labelled_substitution(template, 2, relabel)[2]
        with Readings(laws, clauses, top[-1] + 1) as reader:
            for deletion in range(deletion_count):
                for mode in modes:
                    selected = prune(reader, laws, top, crosses, deletion, mode)
                    results[(mode, 'runs')] += 1
                    full = [laws[i] for i in selected]
                    if len(set().union(*map(set, full))) != 27 or len(component_sizes(full)) != 1:
                        continue
                    results[(mode, 'held all 27 distinctions and pair-connected')] += 1
                    if not all(reader.equal([reader.switches[j] for j in selected if j != i], top) for i in selected):
                        continue
                    results[(mode, 'also top-necessary at every law')] += 1
                    extras = crossing_law_read(full, 27)
                    if not extras:
                        continue
                    results[(mode, 'also unfaithful')] += 1
                    full_key = tuple(sorted(full))
                    if full_key in seen:
                        continue
                    seen.add(full_key)
                    active = [reader.switches[i] for i in selected]
                    kept = [target for target in crosses if not reader.equal(active, target)]
                    rank = (len(kept), -len(full))
                    if not strongest or rank > strongest['rank']:
                        strongest = {'rank': rank, 'relabel seed': relabel, 'deletion seed': deletion, 'pruning': mode,
                                     **witness(reader, laws, selected, top, crosses, extras, 27)}
    return {'relabel seed range inclusive': [1, relabel_count], 'deletion seed range inclusive': [0, deletion_count - 1],
            'counts by pruning rule': {rule: {metric: value for (m, metric), value in results.items() if m == rule}
                                      for rule in modes},
            'distinct unfaithful witnesses in these runs': len(seen),
            'unfaithful witness with most bound crossings and then fewest laws': strongest,
            'matched faithful control laws': len(raw_control)}


def one_layer_sample(limit):
    laws = list(product(range(3), range(3, 6), range(6, 9)))
    levels, clauses = tower_readings(9)
    top = levels[-1]
    counts = Counter()
    example = {}
    with Readings(laws, clauses, top[-1] + 1) as reader:
        for deletion in range(limit):
            for mode in ('top only', 'top and pair connectivity'):
                selected = prune(reader, laws, top, [], deletion, mode)
                counts[(mode, 'runs')] += 1
                full = [laws[i] for i in selected]
                if len(set().union(*map(set, full))) != 9 or len(component_sizes(full)) != 1:
                    continue
                counts[(mode, 'held all 9 distinctions and pair-connected')] += 1
                if not all(reader.equal([reader.switches[j] for j in selected if j != i], top) for i in selected):
                    continue
                counts[(mode, 'also top-necessary at every law')] += 1
                extras = crossing_law_read(full, 9)
                if not extras:
                    continue
                counts[(mode, 'also unfaithful')] += 1
                if not example or len(full) < len(example['raw laws']):
                    example = {'pruning': mode, 'deletion seed': deletion,
                               **witness(reader, laws, selected, top, [], extras, 9)}
    return {'counts by pruning rule': {rule: {metric: value for (m, metric), value in counts.items() if m == rule}
                                      for rule in ('top only', 'top and pair connectivity')},
            'smallest example in this run': example}


def larger_one_layer_pool(limit):
    """Choose a witness for each unequal top word and admit all raw laws preserving them."""
    n = 9
    levels, constraints = tower_readings(n)
    top = levels[-1]
    state_words = list(product((0, 1), repeat=n))
    by_top = {top_word: [i for i, word in enumerate(state_words)
                         if tuple(sum(word[j:j + 3]) >= 2 for j in range(0, n, 3)) == top_word]
              for top_word in WORDS}
    zero_states = sum(1 << i for i in by_top[(0, 0, 0)])
    violations = {law: sum(1 << i for i, word in enumerate(state_words) if len({word[v] for v in law}) == 1)
                  for law in combinations(range(n), 3)}
    gate = registered_evaluator()
    totals = Counter()
    smallest = {}
    for seed in range(limit):
        rng = Random(seed)
        prescribed = sum(1 << rng.choice(by_top[word]) for word in UNEQUAL if word[0] == 0)
        pool = [law for law, mask in violations.items() if not (mask & prescribed)]
        rng.shuffle(pool)

        def excludes_equal(laws):
            unblocked = zero_states
            for law in laws:
                unblocked &= ~violations[law]
            return not unblocked

        totals['pools'] += 1
        if not excludes_equal(pool):
            continue
        totals['bind top'] += 1
        for mode in ('top only', 'top and pair connectivity'):
            chosen = pool[:]
            for law in pool:
                reduced = [other for other in chosen if other != law]
                if not excludes_equal(reduced):
                    continue
                if mode == 'top and pair connectivity' and len(component_sizes(reduced)) != 1:
                    continue
                chosen = reduced
            if len(component_sizes(chosen)) != 1:
                continue
            if any(excludes_equal([t for t in chosen if t != law]) for law in chosen):
                continue
            held = len(set().union(*map(set, chosen)))
            totals[f'{mode}: top-minimal and pair-connected, with {held} held distinctions'] += 1
            verdict = gate(chosen)
            if verdict['ties'] or verdict['frozen'] or not verdict['extra_bonds3']:
                continue
            totals[f'{mode}: fail faithfulness by unlisted raw bonds'] += 1
            if smallest and len(chosen) >= len(smallest['raw laws']):
                continue
            _, images = literal_read(chosen)
            extras = [t for t, words in images.items() if len(t) == 3 and t not in chosen and len(words) < 8]
            assert len(extras) == verdict['extra_bonds3']
            with Readings(chosen, constraints, top[-1] + 1) as reader:
                smallest = {'witness seed': seed, 'pruning': mode,
                            **witness(reader, chosen, list(range(len(chosen))), top, [], extras, n)}
                smallest['unlisted raw bonds with exact words'] = [[t, sorted(images[t])] for t in extras]
    return {'counts': totals, 'smallest example in this run': smallest}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    start = perf_counter()
    template = read(EARLIER / 'growth_subsets.json')[0]['upper']
    result = {
        'whole substitution and the forced-law allowance': [allowance(template, h) for h in (2, 3)],
        'endpoint sample': endpoint_sample(template, 1 if args.pilot else 39, 4 if args.pilot else 32),
        'one-layer endpoint sample': one_layer_sample(8 if args.pilot else 256),
        'one-layer sample allowing noncrossing raw laws': larger_one_layer_pool(8 if args.pilot else 512),
        'seconds': round(perf_counter() - start, 3),
    }
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
