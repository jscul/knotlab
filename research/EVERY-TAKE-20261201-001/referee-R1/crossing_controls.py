"""Literal independent grouping controls and finite opportunity counts."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
import resource
from time import monotonic

from crossing import stage_crossings


HERE = Path(__file__).resolve().parent


def group_partitions():
    remaining = set(range(9))
    for pair in combinations(range(1, 9), 2):
        first = (0, *pair)
        left = remaining.difference(first)
        minimum = min(left)
        for part in combinations(sorted(left.difference({minimum})), 2):
            second = (minimum, *part)
            yield first, second, tuple(sorted(left.difference(second)))


def literal_families(spec):
    """Exhaust every full partition and directly tabulate its middle assignments."""
    available = [tuple(3 * g + s for g, s in enumerate(p)) for p in spec]
    words = list(product(range(2), repeat=9))
    allows = []
    for t in available:
        allows.append(sum(1 << i for i, w in enumerate(words) if len({w[b] for b in t}) == 2))
    signs = {(i, j) for i, j in combinations(range(len(available)), 2)
             if len(set(available[i]) & set(available[j])) == 1}
    feasible, binds = set(), set()
    four_without_sign = set()
    two_sign_blocks = set()
    simultaneous_pairs_of_signs = set()
    for groups in group_partitions():
        eligible = [i for i, t in enumerate(available) if all(len(set(t) & set(g)) == 1 for g in groups)]
        equal = sum(1 << i for i, w in enumerate(words)
                    if len({sum(w[b] for b in g) >= 2 for g in groups}) == 1)
        for n in range(2, len(eligible) + 1):
            for items in combinations(eligible, n):
                sign_pairs = [pair for pair in combinations(items, 2) if pair in signs]
                if not sign_pairs:
                    if n == 4:
                        four_without_sign.add(items)
                    continue
                feasible.add(items)
                hubs = {next(iter(set(available[i]) & set(available[j]))) for i, j in sign_pairs}
                if len(hubs) >= 2:
                    two_sign_blocks.add(items)
                    for (a,b), (c,d) in combinations(sign_pairs, 2):
                        if set(available[a]) & set(available[b]) != set(available[c]) & set(available[d]):
                            simultaneous_pairs_of_signs.add(((a,b),(c,d)))
                mask = equal
                for i in items:
                    mask &= allows[i]
                if not mask:
                    binds.add(items)
    return dict(by_size=dict(sorted(Counter(map(len, feasible)).items())), binding_sets=len(binds),
                by_size_with_two_realized_sign_blocks=dict(sorted(Counter(map(len, two_sign_blocks)).items())),
                four_without_sign=len(four_without_sign)), len(simultaneous_pairs_of_signs)


def free_reading_counts():
    """Count families with each prescribed number of distinct sign-bearing slots."""
    laws = list(product(range(3), repeat=3))
    zero_words = [w for w in product(range(2), repeat=9) if all(sum(w[g:g+3]) <= 1 for g in (0, 3, 6))]
    ok = [sum(1 << i for i, w in enumerate(zero_words) if len({w[3*g+x] for g,x in enumerate(law)}) == 2)
          for law in laws]
    binding = {}
    for n in range(5):
        cases = hits = 0
        for choice in combinations(range(27), n):
            mask = (1 << len(zero_words))-1
            for i in choice:
                mask &= ok[i]
            cases += 1
            hits += mask == 0
        binding[n] = dict(families=cases, binding=hits)

    def restricted(allowed_focal):
        # Forbid a pair if its only agreement is outside the designated slots.
        partners = []
        for i, a in enumerate(laws):
            good = set()
            for j in range(i + 1, len(laws)):
                b = laws[j]
                shared = [3*g + x for g, (x, y) in enumerate(zip(a, b)) if x == y]
                if len(shared) != 1 or shared[0] in allowed_focal:
                    good.add(j)
            partners.append(good)
        counts, hits = Counter(), Counter()

        def visit(candidates, n, mask):
            counts[n] += 1
            if not mask:
                hits[n] += 1
            for i in candidates:
                visit(candidates & partners[i], n+1, mask & ok[i])

        visit(set(range(27)), 0, (1 << len(zero_words))-1)
        return dict(families_by_size=dict(sorted(counts.items())), binding_by_size=dict(sorted(hits.items())))

    no_sign = restricted(set())
    at_most_one_specified = restricted({0})
    assert [binding[n]['binding'] for n in range(5)] == [0,0,0,0,54]
    assert not no_sign['binding_by_size'] and not at_most_one_specified['binding_by_size']
    return dict(unrestricted_through_four=binding, no_sign=no_sign,
                sign_only_through_one_specified_slot=at_most_one_specified, equal_zero_words=len(zero_words))


def run(specs, history_control):
    results = {}
    raw_blocks = [tuple(range(3*i, 3*i+3)) for i in range(9)]
    for name, spec in specs.items():
        literal, simultaneous = literal_families(spec)
        concrete = [[raw_blocks[3*g+s] for g,s in enumerate(t)] for t in spec]
        measured = stage_crossings(concrete)
        assert all(measured[k] == v for k, v in literal.items()), (name, literal, measured)
        assert measured['pairs_of_signs_with_distinct_focal_blocks']['jointly_placeable'] == simultaneous
        reverse = [[tuple(131 - 2*x for x in reversed(b)) for b in reversed(t)] for t in reversed(concrete)]
        recoded = stage_crossings(reverse)
        assert {k:v for k,v in measured.items() if k != "binding_example"} == {
            k:v for k,v in recoded.items() if k != "binding_example"}
        results[name] = dict(choices=spec, literal=literal, simultaneous_pairs_of_signs=simultaneous,
                             recoding_agrees=True)

    # Distinct blocks sharing one raw name cannot be placed simultaneously.
    shared = (0, 1, 2)
    overlap = [[shared, (3,4,5), (6,7,8)], [shared, (3,9,10), (11,12,13)]]
    assert stage_crossings(overlap)['sign_pairs'] == 0
    result = dict(free_readings=free_reading_counts(), literal_inventories=results,
                  full_groupings_per_inventory=len(list(group_partitions())), partial_overlap_sign_pairs=0)
    if history_control:
        path = HERE.parents[1] / 'ONE-BLOCK-20261201-001/referee-R1/recount_controls.json'
        archive = json.loads(path.read_text())
        examples = {}
        for name, original in (('five_laws','G5'),('two_five_law_copies','two G5 sharing a block'),
                               ('36_laws','six')):
            examples[name] = stage_crossings(archive[original]['triples'])
        assert examples['36_laws']['binding_sets'] == 128 and examples['36_laws']['max_through_sign'] == 6
        assert examples['two_five_law_copies']['sign_pairs'] == 8
        result['archived_control_inventories'] = examples
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot', action='store_true')
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    defs = dict(four_binding=[(0,0,0),(0,1,1),(1,0,1),(1,1,0)],
                six_minimal=[(0,0,0),(0,0,1),(0,1,0),(0,1,1),(1,0,0),(2,1,1)],
                four_sign_free=[(0,0,0),(1,0,0),(2,1,1),(2,2,1)],
                six_mixed=[(0,1,2),(0,2,1),(1,1,0),(2,0,1),(0,2,2),(2,2,1)])
    begin = monotonic()
    record = run(dict(list(defs.items())[:1]) if args.pilot else defs, not args.pilot)
    record.update(seconds=monotonic()-begin, peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    args.output.write_text(json.dumps(record, indent=2) + '\n')
