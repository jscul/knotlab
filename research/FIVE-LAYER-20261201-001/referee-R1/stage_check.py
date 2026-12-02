"""Replay the final-stage controls and check the take count and chronology."""

import argparse
import itertools
import json
import random
import resource
import sys
import time
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CENSUS = ROOT / "research/FORBID-EDITS-20261126-001/starts.json"
ENGINE = (
    ROOT / "experiments/PARTS-MEET-AGAIN-20261124-001A"
    / "PARTS-MEET-AGAIN-20261124-001A-E001_meet_again"
)
sys.path.insert(0, str(ENGINE))
import pm


SEED = 20261203
RUNS = 300
HORIZONS = (3, 4, 5, 6, 8)
FORMS = ("FLOOR0", "FLOOR1")


def start_laws(entry):
    """Decode the census order of shared distinctions, then loose ones."""
    size, meetings, loose = entry
    laws = [[] for _ in range(size)]
    next_distinction = 0
    for first, second, multiplicity in meetings:
        for _ in range(multiplicity):
            laws[first].append(next_distinction)
            laws[second].append(next_distinction)
            next_distinction += 1
    for law, count in zip(laws, loose):
        law.extend(range(next_distinction, next_distinction + count))
        next_distinction += count
    return laws


def holder_counts(laws):
    return Counter(distinction for law in laws for distinction in law)


def excess_holdings(holders):
    return sum(max(count - 2, 0) for count in holders.values())


def blocked_laws(laws, holders):
    return [law for law in laws if sum(holders[d] >= 3 for d in law) >= 2]


def peel_in_batches(laws):
    """Removing all eligible laws together preserves every later eligibility."""
    batches = 0
    while laws:
        remaining = blocked_laws(laws, holder_counts(laws))
        if len(remaining) == len(laws):
            return False, batches
        laws = remaining
        batches += 1
    return True, batches


def law_collection_key(laws):
    return tuple(sorted(tuple(sorted(law)) for law in laws))


def can_add_in_order(laws):
    previous = Counter()
    for law in laws:
        if sum(previous[d] >= 2 for d in law) > 1:
            return False
        previous.update(law)
    return True


def panel_counts(selections):
    counts = Counter()
    sizes = Counter()
    arities = Counter()
    slack = Counter()
    initially_blocked = Counter()
    peel_batches = Counter()
    for laws in selections:
        size = len(laws)
        sizes[size] += 1
        arities.update(map(len, laws))
        counts["selections"] += 1
        counts["only_three_place_laws"] += all(len(law) == 3 for law in laws)
        holders = holder_counts(laws)
        excess = excess_holdings(holders)
        counts["excess_holdings"] += excess
        counts["at_least_one_third_or_later_holding"] += excess > 0
        counts["at_least_two_distinctions_with_three_holders"] += (
            sum(count >= 3 for count in holders.values()) >= 2
        )

        remaining_budget = size - 2 - excess
        counts["c1_literal_violations"] += remaining_budget < 0
        counts["c1_violations_in_domain"] += size >= 2 and remaining_budget < 0
        counts["c1_applicable"] += size >= 2
        counts["c1_can_reject_at_this_size"] += size >= 3
        counts["c1_equality_at_size_three_or_larger"] += size >= 3 and remaining_budget == 0
        if size >= 2:
            slack[remaining_budget] += 1
        counts["three_place_formula_violations"] += (
            sum(min(count, 2) for count in holders.values()) < 2 * size + 2
        )

        blocked = len(blocked_laws(laws, holders))
        initially_blocked[blocked] += 1
        counts["c2_can_reject_at_this_size"] += size >= 3
        counts["c2_at_least_one_initially_blocked"] += blocked >= 1
        counts["c2_at_least_three_initially_blocked"] += blocked >= 3
        passes, batches = peel_in_batches(laws)
        counts["c2_pass"] += passes
        peel_batches[batches] += 1

    return {
        **counts,
        "selection_sizes": dict(sorted(sizes.items())),
        "law_arities": dict(sorted(arities.items())),
        "c1_unused_budget": dict(sorted(slack.items())),
        "c2_initially_blocked_laws": dict(sorted(initially_blocked.items())),
        "c2_removal_batches": dict(sorted(peel_batches.items())),
    }


def four_law_parity_covers(ternary_laws):
    """Find four laws whose six pairwise meetings use six distinct distinctions."""
    covers = []
    for indices in itertools.combinations(range(len(ternary_laws)), 4):
        distinctions = set()
        for first, second in itertools.combinations(indices, 2):
            shared = ternary_laws[first] & ternary_laws[second]
            if len(shared) != 1:
                break
            distinctions.update(shared)
        else:
            if len(distinctions) == 6:
                covers.append(frozenset(indices))
    return covers


def carrier_opportunities(stages):
    counts = Counter()
    law_counts = Counter()
    distinction_counts = Counter()
    cover_counts = Counter()
    for laws in stages:
        complete = [frozenset(law) for law in laws if len(law) == 3]
        distinct_complete = tuple(dict.fromkeys(complete))
        distinctions = set().union(*distinct_complete)
        law_counts[len(distinct_complete)] += 1
        distinction_counts[len(distinctions)] += 1
        covers = four_law_parity_covers(distinct_complete)
        cover_counts[len(covers)] += 1
        disjoint_covers = any(first.isdisjoint(second) for first, second in itertools.combinations(covers, 2))

        enough_laws = len(distinct_complete) >= 22
        enough_distinctions = len(distinctions) >= 23
        counts["stages"] += 1
        counts["with_at_least_22_three_place_law_instances"] += len(complete) >= 22
        counts["with_duplicate_three_place_laws"] += len(complete) > len(distinct_complete)
        counts["with_at_least_22_distinct_three_place_laws"] += enough_laws
        counts["with_at_least_23_distinctions_in_three_place_laws"] += enough_distinctions
        counts["with_both_size_thresholds"] += enough_laws and enough_distinctions
        counts["with_at_least_one_four_law_parity_cover"] += bool(covers)
        counts["with_at_least_two_four_law_parity_covers"] += len(covers) >= 2
        counts["with_two_law_disjoint_four_law_parity_covers"] += disjoint_covers
        counts["with_both_size_thresholds_and_two_law_disjoint_covers"] += (
            enough_laws and enough_distinctions and disjoint_covers
        )

    return {
        **counts,
        "distinct_three_place_law_counts": dict(sorted(law_counts.items())),
        "distinct_three_place_distinction_counts": dict(sorted(distinction_counts.items())),
        "four_law_parity_cover_counts": dict(sorted(cover_counts.items())),
    }


def replay(census, limit):
    rng = random.Random(SEED)
    stages = {form: [] for form in FORMS}
    subsets = {form: [] for form in FORMS}
    events = Counter()
    termination = Counter()
    horizons = Counter()
    round_counts = Counter()
    census_ids = set()
    stage_keys = set()
    case_keys = set()

    def choose(_key, candidates):
        events["take_choices"] += 1
        events["take_choices_with_multiple_candidates"] += len(candidates) > 1
        return candidates[rng.randrange(len(candidates))]

    for index in range(limit):
        form = FORMS[index % len(FORMS)]
        law = pm.Law(ration=form, treatment="CANCEL-OFFSHOOT", take="MET", choice="OLDEST")
        census_id = rng.randrange(len(census))
        census_ids.add(census_id)
        structure = pm.from_stars(start_laws(census[census_id]))
        horizon = rng.choice(HORIZONS)
        horizons[horizon] += 1
        take_count = 0
        max_takes = 0
        for _ in range(horizon):
            try:
                record = pm.round_step(structure, law, {"chooser": choose})
            except pm.GuardStop as stop:
                termination[f"guard {stop.what}"] += 1
                break
            for birth in record["births"]:
                taken = len(birth["rule_takes"]) + len(birth["given_shared"])
                max_takes = max(max_takes, taken)
                take_count += taken
            if record["stopped"]:
                termination["stopped"] += 1
                break
            if not record["births"]:
                termination["no births"] += 1
                break
        else:
            termination["horizon reached"] += 1

        knots = structure.knots()
        laws = [tuple(structure.places[knot]) for knot in knots]
        if len(laws) > 400:
            events["excluded_over_400_laws"] += 1
            continue

        events["stages_without_births"] += len(laws) == structure.n_start
        events["stages_without_takes"] += take_count == 0
        events["stages_with_multi_take_birth"] += max_takes > 1
        events["recorded_takes"] += take_count
        events["recorded_take_mismatches"] += take_count != excess_holdings(holder_counts(laws))
        events["holder_index_takes"] += sum(
            structure.holders[distinction].index(knot) >= 2
            for knot in knots for distinction in structure.places[knot]
        )
        round_counts[structure.round] += 1
        stages[form].append(laws)
        stage_keys.add(law_collection_key(laws))
        case_keys.add((form, census_id, tuple(laws)))

        previous_subsets = set()
        for _ in range(5):
            subset = rng.sample(laws, max(1, len(laws) // 2))
            subsets[form].append(subset)
            subset_key = law_collection_key(subset)
            events["repeated_subcollections_within_stage"] += subset_key in previous_subsets
            previous_subsets.add(subset_key)

    metadata = {
        **events,
        "unique_census_entries_sampled": len(census_ids),
        "unique_labelled_final_law_collections": len(stage_keys),
        "unique_results_by_form_census_entry_and_ordered_laws": len(case_keys),
        "termination": dict(termination),
        "sampled_horizons": dict(sorted(horizons.items())),
        "engine_round_counter": dict(sorted(round_counts.items())),
    }
    return stages, subsets, metadata


def tiny_controls():
    """Enumerate up to four distinct three-place laws on five distinctions."""
    possible_laws = tuple(itertools.combinations(range(5), 3))
    counts_by_size = {}
    examples = {}
    for size in range(5):
        counts = Counter()
        for laws in itertools.combinations(possible_laws, size):
            c1 = excess_holdings(holder_counts(laws)) <= size - 2
            c2, _ = peel_in_batches(laws)
            any_order = any(can_add_in_order(order) for order in itertools.permutations(laws))
            counts["selections"] += 1
            counts["c1_fails"] += not c1
            counts["c2_fails"] += not c2
            counts["c1_passes_c2_fails"] += c1 and not c2
            counts["c2_disagrees_with_all_orders"] += c2 != any_order
            if not c1 or not c2:
                examples.setdefault(f"size {size}, c1 {c1}, c2 {c2}", laws)
        counts_by_size[size] = dict(counts)
    parity = ((0, 1, 2), (0, 3, 4), (1, 3, 5), (2, 4, 5))
    separate = tuple(tuple(d + 6 for d in law) for law in parity)
    return {
        "counts": counts_by_size,
        "examples": examples,
        "parity_cover_fixtures": {
            "three_laws": len(four_law_parity_covers(tuple(map(frozenset, parity[:3])))),
            "one_cover": len(four_law_parity_covers(tuple(map(frozenset, parity)))),
            "two_disjoint_covers": carrier_opportunities([parity + separate]),
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, choices=range(1, RUNS + 1), metavar="RUNS", default=RUNS)
    parser.add_argument("--write", action="store_true", help="write the complete replay beside this script")
    args = parser.parse_args()
    if args.write and args.limit != RUNS:
        parser.error("--write requires the entire control panel")

    started = time.perf_counter()
    census = json.loads(CENSUS.read_text())
    stages, subsets, metadata = replay(census, args.limit)
    final_stages = stages["FLOOR0"] + stages["FLOOR1"]
    stage_counts = panel_counts(final_stages)
    subset_counts = panel_counts(subsets["FLOOR0"] + subsets["FLOOR1"])
    saved = json.loads((HERE.parent / "out/ctl_peel.json").read_text())
    recounted = {
        "stages": stage_counts["selections"],
        "pass": stage_counts["c2_pass"],
        "laws": sum(stage_counts["law_arities"].values()),
        "takes": stage_counts["excess_holdings"],
        "subsets": subset_counts["selections"],
        "subsets pass": subset_counts["c2_pass"],
    }
    result = {
        "configuration": {
            "seed": SEED,
            "total_runs": args.limit,
            "census_entries": len(census),
            "census": str(CENSUS.relative_to(ROOT)),
            "ration_by_run": "alternating FLOOR0 and FLOOR1",
            "horizons": HORIZONS,
            "take": "MET, uniform among eligible distinctions",
            "treatment": "CANCEL-OFFSHOOT, RELEASE",
            "sampling": "one stream for starts with replacement, horizons, takes and five half-size subcollections per stage",
        },
        "recounted_control": recounted,
        "saved_control": saved,
        "matches_saved_control": recounted == saved,
        "stage_counts": stage_counts,
        "carrier_opportunities_among_final_stages": carrier_opportunities(final_stages),
        "subcollection_counts": subset_counts,
        "by_ration": {
            form: {"stages": panel_counts(stages[form]), "subcollections": panel_counts(subsets[form])}
            for form in FORMS
        },
        "sampling_counts": metadata,
        "tiny_controls": tiny_controls(),
        "wall_seconds": round(time.perf_counter() - started, 3),
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    if args.write:
        (HERE / "stage_counts.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({
        "recounted_control": recounted,
        "matches_saved_control": result["matches_saved_control"],
        "wall_seconds": result["wall_seconds"],
        "peak_rss_kib": result["peak_rss_kib"],
    }, indent=2))


if __name__ == "__main__":
    main()
