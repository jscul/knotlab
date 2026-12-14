"""Study-size matched replays on fresh prefixes, independent of the study code."""

import argparse
from collections import Counter, defaultdict
import json
from itertools import product
from math import comb
from pathlib import Path
from random import Random
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from sample_engine import SEED, bitmask, make_incidence, members, menus, missing_count, pay, read_menus


def draw_pair(rng, offered, weighting="uniform", closure=0):
    if weighting == "pair":
        # Weight the complete menus by their number of unordered pairs.
        parts = sorted(set(offered.values()))
        index = rng.randrange(sum(comb(part.bit_count(), 2) for part in parts))
        for part in parts:
            count = comb(part.bit_count(), 2)
            if index < count:
                return tuple(rng.sample(list(members(part)), 2))
            index -= count
        raise AssertionError("pair draw out of range")
    population = tuple(offered)
    if weighting in ("closure", "descent") and rng.random() < 0.5:
        aimed = tuple(name for name in population if closure & (1 << name))
        population = aimed or population
    first = rng.choice(population)
    second = rng.choice(tuple(members(offered[first] ^ (1 << first))))
    return first, second


def legal(offered, pair):
    first, second = pair
    return bool(offered.get(first, 0) & (1 << second))


def grow(tape, root, way, variant):
    u1, u2, u3, u4, _, _ = root
    assert legal(read_menus(tape), (u1, u2))
    first = pay(tape, (u1, u2))
    v1, v2 = first[:2]
    if way == "A":
        pair, swaps = (u3, u4), {}
    elif variant == "B":
        pair, swaps = (u3, v1), {u4: v1, v1: u4}
    else:
        pair, swaps = (v1, v2), {u3: v1, v1: u3, u4: v2, v2: u4}
    assert legal(read_menus(tape), pair)
    second = pay(tape, pair)
    return bitmask(root + first + second), swaps


def setup(rng, prefix, variant, matched):
    tape = [SEED]
    offered = read_menus(tape)
    for _ in range(prefix):
        pay(tape, draw_pair(rng, offered))
        offered = read_menus(tape)
    root1 = tape[-1][2:]
    shared_menu = offered[root1[0]]
    others = [birth[2:] for birth in tape[1:-1]
              if bitmask(birth[2:]) & shared_menu == bitmask(birth[2:])]
    if not others:
        return None
    root2 = rng.choice(others)
    arms = [("A", "A"), ("B", "A")] if matched else list(product("AB", repeat=2))
    join = (root1[4], root2[0] if matched else root2[4])
    histories, partitions, exact_counts = [], [], []
    for way1, way2 in arms:
        branch = tape.copy()
        closure1, swaps1 = grow(branch, root1, way1, variant)
        closure2, swaps2 = (0, {}) if matched else grow(branch, root2, way2, variant)
        assert not closure1 & closure2
        swaps = swaps1 | swaps2
        assert bitmask(swaps.keys()) & ~(closure1 | closure2) == 0
        if swaps:
            # Same physical tape up to the intervention, with the internal
            # labels matched thereafter. All outside labels stay fixed.
            branch = [tuple(swaps.get(name, name) for name in row) for row in branch]
        assert legal(read_menus(branch), join)
        joint_names = pay(branch, join)
        joint_mask = bitmask(joint_names)
        assert joint_mask & (closure1 | closure2) == 0
        incidence = make_incidence(branch)
        histories.append(branch)
        partitions.append(menus(incidence))
        exact_counts.append(missing_count(incidence))
    return histories, partitions, (closure1, closure2), joint_mask, exact_counts, (root1, root2)


def pattern_name(pattern):
    if pattern in (0, 15):
        return "unchanged"
    if pattern in (3, 12):
        return "first_way_alone"
    if pattern in (5, 10):
        return "second_way_alone"
    if pattern in (6, 9):
        return "matching"
    return f"{pattern.bit_count()}_of_4"


def survey(partitions, closures, descended, joined):
    """Check all unpaid pairs and count their corner patterns exactly.

    We group names with identical full menus in all four corners. On this
    group, the other name's membership in the four menus determines the
    pattern. Counting ordered choices and removing self pairs recovers
    every unordered pair, including those outside both closures.
    """
    a, b, c, d = partitions if len(partitions) == 4 else (partitions[0], partitions[0],
                                                         partitions[1], partitions[1])
    assert a.keys() == b.keys() == c.keys() == d.keys(), "unpaid name matching"
    available = bitmask(a)
    first_closure, second_closure = closures
    outside1, outside2 = available & ~first_closure, available & ~second_closure
    outside_both = outside1 & outside2
    groups = defaultdict(list)
    for name, menu in a.items():
        groups[(menu, b[name], c[name], d[name])].append(name)

    counts = Counter({"unchanged": 0, "first_way_alone": 0, "second_way_alone": 0,
                      "1_of_4": 0, "3_of_4": 0, "matching": 0})
    raw_patterns = Counter({15: -len(a)})  # one self-pair per unpaid name
    witness = None
    for signature, group in groups.items():
        group_mask = bitmask(group)
        aa, ab, ba, bb = signature
        change1 = (aa ^ ba) | (ab ^ bb)
        change2 = (aa ^ ab) | (ba ^ bb)
        change = change1 | change2
        # L4 at each fixed setting of the other intervention. Restricting
        # both arguments is material: a closure name can lose an outside mate.
        if group_mask & outside1:
            assert not change1 & outside1, ("L4 first closure", group, signature)
        if group_mask & outside2:
            assert not change2 & outside2, ("L4 second closure", group, signature)
        if group_mask & outside_both:
            assert not change & outside_both, ("corollary on the outside roster", group, signature)
        if group_mask & ~(descended[0] | descended[1]) & available:
            assert not change & ~(descended[0] | descended[1]), ("outside both descents", group, signature)

        cross = 0
        if group_mask & first_closure:
            cross |= second_closure
        if group_mask & second_closure:
            cross |= first_closure
        # A Boolean table factors into one predicate per intervention iff
        # these diagonal products coincide. This excludes the 3-of-4 case
        # for cross-closure pairs as well as either matching pattern.
        assert not ((aa & bb) ^ (ab & ba)) & cross, ("L5 cross-closure AND", group, signature)
        assert not change1 & change2 & ~cross, ("L5 only cross-closure gating", group, signature)

        if change:
            counts["outside_name_stages_with_changed_full_menu"] += (group_mask & outside_both).bit_count()
            counts["join_name_stages_with_changed_full_menu"] += (group_mask & joined).bit_count()
            counts["both_descents_name_stages_with_changed_full_menu"] += (group_mask & descended[0] & descended[1]).bit_count()
            if group_mask & joined and witness is None:
                name = next(members(group_mask & joined))
                partner = next(members(change))
                witness = {"join_name": name, "partner": partner,
                           "pair_legality_AA_AB_BA_BB": [bool(mask & (1 << partner)) for mask in signature]}

        # Divide the other-name roster successively by its four memberships.
        pattern_sets = {0: available}
        for corner, menu_mask in enumerate(signature):
            split = {}
            for pattern, candidates in pattern_sets.items():
                offered = candidates & menu_mask
                if offered:
                    split[pattern | (1 << corner)] = offered
                if candidates ^ offered:
                    split[pattern] = candidates ^ offered
            pattern_sets = split
        for pattern, candidates in pattern_sets.items():
            raw_patterns[pattern] += len(group) * candidates.bit_count()

    assert all(count % 2 == 0 and count >= 0 for count in raw_patterns.values())
    assert sum(raw_patterns.values()) == len(a) * (len(a) - 1)
    for pattern, count in raw_patterns.items():
        counts[pattern_name(pattern)] += count // 2
    assert counts["matching"] == counts["3_of_4"] == 0, counts
    assert sum(counts[k] for k in ("unchanged", "first_way_alone", "second_way_alone", "1_of_4")) == comb(len(a), 2)
    counts["pairs"] = comb(len(a), 2)
    counts["cross_closure_pairs"] = (first_closure & available).bit_count() * (second_closure & available).bit_count()
    counts["outside_both_pairs"] = comb(outside_both.bit_count(), 2)
    largest = max(set(a.values()), key=lambda part: (part.bit_count(), part))
    counts["both_descents_outside_largest_menu"] = (descended[0] & descended[1] & available & ~largest).bit_count()
    counts["join_names_outside_largest_menu"] = (joined & available & ~largest).bit_count()
    return counts, witness


def run(seed, trials, prefix, follow, variant, weighting, matched):
    started = perf_counter()
    rng = Random(seed)
    at_join, at_end, stages, outcomes, skipped_patterns = (Counter() for _ in range(5))
    trial_records = []
    join_witness = None
    for trial in range(trials):
        prepared = setup(rng, prefix, variant, matched)
        if prepared is None:
            outcomes["no_second_untouched_six"] += 1
            trial_records.append({"trial": trial, "outcome": "no_second_untouched_six"})
            continue
        histories, partitions, closures, joined, readings, roots = prepared
        descended = (closures[0] | joined, (closures[1] | joined) if not matched else 0)
        setup_counts, _ = survey(partitions, closures, descended, joined)
        assert setup_counts["pairs"] == setup_counts["unchanged"], ("join menus changed", seed, trial)
        at_join.update(setup_counts)
        stages.update(setup_counts)
        if len(set(readings)) > 1:
            outcomes["join_missing_word_counts_differ"] += 1
        first_difference, draws_skipped, accepted, differing_stages = None, 0, 0, 0
        final_counts = setup_counts
        for attempt in range(1, follow + 1):
            targeted = descended if weighting == "descent" else closures
            pair = draw_pair(rng, partitions[0], weighting, targeted[0] | targeted[1])
            legality = tuple(legal(offered, pair) for offered in partitions)
            if not all(legality):
                draws_skipped += 1
                skipped_patterns["".join(map(str, map(int, legality)))] += 1
                continue
            freshes = [pay(history, pair) for history in histories]
            assert all(fresh == freshes[0] for fresh in freshes)
            fresh_mask, paid_mask = bitmask(freshes[0]), bitmask(pair)
            closures = tuple(closure | fresh_mask if paid_mask & closure == paid_mask else closure
                             for closure in closures)
            descended = tuple(descent | fresh_mask if paid_mask & descent else descent
                              for descent in descended)
            assert closures[0] & closures[1] == 0 and all(not closure & joined for closure in closures)
            partitions = [read_menus(history) for history in histories]
            accepted += 1
            try:
                final_counts, witness = survey(partitions, closures, descended, joined)
            except AssertionError as error:
                raise AssertionError((seed, trial, attempt, error.args, histories)) from error
            stages.update(final_counts)
            if final_counts["pairs"] != final_counts["unchanged"]:
                differing_stages += 1
                if first_difference is None:
                    first_difference = {"accepted_birth": accepted, "attempt": attempt}
            if witness is not None and join_witness is None:
                join_witness = witness | {"trial": trial, "accepted_birth": accepted,
                                           "attempt": attempt, "roots": roots,
                                           "common_prefix": [row[:2] for row in histories[0][1:prefix + 1]],
                                           "common_follow_to_witness": [row[:2] for row in histories[0][-accepted:]]}
        at_end.update(final_counts)
        outcomes["completed"] += 1
        outcomes["checked_stages"] += accepted + 1
        outcomes["accepted_follow_births"] += accepted
        outcomes["draws_skipped"] += draws_skipped
        outcomes["stages_with_changed_pairs"] += differing_stages
        if first_difference is not None:
            outcomes["trials_with_changed_pairs"] += 1
        trial_records.append({"trial": trial, "first_difference": first_difference,
                              "draws_skipped": draws_skipped, "accepted_follow_births": accepted,
                              "differing_stages": differing_stages, "names_at_end": len(partitions[0]),
                              "join_missing_word_counts": readings, "at_end": dict(final_counts)})
    return {"seed": seed, "trials": trials, "prefix": prefix, "follow_draws_per_completed_trial": follow,
            "variant": variant, "weighting": weighting, "matched": matched, "outcomes": dict(outcomes),
            "corners": ["A", variant] if matched else ["AA", f"A{variant}", f"{variant}A", variant * 2],
            "at_join": dict(at_join), "at_end": dict(at_end), "all_checked_stages": dict(stages),
            "skipped_draw_patterns": dict(skipped_patterns), "join_witness": join_witness,
            "elapsed_seconds": perf_counter() - started,
            "peak_kib": getrusage(RUSAGE_SELF).ru_maxrss, "trial_records": trial_records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--trials", type=int, required=True)
    parser.add_argument("--prefix", type=int, required=True)
    parser.add_argument("--follow", type=int, default=40)
    parser.add_argument("--variant", choices=("B", "C"), default="B")
    parser.add_argument("--weighting", choices=("uniform", "closure", "descent", "pair"), default="uniform")
    parser.add_argument("--matched", action="store_true")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    assert args.prefix >= 2 and args.trials > 0 and args.follow >= 0
    assert Path(args.output).name == args.output and args.output.startswith("sample_") and args.output.endswith(".json")
    result = run(args.seed, args.trials, args.prefix, args.follow, args.variant, args.weighting, args.matched)
    path = Path(__file__).with_name(args.output)
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("trial_records", "join_witness")}))


if __name__ == "__main__":
    main()
