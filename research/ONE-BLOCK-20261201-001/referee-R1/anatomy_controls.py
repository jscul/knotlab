"""Validate strict rosters and the built crossing controls from raw laws."""

import argparse
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, product
import json
from pathlib import Path
import sys

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
SIX = json.loads((HERE.parents[1] / 'TWO-STACK-20261130-001' / 'out/six.json').read_text())['knots']
G5 = [(1, 4, 7), (2, 5, 8), (0, 4, 8), (0, 5, 7), (0, 3, 6)]
G5_SHARED = G5 + [tuple(x if x < 3 else x + 6 for x in law) for law in G5]
FIXTURES = {'G5': G5, 'two G5 sharing a block': G5_SHARED, 'six': SIX}


def laws_for(name):
    if name in FIXTURES:
        return FIXTURES[name]
    return [(t - 3, t - 1, t) for t in range(3, 3 + int(name))]


def bits(values):
    return sum(1 << x for x in values)


def clauses(laws):
    return [[sgn * (x + 1) for x in law] for law in laws for sgn in (1, -1)]


def exact_exclusion_table(stage):
    n = 1 + max(x for law in stage for x in law)
    print(n, len(stage))
    for law in stage:
        print(*law)
    with Solver(bootstrap_with=clauses(stage)) as sat:
        for zeros in combinations(range(n), 6):
            if not sat.solve(assumptions=[-(x + 1) for x in zeros]):
                print(bits(zeros))


def strict_rosters(stage, candidates):
    """Require all six unequal words and ambiguity against each single law."""
    unique_laws = clauses(stage)
    n = 1 + max(x for law in stage for x in law)
    blocks = sorted(set().union(*map(set, candidates)))
    proxies = {block: i + n + 1 for i, block in enumerate(blocks)}
    added = []
    for block, proxy in proxies.items():
        for a, b in combinations(block, 2):
            added.append([a + 1, b + 1, -proxy])
            added.append([-a - 1, -b - 1, proxy])
    words_rejected, local_rejected = 0, 0
    strict = []
    with Solver(bootstrap_with=unique_laws + added) as sat:
        @cache
        def nonlocal_majority(block):
            proxy = proxies[block]
            for law in stage:
                # All nonconstant local words up to global complement.
                a, b, c = [x + 1 for x in law]
                controls = ((-a, -b, c), (-a, b, -c), (-a, b, c))
                if not any(sat.solve(assumptions=[*local, proxy]) and
                           sat.solve(assumptions=[*local, -proxy]) for local in controls):
                    return False
            return True

        for combo in candidates:
            ids = [proxies[block] for block in combo]
            assert not sat.solve(assumptions=[-x for x in ids])
            if not all(sat.solve(assumptions=[x if x == yes else -x for x in ids]) for yes in ids):
                words_rejected += 1
            elif not all(nonlocal_majority(block) for block in combo):
                local_rejected += 1
            else:
                strict.append(tuple(sorted(bits(b) for b in combo)))
    return strict, words_rejected, local_rejected


def sign_pairs(rosters):
    groups = defaultdict(list)
    for i, r in enumerate(rosters):
        for common in r:
            a, b = (v for v in r if v != common)
            groups[common].append((i, a | b, a, b))
    one_block, sign = 0, []
    for stash in groups.values():
        for (i, ab, a, b), (j, cd, c, d) in combinations(stash, 2):
            if a not in (c, d) and b not in (c, d):
                one_block += 1
                if not ab & cd:
                    sign.append((i, j))
    return one_block, sign


def colorings(rosters, seed):
    """Put each triple in three separate groups, capacity three per group."""
    links = defaultdict(set)
    for r in rosters:
        for block in r:
            links[block].update(set(r) - {block})
    places = {block: i for i, block in enumerate(seed)}
    rest = sorted(set(links) - set(places), key=lambda b: (-len(links[b]), b))
    totals = [1, 1, 1]

    def compatible(i):
        if i == len(rest):
            yield dict(places)
            return
        block = rest[i]
        used = {places[x] for x in links[block] if x in places}
        for group, available in enumerate(totals):
            if group in used or available == 3:
                continue
            totals[group] += 1
            places[block] = group
            yield from compatible(i + 1)
            totals[group] -= 1
            del places[block]

    yield from compatible(0)


def top_can_be_zero(rosters, places):
    groups = [[block for block, j in places.items() if j == i] for i in range(3)]
    # A zero majority permits at most one named reading set to one per group.
    for ones in product(*(group + [0] for group in groups)):
        if all(0 < sum(block in ones for block in r) < 3 for r in rosters):
            return True
    return False


def compatible_control(rosters, seed_pairs):
    binding = set()
    max_depth = 0

    @cache
    def classify(key):
        rs = [rosters[i] for i in key]
        has_placement = False
        for placement in colorings(rs, rs[0]):
            has_placement = True
            if not top_can_be_zero(rs, placement):
                binding.add(key)
        return has_placement

    def walk(chosen, used, pool):
        nonlocal max_depth
        if not classify(tuple(sorted(chosen))):
            return
        max_depth = max(max_depth, len(chosen))
        for where, new in enumerate(pool):
            novel = set(rosters[new]) - used
            if all(not a & b for a in novel for b in used):
                walk([*chosen, new], used | novel, pool[where + 1:])

    for first, second in seed_pairs:
        used = set(rosters[first]) | set(rosters[second])
        pool = [i for i, r in enumerate(rosters) if i not in (first, second) and
                all(not a & b for a in set(r) - used for b in used)]
        walk([first, second], used, pool)
    return {'compatible_triples_through_sign': max_depth, 'binding_sets': len(binding),
            'binding_sets_by_size': dict(Counter(map(len, binding)))}


def parse_rosters(lines):
    for line in lines:
        group = tuple(map(int, line.split()))
        assert len(group) == 9
        yield tuple(group[j:j + 3] for j in (0, 3, 6))


def check(name):
    stage = laws_for(name)
    candidates = list(parse_rosters(sys.stdin))
    assert len(set(candidates)) == len(candidates)
    rosters, words_rejected, local_rejected = strict_rosters(stage, candidates)
    one_block, sign = sign_pairs(rosters)
    result = {'case': name, 'laws': len(stage), 'distinctions': len({x for law in stage for x in law}),
              'candidate_rosters': len(candidates), 'six_word_rejections': words_rejected, 'local_rejections': local_rejected,
              'strict_rosters': len(rosters), 'all_distinct_roster_pairs': len(rosters) * (len(rosters) - 1) // 2,
              'pairs_sharing_one_whole_block': one_block, 'sign_pairs': len(sign)}
    if name in FIXTURES:
        result.update(compatible_control(rosters, sign))
    print(json.dumps(result))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case')
    parser.add_argument('--exclusions', action='store_true')
    args = parser.parse_args()
    if args.exclusions:
        exact_exclusion_table(laws_for(args.case))
    else:
        check(args.case)
