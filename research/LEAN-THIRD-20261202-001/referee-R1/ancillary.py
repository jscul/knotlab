"""Audit relabelled stages, the fixed two-layer pool, 16 layouts and the 17-law candidate."""

import argparse
from collections import Counter
import hashlib
from itertools import combinations, permutations, product
import json
from pathlib import Path
from random import Random
from time import perf_counter

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
REVIEWED = HERE.parent / 'out'
WORDS = tuple(product((0, 1), repeat=3))
UNEQUAL = tuple(word for word in WORDS if len(set(word)) > 1)
FIXED = RESEARCH / 'PAIR-TOWER-20261202-001' / 'referee-R1'
EARLIER = RESEARCH / 'TWO-STACK-20261130-001' / 'referee-R1'


def read(path):
    return json.loads(path.read_text())


def triplets(values):
    return [tuple(values[start:start + 3]) for start in range(0, len(values), 3)]


def nae(triple):
    return [list(triple), [-v for v in triple]]


def majorities(groups, start):
    rules = []
    outputs = list(range(start, start + len(groups)))
    for group, output in zip(groups, outputs, strict=True):
        for first, second in combinations(group, 2):
            rules.extend(([-first, -second, output], [first, second, -output]))
    return outputs, rules


def tower_readings(n):
    clauses = []
    levels = [list(range(1, n + 1))]
    start = n + 1
    while len(levels[-1]) > 3:
        outputs, rules = majorities(triplets(levels[-1]), start)
        clauses.extend(rules)
        levels.append(outputs)
        start += len(outputs)
    return levels, clauses


def component_sizes(laws):
    reverse = {}
    for index, law in enumerate(laws):
        for pair in combinations(sorted(law), 2):
            reverse.setdefault(pair, set()).add(index)
    remaining = set(range(len(laws)))
    sizes = []
    while remaining:
        reached = {min(remaining)}
        todo = list(reached)
        while todo:
            for pair in combinations(sorted(laws[todo.pop()]), 2):
                new = reverse[pair] - reached
                reached.update(new)
                todo.extend(new)
        remaining.difference_update(reached)
        sizes.append(len(reached))
    return sizes


def pair_counts(laws):
    return Counter(pair for law in laws for pair in combinations(sorted(law), 2))


class Readings:
    def __init__(self, laws, rules, first_switch):
        self.switches = list(range(first_switch, first_switch + len(laws)))
        self.solver = Minisat22(bootstrap_with=rules)
        for switch, law in zip(self.switches, laws, strict=True):
            for clause in nae([v + 1 for v in law]):
                self.solver.add_clause([-switch, *clause])

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.solver.delete()

    def word(self, active, target, word):
        literals = [v if b else -v for v, b in zip(target, word, strict=True)]
        return self.solver.solve(assumptions=active + literals)

    def image(self, active, target):
        return tuple(word for word in product((0, 1), repeat=len(target)) if self.word(active, target, word))

    def equal(self, active, target):
        # Unsigned not-all-equal and majority both preserve global complementation.
        return self.word(active, target, (0, 0, 0))

    def without(self, index):
        return self.switches[:index] + self.switches[index + 1:]


def labelled_substitution(template, height, seed):
    """Generate each cover's relabellings in the declared first-use draw order."""
    rng = Random(seed)
    perms = tuple(permutations(range(3)))
    choices = {}
    schedule = []
    for depth in range(1, height):
        for prefix in product(range(7), repeat=depth):
            first_word = prefix + (0,) * (height - depth)
            schedule.extend((first_word, group, depth, prefix) for group in range(3))
    for _, group, _, prefix in sorted(schedule):
        choices[prefix, group] = rng.choice(perms) if seed else perms[0]

    histories = {(i,): tuple(law) for i, law in enumerate(template)}
    layouts = {1: list(histories.values())}
    for depth in range(2, height + 1):
        expanded = {}
        for history, parent in histories.items():
            for i, law in enumerate(template):
                expanded[history + (i,)] = tuple(3 * v + choices[history, g][law[g] % 3]
                                                 for g, v in enumerate(parent))
        histories = expanded
        layouts[depth] = list(histories.values())
    return layouts


def crossing_law_read(laws, n):
    """Only crossing raw triples can be extra bonds in a three-group stage."""
    group_size = n // 3
    groups = [range(start, start + group_size) for start in (0, group_size, 2 * group_size)]
    laws_set = set(laws)
    assert len(laws_set) == len(laws)
    assert all(all(v in group for v, group in zip(law, groups, strict=True)) for law in laws)
    clauses = [clause for law in laws for clause in nae([v + 1 for v in law])]
    # Unequal uniform group values realize all six unequal crossing words. Every noncrossing
    # prescription extends by assigning two groups opposite uniform values, as at most one
    # group has more than one prescribed distinction and at least one group has none.
    # Thus the only remaining query for each unlisted crossing is its all-zero word.
    extras = []
    with Minisat22(bootstrap_with=clauses) as solver:
        for raw in product(*groups):
            if raw not in laws_set and not solver.solve(assumptions=[-1 - v for v in raw]):
                extras.append(raw)
    return extras


def reproduce_relabel(template, row):
    h, seed = row['height'], row['seed']
    layouts = labelled_substitution(template, h, seed)
    original = labelled_substitution(template, h, 0)
    n = 3 ** (h + 1)
    laws = layouts[h]
    levels, clauses = tower_readings(n)
    top = levels[-1]
    extras = crossing_law_read(laws, n)
    crossing_counts = []
    original_counts = []
    with Readings(laws, clauses, top[-1] + 1) as reader:
        all_switches = reader.switches
        top_words = reader.image(all_switches, top)
        necessary = [i for i in range(len(laws)) if reader.equal(reader.without(i), top)]
        for depth in range(h - 1, 0, -1):
            level = levels[h - depth]
            crossing_counts.append(sum(reader.image(all_switches, [level[v] for v in target]) == UNEQUAL
                                       for target in layouts[depth]))
            original_counts.append(sum(reader.image(all_switches, [level[v] for v in target]) == UNEQUAL
                                       for target in original[depth]))
        forced = [i for i, law in enumerate(laws)
                  if not reader.equal(reader.without(i), [v + 1 for v in law])]
        core = set(forced)
        changed = True
        while core and changed:
            changed = False
            for index in sorted(core):
                active = [all_switches[i] for i in sorted(core - {index})]
                if reader.equal(active, [v + 1 for v in laws[index]]):
                    core.remove(index)
                    changed = True
    components = component_sizes(laws)
    assert (not extras) == row['whole stage faithful (registered)']
    assert (top_words == UNEQUAL) == row['top bound']
    assert len(necessary) == row['laws needed at the top']
    assert len(forced) == row['laws forced by the rest']
    assert len(core) == row['largest self-forcing subset']
    assert (len(components) == 1) == row['connected by shared pairs']
    assert sum(original_counts) == int(row['crossings bound'].split()[0])
    result = {
        'height': h, 'seed': seed, 'laws': len(laws), 'extra raw bonds': len(extras),
        'first extra raw bond': next(iter(extras), None), 'top words': top_words,
        'laws needed at the top': len(necessary), 'laws forced by the rest': len(forced),
        'largest self-forcing subset': len(core), 'pair-connected component sizes': components,
        'crossing counts, relabelled positions': crossing_counts,
        'crossing counts, original positions': original_counts,
        'raw laws sha256': hashlib.sha256(json.dumps(laws).encode()).hexdigest(),
    }
    if 'order' in row:
        order = row['order']
        assert sorted(order) == list(range(len(laws)))
        prefixes = [[laws[j] for j in order[:k]] for k in range(1, len(order) + 1)]
        result['all prefixes faithful in stored order'] = sum(not crossing_law_read(prefix, n) for prefix in prefixes)
        result['legal additions in stored order'] = sum(
            any(len(set(prefix[-1]) & set(other)) == 2 for other in prefix[:-1]) for prefix in prefixes[1:])
    return result


def fixed_top_only(template, alternative=False):
    """Exclude strict subsets with all laws top-necessary, allowing disconnected selections."""
    laws = labelled_substitution(template, 2, 0)[2]
    levels, clauses = tower_readings(27)
    mid, top = levels[1:]
    targets = [[mid[v] for v in law] for law in template]
    with Readings(laws, clauses, top[-1] + 1) as reader:
        # No extra middle target can appear in a subcollection: the whole pool leaves it free.
        middle_images = {triple: reader.image(reader.switches, triple) for triple in combinations(mid, 3)}
        actual_crossings = [triple for triple, image in middle_images.items() if image == UNEQUAL]
        assert set(actual_crossings) == set(map(tuple, targets))
        assert all(image == WORDS for triple, image in middle_images.items() if triple not in actual_crossings)
        assert reader.image(reader.switches, top) == UNEQUAL
        assert all(reader.equal([s for s, law in zip(reader.switches, laws, strict=True) if x not in law], top)
                   for x in range(27))
        upper_clauses = [clause for group in targets for clause in nae(group)]
        _, upper_top_rules = majorities(triplets(mid), top[0])
        with Minisat22(bootstrap_with=upper_clauses + upper_top_rules) as upper:
            assert not upper.solve(assumptions=[-v for v in top])
        for index in range(len(targets)):
            remaining = [clause for j, group in enumerate(targets) if j != index for clause in nae(group)]
            with Minisat22(bootstrap_with=remaining + upper_top_rules) as upper:
                assert upper.solve(assumptions=[-v for v in top])
        mandatory = [i for i in range(len(laws)) if any(reader.equal(reader.without(i), t) for t in targets)]

        # A private top-000 state for each kept law is required. Copies of the raw
        # distinctions and majority rules serve as independently selectable witnesses.
        with Minisat22(bootstrap_with=[[i + 1] for i in mandatory]) as master:
            width = top[-1]
            for i, law in enumerate(laws):
                offset = len(laws) + i * width
                choose = i + 1
                def shift(clause):
                    return [(lit + offset) if lit > 0 else (lit - offset) for lit in clause]
                for clause in clauses:
                    master.add_clause(shift(clause))
                for v in top:
                    master.add_clause([-choose, *shift([-v])])
                x, y, z = (v + 1 for v in law)
                for u, v in ((x, y), (y, z)):
                    for clause in ([u, -v], [-u, v]):
                        master.add_clause([-choose, *shift(clause)])
                for j, other in enumerate(laws):
                    if i == j:
                        continue
                    for clause in nae([v + 1 for v in other]):
                        master.add_clause([-choose, -(j + 1), *shift(clause)])
            candidates = []
            strict = None
            while master.solve():
                assignment = master.get_model()
                selected = [i for i in range(len(laws)) if assignment[i] > 0]
                active = [reader.switches[i] for i in selected]
                failures = []
                for target in [top, *targets]:
                    if reader.equal(active, target):
                        raw = reader.solver.get_model()[:27]
                        violations = [i + 1 for i, law in enumerate(laws)
                                      if len({raw[v] > 0 for v in law}) == 1]
                        assert violations and set(violations).isdisjoint(i + 1 for i in selected)
                        master.add_clause(violations)
                        failures.append({'target literals': target, 'violated laws': [v - 1 for v in violations],
                                         'raw state': ''.join('1' if v > 0 else '0' for v in raw)})
                if not failures:
                    strict = selected
                    break
                candidates.append({'selected': selected, 'failures': failures,
                                   'pair-connected component sizes': component_sizes([laws[i] for i in selected])})
        controls = {}
        if not alternative:
            witnesses = read(FIXED / 'spare_witness.json')
            for row in witnesses.values():
                if not isinstance(row, dict) or 'law indices in birth order' not in row:
                    continue
                selected = row['law indices in birth order']
                active = [reader.switches[i] for i in selected]
                top_necessary = sum(reader.equal([reader.switches[j] for j in selected if i != j], top)
                                    for i in selected)
                crossings = [t for t in targets if reader.image(active, t) == UNEQUAL]
                assert reader.image(active, top) == UNEQUAL
                with Readings([], [clause for t in crossings for clause in nae(t)] + upper_top_rules,
                              top[-1] + 1) as direct:
                    count = len(direct.image([], top))
                controls[len(selected)] = {'top-necessary laws': top_necessary, 'crossings': len(crossings),
                                           'top words from crossings only': count}
            assert controls == {35: {'top-necessary laws': 35, 'crossings': 3, 'top words from crossings only': 8},
                                40: {'top-necessary laws': 24, 'crossings': 7, 'top words from crossings only': 6}}
    return {'template': template, 'pool laws': len(laws), 'all 27 distinctions required': True,
            'upper laws individually necessary': len(targets), 'free middle triples': len(middle_images) - len(targets),
            'mandatory raw law indices for crossings': mandatory,
            'candidate selections rejected': candidates, 'excluded including disconnected subsets': strict is None,
            'strict selection': strict,
            'control witnesses': controls}


def four_cover_layouts(limit):
    saved = read(RESEARCH / 'LAY-TWO-20261201-001' / 'out' / 'binding16.json')
    covers = [(0, 2, 4), (0, 3, 5), (1, 2, 5), (1, 3, 4)]
    assert all(len(set(a) & set(b)) == 1 for a, b in combinations(covers, 2))
    lower, lower_rules = majorities(triplets(list(range(1, 19))), 19)
    groups = [(lower[2 * g], lower[2 * g + 1], 25 + g) for g in range(3)]
    top, top_rules = majorities(groups, 28)
    targets = [[lower[i] for i in cover] for cover in covers]
    results = []
    for row in saved[:limit]:
        choices = tuple(map(int, row['layout']))
        laws = []
        for i, cover in enumerate(covers):
            private = [3 * b + 1 + sum(b in t for t in covers[:i]) for b in cover]
            shared = [3 * b for b in cover]
            for word in WORDS:
                if sum(word) % 2 == choices[i]:
                    laws.append(tuple((s, p)[bit] for s, p, bit in zip(shared, private, word, strict=True)))
        assert laws == list(map(tuple, row['laws']))
        pairs = pair_counts(laws)
        legal_first_to_second = sum(count * (count - 1) for count in pairs.values())
        with Readings(laws, lower_rules + top_rules, top[-1] + 1) as reader:
            top_words = reader.image(reader.switches, top)
            middle = reader.image(reader.switches, lower)
            crossing_words = [reader.image(reader.switches, target) for target in targets]
            necessary = [i for i in range(len(laws)) if reader.equal(reader.without(i), top)]
        with Readings([], [clause for t in targets for clause in nae(t)] + top_rules, top[-1] + 1) as direct:
            upper_words = direct.image([], top)
        assert top_words == upper_words == UNEQUAL
        assert all(words == UNEQUAL for words in crossing_words)
        assert len(necessary) == len(laws) == len(pairs) // 3 == 16
        assert legal_first_to_second == 0
        results.append({'layout': row['layout'], 'laws': len(laws), 'distinct pairs': len(pairs),
                        'legal first-to-second transitions': legal_first_to_second,
                        'middle words': len(middle), 'top words': top_words,
                        'top words from crossing laws only': upper_words, 'laws needed at the top': len(necessary),
                        'extra raw bonds': len(crossing_law_read(laws, 18))})
    return results


def four_cover_completion(layouts):
    """Four laws on a parity class and their four complements have equal pair counts."""
    even = [tuple(2 * i + bit for i, bit in enumerate(word)) for word in WORDS if sum(word) % 2 == 0]
    odd = [tuple(2 * i + bit for i, bit in enumerate(word)) for word in WORDS if sum(word) % 2 == 1]
    full = even + odd
    even_states, _ = literal_read(even)
    odd_states, _ = literal_read(odd)
    full_states, _ = literal_read(full)
    assert pair_counts(even) == pair_counts(odd)
    assert even_states == odd_states == full_states
    for i in range(8):
        remaining = full[:i] + full[i + 1:]
        states, images = literal_read(remaining)
        assert states == full_states and images[full[i]] == set(UNEQUAL)

    archived = read(RESEARCH / 'LAY-TWO-20261201-001' / 'out' / 'binding16.json')
    four_raw = read(EARLIER / 'growth_reach.json')['variants']['four']['growth']
    carrier_24 = sorted(tuple(sorted(t)) for t in four_raw['initial'] + four_raw['proposed_order'])
    repeats_24 = sorted(pair for pair, count in pair_counts(carrier_24).items() if count > 1)
    assert len(carrier_24) == 24 and len(repeats_24) == 3

    def canonical(laws):
        by_group = [sorted({law[i] for law in laws}) for i in range(3)]
        assert all(len(group) == 2 for group in by_group)
        normalized = [tuple(2 * i + by_group[i].index(v) for i, v in enumerate(law)) for law in laws]
        return sorted(normalized)

    recorded_covers = []
    layouts_checked = {row['layout'] for row in layouts}
    for row in archived:
        if row['layout'] not in layouts_checked:
            continue
        laws = row['laws']
        recorded_covers.extend(laws[i:i + 4] for i in range(0, len(laws), 4))
    for laws in recorded_covers:
        assert canonical(laws) in (sorted(even), sorted(odd))

    # The 24-law example uses nine blocks, with each raw law holding one distinction
    # from each. Its laws divide into four-law covers by the three blocks they name.
    by_blocks = {}
    for law in carrier_24:
        by_blocks.setdefault(tuple(v // 3 for v in law), []).append(law)
    assert len(by_blocks) == 6
    for laws in by_blocks.values():
        assert canonical(laws) in (sorted(even), sorted(odd))
    return {'16-law layout cover occurrences checked': len(recorded_covers),
            '24-law carrier covers checked': len(by_blocks), 'repeated raw pairs in the 24-law carrier': repeats_24,
            'six-distinction assignments checked': 64, 'states of either four-law cover and their union': len(full_states),
            'deletions from the eight laws still forcing the omitted law': 8}


def literal_read(laws):
    variables = sorted(set().union(*map(set, laws)))
    states = [dict(zip(variables, word, strict=True)) for word in product((0, 1), repeat=len(variables))]
    valid = [state for state in states if all(len({state[v] for v in law}) == 2 for law in laws)]
    images = {}
    for arity in (1, 2, 3):
        for triple in combinations(variables, arity):
            images[triple] = {tuple(state[v] for v in triple) for state in valid}
    return valid, images


def literal_gate(laws, states, images):
    if not states:
        return {'allowed': False}
    frozen = {t[0] for t, words in images.items() if len(t) == 1 and len(words) == 1}
    pairs = {t for t, words in images.items() if len(t) == 2 and len(words) == 4}
    ties = [t for t in images if len(t) == 2 and t not in pairs and not frozen.intersection(t)]
    bonds = {t for t, words in images.items() if len(t) == 3 and len(words) < 8
             and all(pair in pairs for pair in combinations(t, 2))}
    extra = bonds.difference(laws)
    native = set(laws) <= bonds
    return {'allowed': True, 'frozen': len(frozen), 'ties': len(ties), 'native': native,
            'bonds3': len(bonds), 'extra_bonds3': len(extra),
            'faithful': native and not frozen and not ties and not extra}


def recursion(template):
    raw = list(map(tuple, template))
    recipes = [(a, b, 9 + group) for group in range(3)
               for a, b in combinations(range(3 * group, 3 * group + 3), 2)]
    upper = (9, 10, 11)
    base = raw + recipes
    candidate = base + [upper]
    before, before_images = literal_read(base)
    after, after_images = literal_read(candidate)
    extras = {}
    for laws, images in ((base, before_images), (candidate, after_images)):
        assert all(len(words) == 2 ** len(triple) for triple, words in images.items() if len(triple) < 3)
        assert all(images[law] == set(UNEQUAL) for law in laws)
        extras[len(laws)] = [[triple, sorted(words)] for triple, words in images.items()
                             if len(triple) == 3 and triple not in laws and len(words) < 8]
    forced = []
    for i, law in enumerate(candidate):
        other = candidate[:i] + candidate[i + 1:]
        _, images = literal_read(other)
        if images[law] == set(UNEQUAL):
            forced.append(i)
    archive = read(REVIEWED / 'rec17.json')
    assert forced == archive['laws forced by the rest (indices; 16 is the upper knot)'] == [16]
    assert [[list(t), len(words)] for t, words in extras[17]] == archive['extra three-place bonds of the 17-law stage (triple, words)']
    assert len(extras[16]) == 10
    assert before == after
    assert not any(len(set(law) & set(upper)) >= 2 for law in base)

    # When both 0 and 3 are zero, the first two laws require 6 and 8 to be one.
    # The third law then requires 11 to be zero. Global complementation excludes 110.
    signed = (0, 3, 11)
    support = [(0, 3, 6), (0, 3, 8), (6, 8, 11)]
    assert set(support) <= set(base)
    _, support_images = literal_read(support)
    assert support_images[signed] == before_images[signed] == after_images[signed]
    missing = set(WORDS) - support_images[signed]
    assert missing == {(0, 0, 1), (1, 1, 0)}
    # A faithful stage containing the support would have to list the constrained triple.
    # Putting unsigned not-all-equal on it forbids 000 and 111 too, forcing 0 and 3 opposite.
    _, listed_images = literal_read(support + [signed])
    assert listed_images[(0, 3)] == {(0, 1), (1, 0)}
    states_one, images_one = literal_read(candidate + [signed])
    assert images_one[(0, 3)] == {(0, 1), (1, 0)}

    # Adding the observed signed bonds as unsigned laws is an attempted repair. These laws
    # do not follow from the original candidate, which admits both 000 and 111 on all nine.
    assert all({(0, 0, 0), (1, 1, 1)} <= set(words) for _, words in extras[17])
    attempted = candidate + [triple for triple, _ in extras[17]]
    attempted_states, attempted_images = literal_read(attempted)
    attempted_gate = literal_gate(attempted, attempted_states, attempted_images)
    assert not attempted_gate.get('faithful', False)

    outside_control = [(0, 1, 2), (1, 2, 3), (2, 3, 4)]
    assert component_sizes(outside_control[::2]) == [1, 1]
    assert component_sizes(outside_control) == [3]
    for k in range(1, 4):
        prefix = outside_control[:k]
        _, images = literal_read(prefix)
        assert all(len(words) == 2 ** len(t) for t, words in images.items() if t not in prefix)
        assert all(images[law] == set(UNEQUAL) for law in prefix)
    return {'states before and after upper law': [len(before), len(after)],
            'extra raw bonds and their words': extras, 'laws forced by the rest': forced,
            'pair-connected component sizes before upper law': component_sizes(base),
            'pair-connected component sizes after upper law': component_sizes(candidate),
            'pair-legal insertion positions for the upper law': 0,
            'orders actually tested in archive': len(archive['orders with the upper knot at each position (a breadth-first order of the other 16)']),
            'obstruction to any faithful uniform not-all-equal superset': {
                'supporting laws already present in the 16-law candidate': support,
                'unlisted triple': signed, 'allowed words': sorted(support_images[signed]),
                'missing unequal words': sorted(missing), 'tied pair if the triple is imposed': [0, 3],
                'pair words after imposing the triple alone on the 17-law candidate': sorted(images_one[(0, 3)]),
                'states after imposing the triple alone on the 17-law candidate': len(states_one),
            },
            '26-law attempted completion with unsigned laws on all nine extra bonds': {
                'states': len(attempted_states), 'literal gate verdict': attempted_gate,
                'imposed triple projections': [[triple, sorted(attempted_images[triple])] for triple in attempted],
            },
            'control with an outside law connecting two selected laws': outside_control}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    start = perf_counter()
    old_search = read(EARLIER / 'growth_subsets.json')
    template = old_search[0]['upper']
    archived_h2 = read(REVIEWED / 'relabel_h2_0_40seeds.json')
    archived_h3 = sorted([row for path in REVIEWED.glob('relabel_h3_*.json') for row in read(path)],
                         key=lambda row: row['seed'])
    assert [row['seed'] for row in archived_h2] == list(range(40))
    assert [row['seed'] for row in archived_h3] == list(range(1, 41))
    rows = [archived_h2[0], archived_h3[0]] if args.pilot else archived_h2 + archived_h3
    counts = [reproduce_relabel(template, row) for row in rows]
    layouts = four_cover_layouts(1 if args.pilot else 16)
    result = {
        'relabelled stages': counts,
        'fixed-block exact checks': [fixed_top_only(old['upper'], i > 0)
                                     for i, old in enumerate(old_search[:1] if args.pilot else old_search)],
        'four-cover layouts': layouts,
        'four-cover faithful completion': four_cover_completion(layouts),
        'recursion candidate': recursion(template),
        'seconds': round(perf_counter() - start, 3),
    }
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
