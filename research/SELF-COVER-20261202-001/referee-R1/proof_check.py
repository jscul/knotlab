"""Finite checks of the hypotheses, renamings, and two extensions of the proof.

The patterns below are the printed laws, with each group using its own slots
0, 1, 2. A law of the six-law stock-take pattern can be named by (p,q): its
three distinctions are A[p], B[p], C[q]. No study modules are loaded.
"""

import argparse
import json
from collections import Counter, defaultdict
from itertools import combinations, product
from math import factorial


P6 = tuple((i, i, (i + shift) % 3) for i in range(3) for shift in (0, 1))
P6_LESS = tuple(law for law in P6 if law != (0, 0, 1))
F5 = ((0, 0, 0), (0, 1, 1), (0, 2, 2), (1, 0, 1), (2, 1, 0))
T7 = ((0, 0, 0), (0, 0, 2), (0, 1, 2), (1, 1, 1), (2, 1, 1), (2, 1, 2), (2, 2, 2))
N7 = ((0, 0, 0), (0, 0, 1), (0, 0, 2), (0, 1, 0), (0, 2, 0), (1, 0, 0), (2, 0, 0))
FOUR = ((0, 0, 0), (1, 0, 1), (1, 1, 0), (0, 1, 1))
DISJOINT = tuple((i, i, i) for i in range(3))


def truth_table(pattern):
    laws = {tuple(3 * g + slot for g, slot in enumerate(law)) for law in pattern}
    names = sorted(set().union(*laws))
    position = {name: i for i, name in enumerate(names)}
    indices = {law: tuple(position[x] for x in law) for law in laws}
    allowed = []
    single_failures = Counter()
    for state in product((0, 1), repeat=len(names)):
        failed = [law for law, (a, b, c) in indices.items() if state[a] == state[b] == state[c]]
        if not failed:
            allowed.append(state)
        if len(failed) == 1:
            single_failures[failed[0]] += 1

    def words(triple):
        places = [position[x] for x in triple]
        return {tuple(state[i] for i in places) for state in allowed}

    constrained = {triple for triple in combinations(names, 3) if len(words(triple)) < 8}
    free_pairs = all(len(words(pair)) == 4 for pair in combinations(names, 2))
    top = {}
    if len(names) == 9:
        for state in allowed:
            word = "".join(str(int(sum(state[i:i + 3]) >= 2)) for i in (0, 3, 6))
            top.setdefault(word, ["".join(map(str, state[i:i + 3])) for i in (0, 3, 6)])
    return {
        "held_names": names,
        "assignments": 2 ** len(names),
        "allowed": len(allowed),
        "all_pairs_free": free_pairs,
        "extra_constrained_triples": sorted(constrained - laws),
        "faithful": bool(allowed) and free_pairs and constrained == laws,
        "laws_with_single_failure": len(single_failures),
        "majority_words": sorted(top) if top else None,
        "majority_000_example_by_group": top.get("000"),
    }


def eight_laws(pattern):
    # Three letter positions, using a pair changing only its designated group.
    choices = [
        next((x, y) for x, y in combinations(pattern, 2)
             if [i for i in range(3) if x[i] != y[i]] == [g])
        for g in range(3)
    ]
    laws = [tuple(tuple(letter[g] for letter in word) for g in range(3))
            for word in product(*choices)]
    slots = [sorted({law[g] for law in laws}) for g in range(3)]
    assert len(set(laws)) == 8 and all(len(row) == 2 for row in slots)
    law_indices = [tuple(2 * g + slots[g].index(x) for g, x in enumerate(law)) for law in laws]
    failures = Counter(sum(state[a] == state[b] == state[c] for a, b, c in law_indices)
                       for state in product((0, 1), repeat=6))
    assert failures[1] == 0
    return {"letter_pairs": choices, "subcollection_size": len(laws),
            "assignments_by_number_of_failures": dict(sorted(failures.items()))}


def rename(law, shift, reflect):
    a, b, c = law
    if reflect:
        a, b, c = -a, -b, 1 - c
    return tuple((slot + shift) % 3 for slot in (a, b, c))


def symmetry(max_height):
    transformations = list(product(range(3), (False, True)))
    for trans in transformations:
        assert {rename(law, *trans) for law in P6} == set(P6)
    images = {rename((0, 0, 0), *trans) for trans in transformations}
    rows = []
    partial_rows = []
    for height in range(1, max_height + 1):
        orbit = set(product(images, repeat=height))
        assert orbit == set(product(P6, repeat=height))
        # The birth round in the written account is the last position which
        # is not the persistent founder letter. The bare laws have no stamp.
        ages = Counter(max((i for i, law in enumerate(word, 1) if law != (0, 0, 0)), default=0)
                       for word in orbit)
        rows.append({"height": height, "founder_images": len(orbit),
                     "founder_images_using_same_base_renaming_at_all_positions": len(images),
                     "laws_by_recorded_birth_round": dict(sorted(ages.items()))})
        # A legal mixed-depth schedule repeatedly selects just the founder.
        # All its other laws have one nonfounder letter, at their birth depth.
        founder = ((0, 0, 0),) * height
        partial = {founder}
        for i in range(height):
            for law in P6:
                partial.add(founder[:i] + (law,) + founder[i + 1:])
        marked_law = ((0, 0, 1),) + founder[1:]
        depths_reached = set()
        for i in range(height):
            permutation = list(range(height))
            permutation[0], permutation[i] = permutation[i], permutation[0]

            def reordered(word):
                return tuple(word[pos] for pos in permutation)

            assert reordered(founder) == founder and {reordered(w) for w in partial} == partial
            depths_reached.add(reordered(marked_law).index((0, 0, 1)) + 1)
        partial_rows.append({"founder_covers": height, "held_laws": len(partial),
                             "depths_exchanged_while_fixing_the_founder": sorted(depths_reached)})
    degrees = Counter((g, val) for law in F5 for g, val in enumerate(law))
    signatures = [sorted(degrees[g, val] for g, val in enumerate(law)) for law in F5]
    return {"base_maps_preserving_all_six_laws": len(transformations),
            "independent_position_maps": rows, "partial_stage_only_the_founder_expanded": partial_rows,
            "F5_holder_counts_on_each_law": signatures}


# A connected order starting from the persistent letter. Only the presence
# of an earlier shared distinction matters for the finite schedule check.
P6_ORDER = ((0, 0), (0, 1), (1, 1), (1, 2), (2, 2), (2, 0))


def whole_cover_schedules():
    parents = P6_ORDER
    coarse = {(3 * p, 3 * q) for p, q in parents}
    children = {
        parent: [(3 * parent[0] + i, 3 * parent[1] + j) for i, j in parents]
        for parent in parents
    }
    tower = set().union(*(set(row) for row in children.values()))
    transitions = 0
    prefixes = 0
    for n in range(7):
        for expanded in combinations(parents, n):
            stage = coarse.union(*(set(children[k]) for k in expanded))
            assert len(stage) == 6 + 5 * n and stage <= tower
            # A-C and B-C pairs each determine (p,q). A-B is shared iff at
            # least two q are present for this p.
            holders = Counter(p for p, q in stage)
            assert min(holders.values()) >= 2
            for parent in parents:
                if parent in expanded:
                    continue
                trial = set(stage)
                for p, q in children[parent][1:]:
                    assert (p, q) not in trial and any(a == p or c == q for a, c in trial)
                    trial.add((p, q))
                    assert trial <= tower
                    prefixes += 1
                assert trial == stage.union(children[parent])
                transitions += 1
    partial = P6_ORDER[:3]
    law = partial[-1]
    shared_pairs = sum(p == law[0] for p, q in partial if (p, q) != law)
    assert shared_pairs == 0
    return {
        "depth": 2, "whole_cover_orders_after_first_cover": factorial(len(parents)),
        "stages_after_first_cover": 2 ** len(parents),
        "one_cover_choices_from_those_stages": transitions,
        "intermediate_births_across_choices": prefixes,
        "target_laws": len(tower),
        "early_single_birth_interleaving": {"held_p_q": partial, "newest_law_shared_pairs": shared_pairs},
        "inherited_depth_example": {"new_law_p_q": (0, 1), "depth_after_first_cover": 1,
                                    "number_of_covers_this_new_law_has_laid": 0},
    }


def descendants(previous, swap):
    current = defaultdict(set)
    for p, neighbors in previous.items():
        for q in neighbors:
            exchange = swap(p, q)
            for i, j in P6_ORDER:
                c_slot = 3 - j if exchange and j else j
                current[3 * p + i].add(3 * q + c_slot)
    return dict(current)


def top(bits):
    while len(bits) > 1:
        bits = [int(sum(bits[i:i + 3]) >= 2) for i in range(0, len(bits), 3)]
    return bits[0]


def deletion_states(stage, height):
    size = 3 ** height
    digits = list(product(range(3), repeat=height))
    checked = 0
    for p, allowed in stage.items():
        a = [0] * size
        b = [0] * size
        for s in range(size):
            if s == p:
                continue
            u, v = next((u, v) for u, v in zip(digits[p], digits[s]) if u != v)
            a[s] = int(v == (u + 1) % 3)
            b[s] = 1 - a[s]
        assert top(a) == top(b) == 0
        # Every other A,B pair already differs. Verify exactly one bad law
        # among the remaining pairs and the actual majority of all C leaves.
        for q in allowed:
            c = [int(t in allowed and t != q) for t in range(size)]
            assert [t for t in allowed if a[p] == b[p] == c[t]] == [q] and top(c) == 0
            checked += 1
    return checked


def odd_member_swaps(pilot):
    first = descendants({0: {0}}, lambda p, q: False)
    choices = 2 if pilot else 64
    index = {pair: i for i, pair in enumerate(P6_ORDER)}
    checked = 0
    for mask in range(choices):
        second = descendants(first, lambda p, q: bool(mask & (1 << index[p, q])))
        checked += deletion_states(second, 2)
    rows = []
    stage = first
    for h in range(2, 3 if pilot else 5):
        # A fixed nonuniform choice, depending on both names and the height.
        stage = descendants(stage, lambda p, q: (p + 2 * q + h) % 3 == 0)
        rows.append({"height": h, "single_deletions_read_at_the_top": deletion_states(stage, h)})
    return {"odd_choices_at_height_two": choices,
            "height_two_single_deletions_read": checked,
            "fixed_nonuniform_choice": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    patterns = {"P6": P6, "P6_without_001": P6_LESS, "four_meeting_once": FOUR,
                "disjoint_three": DISJOINT, "five_law_strict": F5, "T7": T7, "N7": N7}
    tables = {name: truth_table(pattern) for name, pattern in patterns.items()}
    assert tables["P6"]["faithful"] and len(tables["P6"]["majority_words"]) == 6
    assert tables["P6_without_001"]["faithful"] and len(tables["P6_without_001"]["majority_words"]) == 8
    assert tables["four_meeting_once"]["laws_with_single_failure"] == 4
    assert (1, 3, 6) in tables["four_meeting_once"]["extra_constrained_triples"]
    assert tables["disjoint_three"]["faithful"] and tables["disjoint_three"]["laws_with_single_failure"] == 3
    assert tables["T7"]["faithful"] and tables["N7"]["faithful"]
    out = {"truth_tables": tables, "three_slot_word_obstructions": {
        "T7": eight_laws(T7), "N7": eight_laws(N7)},
        "finished_stage_renamings": symmetry(2 if args.pilot else 5),
        "whole_cover_choices": whole_cover_schedules(),
        "odd_member_swaps": odd_member_swaps(args.pilot)}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
