"""Exact round-two checks for the six-law cover, without study-code imports.

Use --pilot to time the same calculations on short initial segments. The
default prints the complete census and compares the predicted seed outcomes
with the three stored round-two rosters. All random probabilities refer to
independent uniform role choices or independent fair member-swap bits.

The upper laws, in birth order, are L_i=(A_i,B_i,C_i) and
M_i=(A_i,B_i,C_(i+1)), alternating at i=0,1,2. Indices are modulo three.
In the unmodified second round, each A_(i,s),B_(i,s) has identical holders.
These nine pairs are visible without the written blocks. At any lower law,
the two members of a pair with identical holders must have upper distinctions
with identical holders: projecting their holders gives all upper laws of
both distinctions. Distinct members of one block never occur together.
Only A_i,B_i are possible upper pairs. If either upper law on i picks
A or B as its odd place, no lower A-member and B-member have identical
holders there. This distinguishes all other role assignments from the base.
More generally each identical-holder pair projects to such a pair above,
and each upper pair allows at most three lower pairs: among a block's three
members each can have at most one mate in another block. Hence a stage with
fewer such pairs than the base can never recover the base in a later round.

For per-knot member swaps, a cover's A-to-B matching depends only on the
exclusive-or of its two swap bits. The two matchings at i must agree. If
they disagree, the two nonzero A-members and two nonzero B-members match
in one way at L_i and the opposite way at M_i. Each cover has an odd member
held with both of its matched pairs. In the resulting four laws, setting an
unheld triple (one of the two pairs of the first cover and the common odd
member of the second) all equal forces the opposite equal triple in the
first cover. The gate therefore fails. Agreement lets us identify each
matched A,B pair as one item X, keeping its two distinctions in the laws.
Any selection of these laws is faithful. On a tested pair or triple, set
every X's two members opposite whenever possible. If one is prescribed equal,
set all its neighboring C's to the opposite value. This realizes exactly
the prescribed words except unanimity on a held law.

On each of the six upper laws e, each X member then allows two of three C
members. The omitted C member is a permutation f_e of the X members.
Transport a label along M_0, backwards along L_1, along M_1, backwards
along L_2, along M_2 and backwards along L_0. The result is a permutation H.
Renaming members in the six blocks can make the first five omitted maps the
identity, leaving the sixth determined by H. Changing the starting labels
conjugates H. The three cycle types remain distinct under unrestricted
renaming: identify the double distinctions X by their identical holders,
retain C as singles, and count closed walks of length six between X and C.
The code checks the three different counts on normalized representatives.

All-height odd-place swaps. The matched pair A[p],B[p] survives at every
word p because only C's two new members are exchanged. For a fixed p the C
words occurring with it form a set of prefixes in which each admitted
prefix has exactly two admitted children. Assign A[p]=B[p]=0. At each prefix
of p give the two off-p child sets opposite constant A values and opposite
B values, with B the complement of A away from p. Both top readings are
zero, and p is the only equal pair. Give C value one exactly on the admitted
words except the target q. On the admitted prefix set a majority reads the
conjunction of the two admitted children's readings, the third being zero.
Thus C also reads zero and only (p,q) fails. Every local six-law cover binds
its upper majority law: equal A and B majorities coincide at some matched
pair, whose two distinct odd neighbors must then take the opposite value.
This binds all intact crossings at every layer, for either odd-place swap.
Together with the preceding faithfulness argument this proves
every finite stage is faithful and strict under every choice of these swaps.
"""

import argparse
import json
import random
from collections import Counter
from itertools import combinations, islice, product
from pathlib import Path

from pysat.solvers import Solver


SLOTS = range(3)
UPPER = tuple((i, j) for i in SLOTS for j in (i, (i + 1) % 3))
BASE_ROLES = (2,) * 6
IDENTITY = (0, 1, 2)
OUT = Path(__file__).resolve().parents[1] / "out"


def take(cases, pilot):
    return islice(cases, 8) if pilot else cases


def role_laws(odd_roles):
    """Distinction numbers are positive SAT variables, grouped as A, B, C."""
    laws = []
    for (i, j), odd_role in zip(UPPER, odd_roles, strict=True):
        upper = (i, i, j)
        for s in SLOTS:
            for odd_slot in (s, (s + 1) % 3):
                members = [s, s, s]
                members[odd_role] = odd_slot
                laws.append(tuple(1 + 9 * g + 3 * upper[g] + members[g] for g in SLOTS))
    assert len(set(laws)) == 36
    return laws


def add_majority(clauses, inputs, result):
    for x, y in combinations(inputs, 2):
        clauses.extend(([-x, -y, result], [x, y, -result]))


def role_facts(roles):
    """One full-stage SAT chart. Deletion witnesses also certify all subsets."""
    laws = role_laws(roles)
    selectors = list(range(28, 64))
    clauses = []
    for law, selector in zip(laws, selectors, strict=True):
        clauses.extend(([-selector, *law], [-selector, *(-x for x in law)]))

    first_reads = list(range(64, 73))
    top = list(range(73, 76))
    for b, reading in enumerate(first_reads):
        add_majority(clauses, range(3 * b + 1, 3 * b + 4), reading)
    for g in SLOTS:
        add_majority(clauses, first_reads[3 * g:3 * g + 3], top[g])

    # Every nonconstant transversal word has a group-constant witness. Words
    # on one group extend by making the other two groups opposite constants;
    # on two groups make a group with a single prescribed value constant and
    # the unused group its opposite. A missing transversal pair allows an
    # all-zero triple: put its third group all zero,
    # the tested pair zero, and all other members of the pair's groups one.
    held = set(laws)
    pair_holders = Counter(pair for law in laws for pair in combinations(law, 2))
    missing_candidates = [
        t for t in product(range(1, 10), range(10, 19), range(19, 28))
        if t not in held and all(p in pair_holders for p in combinations(t, 2))
    ]
    with Solver(bootstrap_with=clauses) as solver:
        extra = sum(not solver.solve(assumptions=selectors + [-x for x in t])
                    for t in missing_candidates)
        # Unanimity at one is equivalent to unanimity at zero by complementation.
        crossings = [
            (first_reads[i], first_reads[3 + i], first_reads[6 + j])
            for i, j in UPPER
        ]
        bound_crossings = sum(not solver.solve(assumptions=selectors + [-x for x in t])
                              for t in crossings)
        bound_top = not solver.solve(assumptions=selectors + [-x for x in top])
        top_needed = raw_needed = 0
        for k, law in enumerate(laws):
            without = selectors.copy()
            without[k] = -without[k]
            frees_top = bound_top and solver.solve(assumptions=without + [-x for x in top])
            top_needed += frees_top
            raw_needed += frees_top or solver.solve(assumptions=without + [-x for x in law])

    twins = sum(count == 4 for count in pair_holders.values())
    assert twins == 3 * sum(roles[k:k + 2] == (2, 2) for k in (0, 2, 4))
    if twins == 9:
        assert set(laws) == set(role_laws(BASE_ROLES))
    return {
        "pairs_with_identical_holders": twins,
        "eligible_missing_triples": len(missing_candidates),
        "extra_implied_triples": extra,
        "raw_laws_needed": raw_needed,
        "crossings_bound": bound_crossings,
        "top_bound": bound_top,
        "laws_needed_at_top": top_needed,
        "strict": bound_crossings == 6 and bound_top and top_needed == 36,
        "all_subsets_faithful": extra == 0 and raw_needed == 36,
    }


def swap_slot(slot, swap):
    return 3 - slot if swap and slot else slot


def missing_map(a, c):
    # Local s takes C at s and s+1, so it omits the predecessor. The input
    # A swap and output C swap are both self-inverse.
    return tuple(swap_slot((swap_slot(s, a) - 1) % 3, c) for s in SLOTS)


def transport(omitted):
    result = []
    for start in SLOTS:
        current = start
        for i in SLOTS:
            through_m = omitted[2 * i + 1][current]
            current = omitted[2 * ((i + 1) % 3)].index(through_m)
        result.append(current)
    return tuple(result)


def permutation_type(permutation):
    fixed = sum(a == b for a, b in enumerate(permutation))
    return {3: "identity", 1: "exchange", 0: "three-cycle"}[fixed]


def closed_walks(omitted):
    neighbors = [[] for _ in range(18)]
    for (i, j), f in zip(UPPER, omitted, strict=True):
        for s, t in product(SLOTS, repeat=2):
            if f[s] != t:
                a, c = 3 * i + s, 9 + 3 * j + t
                neighbors[a].append(c)
                neighbors[c].append(a)
    count = 0
    for start in range(18):
        ways = [int(x == start) for x in range(18)]
        for _ in range(6):
            ways = [sum(ways[q] for q in adjacent) for adjacent in neighbors]
        count += ways[start]
    return count


def count_assignments(pilot):
    facts = {(2,) + tail: role_facts((2,) + tail)
             for tail in take(product(SLOTS, repeat=5), pilot)}
    roles = {
        "assignments_checked": len(facts),
        "unrestricted_renaming_to_base": sum(r["pairs_with_identical_holders"] == 9
                                             for r in facts.values()),
        "fully_faithful": sum(r["extra_implied_triples"] == 0 for r in facts.values()),
        "every_subset_faithful": sum(r["all_subsets_faithful"] for r in facts.values()),
        "strict": sum(r["strict"] for r in facts.values()),
        "counts_by_identical_holder_pairs": dict(Counter(r["pairs_with_identical_holders"]
                                                         for r in facts.values())),
        "counts_by_laws_needed_at_top": dict(Counter(r["laws_needed_at_top"]
                                                     for r in facts.values())),
        "missing_triples_requiring_sat": sum(r["eligible_missing_triples"] for r in facts.values()),
        "extra_implied_triples_found": sum(r["extra_implied_triples"] for r in facts.values()),
        "crossings_found_bound": sum(r["crossings_bound"] for r in facts.values()),
        "tops_found_bound": sum(r["top_bound"] for r in facts.values()),
    }

    # If the two A-to-B matchings agree at each i, any of the three free B
    # bits chooses the same relative matching in the two covers at that i.
    # The six A and six C swap bits remain independent, giving 4^6 maps.
    four_maps = [missing_map(a, c) for a, c in product((0, 1), repeat=2)]
    assert len(set(four_maps)) == 4
    normalized = Counter(permutation_type(transport(maps))
                         for maps in take(product(four_maps, repeat=6), pilot))
    odds = Counter(permutation_type(transport([missing_map(0, c) for c in cs]))
                   for cs in take(product((0, 1), repeat=6), pilot))
    representatives = {"identity": IDENTITY, "exchange": (0, 2, 1), "three-cycle": (1, 2, 0)}
    walks = {k: closed_walks([IDENTITY] * 5 + [h]) for k, h in representatives.items()}
    assert len(set(walks.values())) == 3
    assert closed_walks([missing_map(0, 0)] * 6) == walks["identity"]

    output = {
        "role_assignments_founder_fixed": roles,
        "per_knot_swaps_conditional_reduced_choices_by_type": dict(normalized),
        "odd_only_second_round_choices_by_type": dict(odds),
        "length_six_closed_walks_by_type": walks,
    }
    if not pilot:
        total = 2 ** 18
        survivor_count = sum(normalized.values()) * 8
        isomorphic = normalized["identity"] * 8
        output["per_knot_second_round_raw_bits"] = {
            "total": total,
            "survive": survivor_count,
            "second_cover_of_first_disagreeing_pair": {
                "pair_0": total // 2, "pair_1": total // 4, "pair_2": total // 8,
            },
            "isomorphic_to_base": isomorphic,
            "surviving_by_type": {k: 8 * n for k, n in normalized.items()},
            "round_one_normalization": "Each case represents all eight first-round renamings.",
        }
        output["independent_uniform_draws"] = {
            "base_given_random_roles": "1/243",
            "zero_in_100_role_draws": (1 - roles["unrestricted_renaming_to_base"] / 243) ** 100,
            "base_given_surviving_member_swaps": "11/64",
            "zero_among_13_surviving_member_draws": (1 - isomorphic / survivor_count) ** 13,
            "base_given_unconditioned_member_swaps": "11/512",
            "zero_in_100_unconditioned_member_draws": (1 - isomorphic / total) ** 100,
            "base_given_odd_swaps": "1/2",
        }
        assert roles["unrestricted_renaming_to_base"] == 1
        assert survivor_count == total // 8 and isomorphic * 64 == survivor_count * 11
        assert odds["identity"] == 32
    return output, facts


def ascending_birth_names():
    """Map the study's role draw on ascending birth names to A,B,C roles."""
    names = {(g, 0): g for g in SLOTS}
    orders = []
    for i, j in UPPER:
        distinctions = [(0, i), (1, i), (2, j)]
        for x in distinctions:
            names.setdefault(x, len(names))
        orders.append(sorted(SLOTS, key=lambda g: names[distinctions[g]]))
    return orders


def sample_outcome(variant, seed, facts):
    rng = random.Random(seed)
    if variant == "roles":
        roles = (2,) + tuple(order[rng.sample(SLOTS, 3)[2]]
                             for order in ascending_birth_names()[1:])
        data = facts.get(roles) or role_facts(roles)
        base = data["pairs_with_identical_holders"] == 9
        return roles, None, base, base, data["strict"]
    width = 3 if variant == "match" else 1
    founder = [rng.random() < 0.5 for _ in range(width)]
    a_bits, b_bits, c_bits = [], [], []
    for _ in UPPER:
        a, b, c = ([rng.random() < 0.5 for _ in SLOTS] if width == 3
                   else (False, False, rng.random() < 0.5))
        a_bits.append(a)
        b_bits.append(b)
        c_bits.append(c)
    swaps = tuple(zip(a_bits, b_bits, c_bits, strict=True))
    for i in SLOTS:
        k = 2 * i
        if (a_bits[k] ^ b_bits[k]) != (a_bits[k + 1] ^ b_bits[k + 1]):
            return swaps, [2, 9 + 10 * i], False, False, None
    head = transport([missing_map(a, c) for a, c in zip(a_bits, c_bits, strict=True)])
    by_name = not any(founder + a_bits + b_bits + c_bits)
    return swaps, None, head == IDENTITY, by_name, True


def check_recorded_samples(facts, pilot):
    results = {}
    for variant in ("roles", "match", "oddswap"):
        path = OUT / f"ingredients_{variant}_P6_r2_s1-100_c1.json"
        records = json.loads(path.read_text())["runs"]
        assignments, survivors, matches, names, strict = set(), 0, [], [], 0
        refusals = Counter()
        for row in take(records, pilot):
            seed = row["seed"]
            assignment, refusal, base, by_name, is_strict = sample_outcome(variant, seed, facts)
            assert (refusal, base, by_name, is_strict) == (
                row["first refusal"], row["isomorphic to R^r"], row["equals R^r by name"], row["strict"]
            ), (variant, seed)
            assignments.add(assignment)
            if refusal is None:
                survivors += 1
            else:
                refusals[refusal[1]] += 1
            if base:
                matches.append(seed)
            if by_name:
                names.append(seed)
            strict += is_strict is True
        results[variant] = {
            "distinct_second_round_assignments": len(assignments), "faithful_finishes": survivors,
            "first_refusals_by_birth": dict(refusals), "matches_by_renaming": len(matches),
            "matching_seeds": matches, "matching_by_name_seeds": names, "strict_finishes": strict,
        }
        if variant == "roles" and not pilot:
            upper_bounds = {}
            for seed in range(1, 11):
                assignment = sample_outcome(variant, seed, facts)[0]
                upper_bounds[seed] = 3 * facts[assignment]["pairs_with_identical_holders"]
            results[variant]["round_three_identical_holder_pair_upper_bound_if_completed"] = upper_bounds
            results[variant]["required_by_the_three_round_base"] = 27
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    counts, role_results = count_assignments(args.pilot)
    counts["mode"] = "pilot" if args.pilot else "complete"
    counts["recorded_seed_checks"] = check_recorded_samples(role_results, args.pilot)
    print(json.dumps(counts, indent=2, sort_keys=True))
