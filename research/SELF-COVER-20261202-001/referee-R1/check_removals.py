"""Rebuild and count the synchronous P6 and F5 removal controls."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
import random

import networkx as nx

from check_variants import gate
from cover_rule import (
    FOUNDER, PATTERNS, Stage, faithful, named_laws, ordered_cover, power,
    read_blocks, registered_faithful, schedule_births,
)


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
DATASETS = (
    ("P6", "match", 2, range(1, 101)),
    ("P6", "match", 3, range(1, 21)),
    ("P6", "roles", 2, range(1, 101)),
    ("P6", "roles", 3, range(1, 21)),
    ("P6", "oddswap", 2, range(1, 101)),
    ("P6", "oddswap", 3, range(1, 11)),
    ("F5", "match", 2, range(1, 101)),
    ("F5", "match", 3, range(1, 11)),
    ("F5", "roles", 2, range(1, 101)),
    ("F5", "roles", 3, range(1, 11)),
    ("P6", "rotate", 3, (0,)),
    ("P6", "shared", 2, (0,)),
    ("P6", "shared", 3, (0,)),
    ("P6", "shared/order", 3, range(1, 4)),
    ("F5", "shared", 2, (0,)),
    ("P6", "order", 2, range(1, 101)),
    ("P6", "order", 3, range(1, 21)),
)


def choose_proposals(stage, pattern, variant, round_number, rng, explicit_odds=None):
    parents = list(stage.laws)
    parts = set(variant.split("/"))
    pair_counts = Counter(pair for law in parents for pair in combinations(law, 2))
    shared = {}
    if "shared" in parts and round_number > 1:
        for law in parents:
            shared[law] = [pair for pair in combinations(law, 2) if pair_counts[pair] > 1]
        unreadable = Counter(len(pairs) for pairs in shared.values())
        if set(unreadable) != {1}:
            return None, None, {"shared_pair_counts": dict(sorted(unreadable.items()))}

    proposals = {}
    counters = Counter()
    if "order" in parts:
        rng.shuffle(parents)
        counters["cover_order_changed"] = parents != stage.laws
    choices = iter(explicit_odds) if explicit_odds is not None else None
    pair_cover_count = Counter()
    odds = {}
    cover = ordered_cover(pattern)

    for parent_number, law in enumerate(parents, start=1):
        by_group = tuple(sorted(law, key=stage.groups.__getitem__))
        places = by_group
        if "shared" in parts:
            if round_number == 1:
                places = law
            else:
                pair, = shared[law]
                odd, = set(law) - set(pair)
                places = (*pair, odd)
                counters["odds_read"] += 1
        elif "roles" in parts and law != FOUNDER:
            if choices is None:
                places = tuple(rng.sample(law, 3))
            else:
                group = next(choices)
                places = tuple(x for i, x in enumerate(by_group) if i != group) + (by_group[group],)
            counters["roles_drawn"] += 1
        elif "rotate" in parts:
            group = (round_number + 1) % 3
            places = tuple(x for i, x in enumerate(by_group) if i != group) + (by_group[group],)
        odds[law] = places[-1]
        counters["odd_differs_from_written_group"] += places[-1] != by_group[-1]

        swaps = {}
        if "match" in parts:
            swaps = {x: rng.random() < 0.5 for x in places}
        if "oddswap" in parts:
            swaps = {places[-1]: rng.random() < 0.5}
        counters["covers_with_member_swaps"] += any(swaps.values())
        pair = by_group[:2]
        pair_cover_count[pair] += 1
        local_order = list(cover)
        if "order" in parts:
            rng.shuffle(local_order)
            counters["law_orders_changed"] += local_order != cover
        for local_birth, slots in enumerate(local_order, start=1):
            members = []
            for role, (name, slot) in enumerate(zip(places, slots)):
                slot -= 3 * role
                if slot and swaps.get(name, False):
                    slot = 3 - slot
                members.append(stage.member(name, slot, round_number))
            birth = tuple(sorted(members))
            proposals.setdefault(birth, {
                "parent": law,
                "parent_number": parent_number,
                "cover_on_matched_pair": pair_cover_count[pair],
                "within_cover_birth": local_birth,
            })
    return proposals, odds, dict(counters)


def pair_signature(laws):
    pair_counts = Counter(pair for law in laws for pair in combinations(sorted(law), 2))
    return Counter(tuple(sorted(pair_counts[p] for p in combinations(sorted(law), 2))) for law in laws)


def incidence(laws, shared_pair_holders=None):
    relation = nx.Graph()
    if shared_pair_holders is None:
        for i, law in enumerate(laws):
            relation.add_node(("k", i), kind="k")
            for x in law:
                relation.add_node(("d", x), kind="d")
                relation.add_edge(("k", i), ("d", x))
        return relation

    # With names erased, the unique shared pair of each law is still known.
    # Compress those pairs if they partition the distinctions they hold.
    pair_counts = Counter(pair for law in laws for pair in combinations(sorted(law), 2))
    paired = {}
    odd_members = set()
    for law in laws:
        pair, = (p for p in combinations(sorted(law), 2) if pair_counts[p] == shared_pair_holders)
        odd, = set(law) - set(pair)
        odd_members.add(odd)
        for x in pair:
            if paired.setdefault(x, pair) != pair:
                return incidence(laws)
        relation.add_node(("p", pair), kind="p")
        relation.add_node(("d", odd), kind="d")
        relation.add_edge(("p", pair), ("d", odd))
    if odd_members.intersection(paired):
        return incidence(laws)
    return relation


def incidence_renaming(left, right):
    """Refine the distinction and law types before asking for a renaming."""
    relations = (left, right)
    colors = [nx.get_node_attributes(relation, "kind") for relation in relations]
    while True:
        if Counter(colors[0].values()) != Counter(colors[1].values()):
            return False
        previous_count = len(set(colors[0].values()))
        palette = {}
        refined = []
        for relation, old in zip(relations, colors):
            new = {}
            for name in relation:
                signature = (old[name], *sorted(old[other] for other in relation[name]))
                new[name] = palette.setdefault(signature, len(palette))
            refined.append(new)
        colors = refined
        if len(palette) == previous_count:
            break
    for relation, values in zip(relations, colors):
        nx.set_node_attributes(relation, values, "color")
    return nx.vf2pp_is_isomorphic(left, right, node_label="color")


def renaming(laws, target, recipe, rounds):
    if len(laws) != len(target) or pair_signature(laws) != pair_signature(target):
        return False
    multiplicity = 2 ** rounds if recipe == "P6" else None
    return incidence_renaming(incidence(laws, multiplicity), incidence(target, multiplicity))


def replay(recipe, variant, rounds, seed, *, explicit_odds=None, oracle=False):
    stage = Stage()
    rng = random.Random(seed)
    reading = None
    first = None
    unavailable = None
    by_name = False
    renamed = None
    rows = []
    prior_odds = {}
    for round_number in range(1, rounds + 1):
        roster, odds, counters = choose_proposals(
            stage, PATTERNS[recipe], variant, round_number, rng, explicit_odds if round_number == 2 else None,
        )
        if roster is None:
            unavailable = {"round": round_number, **counters}
            break
        scheduled, waits, stalls = schedule_births(stage.laws, roster)
        previous = set(odds) & set(prior_odds)
        row = {
            "round": round_number, "scheduled": len(scheduled),
            "reads": 0, "accepted": 0, "waits": waits, "stalls": stalls,
            "sat_reads_of_unheld_triples": 0, "reads_with_sat_checks": 0,
            "parents_already_covered": len(previous),
            "odd_changed_on_already_covered": sum(odds[law] != prior_odds[law] for law in previous),
            **counters,
        }
        reached_covers = set()
        if "roles" in variant.split("/"):
            row["role_draws_on_already_covered"] = len(previous - {FOUNDER})
        prior_odds = odds
        for birth_number, birth in enumerate(scheduled, start=1):
            ungrouped = [*stage.laws, birth]
            forced, checked = gate(ungrouped, stage.groups)
            reached_covers.add(roster[birth]["parent_number"])
            row["reads"] += 1
            row["sat_reads_of_unheld_triples"] += checked
            row["reads_with_sat_checks"] += checked > 0
            if oracle and (forced or birth_number == len(scheduled)):
                general = registered_faithful if round_number < 3 else faithful
                assert bool(not forced) == general(ungrouped), (recipe, variant, seed, round_number, birth_number)
            if forced:
                first = {"round": round_number, "birth": birth_number,
                         "implied_unheld": forced, "refused_proposal": birth, **roster[birth]}
                break
            stage.register(birth, round_number)
            row["accepted"] += 1
        row["covers_with_a_prefix_read"] = len(reached_covers)
        rows.append(row)
        if first or stalls:
            break
    completed = len(rows) == rounds and first is None and unavailable is None and rows[-1]["stalls"] == 0
    if completed:
        target = power(PATTERNS[recipe], rounds)
        by_name = named_laws(stage, rounds) == target
        if rounds <= 2 or by_name:
            renamed = by_name or renaming(stage.laws, target, recipe, rounds)
        reading = read_blocks(stage, rounds)
    return {
        "seed": seed, "rounds": rows, "completed": completed, "accepted_laws": len(stage.laws),
        "first_refusal": first, "shared_pair_unreadable": unavailable, "by_name": by_name,
        "up_to_renaming": renamed, "strict": None if reading is None else reading["strict"],
        "laws_needed": None if reading is None else reading["laws_needed"],
    }


def summarize(rows, rounds):
    firsts = [row["first_refusal"] for row in rows if row["first_refusal"]]
    needed = [row["laws_needed"] for row in rows if row["completed"] and row["laws_needed"] is not None]
    opportunity = {}
    for number in range(1, rounds + 1):
        observations = [r for row in rows for r in row["rounds"] if r["round"] == number]
        opportunity[number] = {
            "runs_reached": len(observations),
            "runs_finished": sum(r["reads"] == r["scheduled"] == r["accepted"] and not r["stalls"]
                                 for r in observations),
            "prefixes_read": sum(r["reads"] for r in observations),
            "prefixes_accepted": sum(r["accepted"] for r in observations),
            "covers_with_a_prefix_read": sum(r["covers_with_a_prefix_read"] for r in observations),
            "prefixes_with_sat_checks": sum(r["reads_with_sat_checks"] for r in observations),
            "unheld_triples_sat_checks": sum(r["sat_reads_of_unheld_triples"] for r in observations),
            "runs_where_a_law_waited": sum(r["waits"] > 0 for r in observations),
            "runs_with_a_stall": sum(r["stalls"] > 0 for r in observations),
            "runs_where_cover_order_changed": sum(r.get("cover_order_changed", False) for r in observations),
            "runs_where_odd_differs_from_written_group": sum(r["odd_differs_from_written_group"] > 0
                                                             for r in observations),
            "runs_where_odd_changed_for_a_previously_covered_knot": sum(r["odd_changed_on_already_covered"] > 0
                                                                        for r in observations),
            "odd_roles_read_from_shared_pairs": sum(r.get("odds_read", 0) for r in observations),
            "planned_odd_role_draws_on_previously_covered_knots": sum(
                r.get("role_draws_on_already_covered", 0) for r in observations
            ),
            "runs_where_at_least_one_cover_swapped_members": sum(r["covers_with_member_swaps"] > 0
                                                                 for r in observations),
        }
    return {
        "seeds": [r["seed"] for r in rows],
        "prefixes_read": sum(r["reads"] for row in rows for r in row["rounds"]),
        "runs_with_waits": sum(any(r["waits"] for r in row["rounds"]) for row in rows),
        "finished": sum(r["completed"] for r in rows),
        "last_round_entrants": [r["seed"] for r in rows if len(r["rounds"]) == rounds],
        "strict": sum(r["strict"] is True for r in rows),
        "strictness_read": sum(r["strict"] is not None for r in rows),
        "by_name": sum(r["by_name"] for r in rows),
        "up_to_renaming": {
            "equal": sum(r["up_to_renaming"] is True for r in rows),
            "tested": sum(r["up_to_renaming"] is not None for r in rows),
        },
        "laws_needed_range_among_completions": [min(needed), max(needed)] if needed else None,
        "first_refusals": dict(sorted(Counter(f"round {f['round']} birth {f['birth']}" for f in firsts).items())),
        "first_refusals_per_seed": {
            r["seed"]: r["first_refusal"] for r in rows if r["first_refusal"]
        },
        "unreadable_shared_pairs": [r["shared_pair_unreadable"] for r in rows if r["shared_pair_unreadable"]],
        "opportunities_by_round": opportunity,
    }


def check_records(recipe, variant, rounds, replayed):
    paths = sorted(OUT.glob(f"ingredients_{variant}_{recipe}_r{rounds}_*.json")) if "/" not in variant else []
    if recipe == "P6" and variant in {"match", "roles", "order"}:
        paths.append(OUT / f"variants_{variant}_r{rounds}.json")
    checks = {}
    for path in paths:
        raw = json.loads(path.read_text())
        rows = [row for row in raw["runs"] if row["seed"] in replayed]
        assert len({row["seed"] for row in raw["runs"]}) == raw["seeds"]
        later_raw_refusals = 0
        for row in rows:
            fresh = replayed[row["seed"]]
            refusal = fresh["first_refusal"]
            reached = sum(r["accepted"] == r["scheduled"] and not r["stalls"] for r in fresh["rounds"])
            assert row["rounds completed faithful"] == reached, (path, row, fresh)
            # The old log counts the refused proposal and may sample prefixes.
            refusal_stage_size = fresh["accepted_laws"] + bool(refusal)
            if "first refusal" in row or not refusal:
                assert row["knots"] == refusal_stage_size, (path, row, fresh)
            else:
                assert row["knots"] >= refusal_stage_size, (path, row, fresh)
                later_raw_refusals += row["knots"] > refusal_stage_size
            assert row["strict"] == fresh["strict"], (path, row, fresh)
            assert row["laws needed at the top"] == fresh["laws_needed"], (path, row, fresh)
            if "first refusal" in row:
                first = [refusal["round"], refusal["birth"]] if refusal else None
                assert row["first refusal"] == first, (path, row, fresh)
                assert row["equals R^r by name"] == fresh["by_name"], (path, row, fresh)
                if row["isomorphic to R^r"] is not None:
                    assert row["isomorphic to R^r"] == bool(fresh["up_to_renaming"]), (path, row, fresh)
            else:
                assert row["equals P6^r"] == fresh["by_name"], (path, row, fresh)
                assert row["waited"] == sum(r["waits"] for r in fresh["rounds"]), (path, row, fresh)
                assert row["never legal"] == sum(r["stalls"] for r in fresh["rounds"]), (path, row, fresh)
                assert row["every read prefix faithful"] == (refusal is None), (path, row, fresh)
        checks[path.name] = {
            "seeds_in_record": len(raw["runs"]), "seeds_replayed": len(rows),
            "original_cadence_if_saved": raw.get("check every"),
            "strict_completions_recount": sum(row["strict"] is True for row in raw["runs"]),
            "faithful_completions_recount": sum(row["rounds completed faithful"] == rounds for row in raw["runs"]),
            "first_refusals_fresh_at_smaller_stage_size": later_raw_refusals,
        }
    if (recipe, variant, rounds) == ("P6", "shared/order", 3):
        path = OUT / "log2_ingredients.py_shared_order_3_1_3_1_P6.log"
        assert all(row["completed"] and row["by_name"] and row["strict"] for row in replayed.values())
        if not path.is_file():
            checks[path.name] = {"comparison": "local console log unavailable"}
            return checks
        raw, _ = json.JSONDecoder().raw_decode(path.read_text().lstrip())
        assert raw["seeds"] == raw["reached the last round with every read prefix faithful"]
        assert raw["seeds"] == raw["equal to R^r by name"] == raw["strict at the last round"]
        checks[path.name] = {
            "seeds_in_record": raw["seeds"], "seeds_replayed": len(replayed),
            "original_cadence_if_saved": raw["check every"], "strict_completions_recount": raw["seeds"],
            "faithful_completions_recount": raw["seeds"],
        }
    return checks


def local_match_census():
    """Read every prefix for each six-bit choice on one held pair."""
    covers = [tuple(slot % 3 for slot in law) for law in ordered_cover(PATTERNS["P6"])]
    groups = {x: min(x // 3, 2) for x in range(12)}
    firsts = Counter()
    forced_counts = Counter()
    for bits in product((0, 1), repeat=6):
        laws = [(0, 3, 6), (0, 3, 9)]
        first = None
        for index, offsets in enumerate(((0, 3, 6), (0, 3, 9))):
            cover_bits = bits[3 * index:3 * index + 3]
            for local, slots in enumerate(covers, start=1):
                laws.append(tuple(base + (3 - slot if slot and flipped else slot)
                                  for base, slot, flipped in zip(offsets, slots, cover_bits)))
                forced, _ = gate(laws, groups)
                if forced:
                    first = index * len(covers) + local
                    forced_counts[len(forced)] += 1
                    break
            if first is not None:
                break
        firsts["survive" if first is None else first] += 1
        assert (first is None) == ((bits[0] ^ bits[1]) == (bits[3] ^ bits[4])), bits

    assert firsts == Counter({9: 32, "survive": 32}), firsts
    # Components for different held pairs can share an odd distinction.
    # Set each other component's two matched groups to opposite constants
    # to satisfy their laws for every value of the odd distinctions.
    # The local faithfulness tests therefore compose independently.
    survive = firsts["survive"]
    first_bad, = [birth for birth in firsts if isinstance(birth, int)]
    refuse = firsts[first_bad]
    choices = refuse + survive
    return {
        "weighting": "Independent fair swaps of the two new members at each of three places of each covering knot.",
        "round_one_choices_equivalent_by_renaming": 8,
        "local_two_cover_choices": choices,
        "local_pass": survive,
        "local_refusal_birth": first_bad,
        "local_refusals": refuse,
        "number_of_unheld_implied_triples_at_refusal": dict(forced_counts),
        "round_two_choices_after_a_fixed_first_cover": choices ** 3,
        "round_two_survive": survive ** 3,
        "round_two_survival_probability": "1/8",
        "round_two_first_refusals": {
            first_bad + 10 * previous: survive ** previous * refuse * choices ** (2 - previous)
            for previous in range(3)
        },
        "round_three_under_the_same_weighting": {
            "matched_pairs_after_surviving_round_two": 9,
            "covers_per_matched_pair": 4,
            "conditional_survival_probability": "1/134217728",
            "survival_probability_across_rounds_two_and_three": "1/1073741824",
            "argument": (
                "All four matching parities must agree independently on each of nine held pairs. "
                "Agreement leaves only mutually exclusive matched rows. Any disagreement gives four laws meeting "
                "once each on the exchanged rows, using a common odd member in each cover. Their implied unheld "
                "triples use a matching from one cover and an odd member from the other."
            ),
        },
    }


def exact_odd_role_census(smoke):
    choices = product(range(3), repeat=5)
    if smoke:
        choices = [next(choices), (2, 2, 2, 2, 2)]
    counts = Counter()
    for odds in choices:
        row = replay("P6", "roles", 2, 0, explicit_odds=odds)
        counts.update({key: int(bool(row[key])) for key in ("completed", "strict", "by_name", "up_to_renaming")})
        counts["choices"] += 1
    if not smoke:
        assert counts == {"completed": 243, "strict": 243, "by_name": 1, "up_to_renaming": 1, "choices": 243}
    return dict(counts)


def swap_new_member(slot, flip):
    return 3 - slot if flip and slot else slot


def matching_laws(omissions):
    return {
        (3 * matched + row, 9 + 3 * matched + row, 18 + 3 * odd + slot)
        for (matched, odd), missing in omissions.items()
        for row, excluded in enumerate(missing)
        for slot in range(3) if slot != excluded
    }


def round_two_matching_classes():
    """Count renaming classes of the surviving matched covers.

    The agreeing match on each pair of blocks can be named alike. This
    leaves independent swaps of the matched rows and the odd members for
    each of six covers. A law in each row holds two of three odd members.
    The omitted members give a permutation from rows to odd slots.
    Renaming the slots in successive blocks makes five maps identity.
    The remaining map is the closed product, up to conjugation.
    """
    holders = [(a, c - 6) for a, _, c in PATTERNS["P6"]]
    maps = {
        (rows, odd): tuple(swap_new_member((swap_new_member(row, rows) + 2) % 3, odd) for row in range(3))
        for rows, odd in product((False, True), repeat=2)
    }
    matched_counts = Counter()
    odd_counts = Counter()
    representatives = {}
    for choices in product(maps, repeat=6):
        omissions = {pair: maps[choice] for pair, choice in zip(holders, choices)}
        image = []
        for start in range(3):
            row = start
            for matched in (0, 2, 1):
                odd_slot = omissions[matched, matched][row]
                row = omissions[(matched - 1) % 3, matched].index(odd_slot)
            image.append(row)
        fixed = sum(x == y for x, y in enumerate(image))
        matched_counts[fixed] += 1
        if all(not rows for rows, _ in choices):
            odd_counts[fixed] += 1
        representatives.setdefault(fixed, omissions)

    # Test that the three class representatives also differ under unrestricted
    # renamings of distinctions, which need not preserve the written blocks.
    target = power(PATTERNS["P6"], 2)
    law_sets = {fixed: matching_laws(record) for fixed, record in representatives.items()}
    for fixed, laws in law_sets.items():
        assert renaming(laws, target, "P6", 2) == (fixed == 3)
    assert not renaming(law_sets[0], law_sets[1], "P6", 2)
    return {
        "weighting": "Uniform independent swaps at each place, conditioned on matching surviving round 2.",
        "class_names": {"0": "three-cycle", "1": "exchange of two slots", "3": "the original tower"},
        "normalized_choices_by_fixed_points": dict(sorted(matched_counts.items())),
        "member_swap_choices_by_fixed_points": {key: 8 * count for key, count in sorted(matched_counts.items())},
        "odd_swap_only_choices_by_fixed_points": dict(sorted(odd_counts.items())),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="run two seeds per row and cross-check selected prefixes")
    parser.add_argument("--output", type=Path, default=HERE / "removal_counts.json")
    args = parser.parse_args()
    result = {"scope": "Synchronous P6 and F5 removal controls", "fresh_every_reached_prefix_read": True,
              "datasets": {}, "exact_round_two_matching": local_match_census(),
              "exact_round_two_matching_classes": round_two_matching_classes()}
    for recipe, variant, rounds, seeds in DATASETS:
        seeds = list(seeds)
        if args.smoke:
            seeds = seeds[:2]
        rows = [replay(recipe, variant, rounds, seed, oracle=args.smoke and seed == seeds[0]) for seed in seeds]
        key = f"{recipe} {variant} round {rounds}"
        row = summarize(rows, rounds)
        row["records"] = check_records(recipe, variant, rounds, {r["seed"]: r for r in rows})
        if recipe == "P6" and variant == "match" and rounds == 2:
            assert all(r["first_refusal"]["cover_on_matched_pair"] == 2
                       and r["first_refusal"]["within_cover_birth"] == 4
                       for r in rows if r["first_refusal"])
        result["datasets"][key] = row
        print(key, row["finished"], "/", len(rows), flush=True)
    result["exact_round_two_odd_roles"] = exact_odd_role_census(args.smoke)
    args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
