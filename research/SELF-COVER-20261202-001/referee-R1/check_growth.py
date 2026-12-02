"""Rebuild the P6 stages and check the recorded baseline growth."""

import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import resource
from time import perf_counter

from cover_rule import (
    P6, Stage, faithful, named_laws, ordered_cover, power, read_blocks, registered_faithful, schedule_births,
)


HERE = Path(__file__).resolve().parent
RECORDS = HERE.parent / "out"


def cover_proposals(stage, round_number):
    slots = ordered_cover(P6)
    for law in stage.laws:
        parents = sorted(law, key=stage.groups.__getitem__)
        for choices in slots:
            yield tuple(sorted(stage.member(x, slot - 3 * group, round_number)
                               for group, (x, slot) in enumerate(zip(parents, choices))))


def compare_counts(ours, recorded):
    expected = {
        "round": ours["round"],
        "births": ours["births"],
        "already knots": 0,
        "illegal (one held distinction)": 0,
        "births sharing a pair": ours["births_sharing_held_pair"],
        "first refusal": ours["first_refusal"],
        "round stage faithful": ours["endpoint_faithful"],
        "knots": ours["laws"],
        "distinctions": ours["distinctions"],
        "equals R^r under the record": ours["equals_power"],
    }
    return {key: {"replay": value, "record": recorded.get(key)}
            for key, value in expected.items() if value != recorded.get(key)}


def compare_records(rounds, history):
    comparisons = {}
    for endpoint in range(2, 5):
        filename = f"selfcover_P6_base_0_r{endpoint}.json"
        record = json.loads((RECORDS / filename).read_text())
        final = rounds[endpoint - 1]
        readings = final["block_readings"]
        expected_readings = None if readings is None else {
            "top bound": readings["top_bound"],
            "laws needed at the top": readings["laws_needed"],
            "crossings": readings["layers"],
            "strict": readings["strict"],
        }
        comparisons[filename] = {
            "law_order_equal": record["knots"] == [list(law) for law in history[endpoint]],
            "block_readings_equal": record["readings of the last round"] == expected_readings,
            "reported_prefix_checks": [row["prefixes read"] for row in record["rounds"]],
            "count_differences": [compare_counts(ours, archived) for ours, archived in zip(rounds, record["rounds"])],
        }

    for filename in ("log_base_3_0_1_P6.log", "log_base_4_0_50_P6.log"):
        path = RECORDS / filename
        if not path.is_file():
            comparisons[filename] = {"comparison": "local console log unavailable"}
            continue
        records = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
        birth_rows = [row for row in records if "round" in row]
        comparisons[filename] = {
            "reported_prefix_checks": [row["prefixes read"] for row in birth_rows],
            "reported_faithful_checks": [row["prefixes faithful"] for row in birth_rows],
            "count_differences": [compare_counts(ours, archived) for ours, archived in zip(rounds, birth_rows)],
        }
    return comparisons


def replay(last_round):
    stage = Stage()
    held_pairs = set(combinations(stage.laws[0], 2))
    founder = {"registered_faithful": registered_faithful(stage.laws), "independent_faithful": faithful(stage.laws)}
    rounds = []
    for round_number in range(1, last_round + 1):
        start = perf_counter()
        proposals, waits, stalls = schedule_births(stage.laws, cover_proposals(stage, round_number))
        sharing_pair = 0
        held_distinctions = Counter()
        checked = []
        recorded = []
        first_refusal = None
        exact_time = 0.0
        registered_time = 0.0
        for index, law in enumerate(proposals, start=1):
            if round_number <= 3 or index % 50 == 0 or index == len(proposals):
                prefix = [*stage.laws, law]
                check_start = perf_counter()
                exact = faithful(prefix)
                exact_time += perf_counter() - check_start
                checked.append((index, exact))
                official = None
                if round_number <= 3:
                    check_start = perf_counter()
                    official = registered_faithful(prefix)
                    registered_time += perf_counter() - check_start
                    recorded.append((index, official))
                if not exact or official is False:
                    first_refusal = index
                    break
                if round_number == 3 and index % 30 == 0:
                    print(f"Round 3: {index}/{len(proposals)} prefixes agreed", flush=True)

            pairs = set(combinations(law, 2))
            sharing_pair += bool(held_pairs.intersection(pairs))
            held_distinctions[len(stage.held.intersection(law))] += 1
            stage.register(law, round_number)
            held_pairs.update(pairs)

        readings = read_blocks(stage, round_number) if round_number <= 3 and first_refusal is None else None
        births = sum(held_distinctions.values())
        summary = {
            "round": round_number,
            "proposals": len(proposals),
            "waits": waits,
            "stalls": stalls,
            "births": births,
            "births_sharing_held_pair": sharing_pair,
            "births_sharing_no_held_pair": births - sharing_pair,
            "births_sharing_no_held_pair_matches_formula": births - sharing_pair == 2 * 3 ** (round_number - 1),
            "held_distinctions_per_birth": dict(sorted(held_distinctions.items())),
            "first_refusal": first_refusal,
            "laws": len(stage.laws),
            "distinctions": len(stage.held),
            "equals_power": named_laws(stage, round_number) == power(P6, round_number),
            "independent_prefixes_read": len(checked),
            "independent_prefixes_faithful": sum(verdict for _, verdict in checked),
            "registered_prefixes_read": len(recorded),
            "registered_prefixes_faithful": sum(verdict for _, verdict in recorded),
            "independent_check_positions": [index for index, _ in checked] if round_number == 4 else "every birth",
            "registered_agrees_on_every_cross_check": checked == recorded if recorded else None,
            "endpoint_faithful": first_refusal is None and bool(checked) and checked[-1] == (births, True),
            "block_readings": readings,
            "registered_seconds": round(registered_time, 3),
            "independent_gate_seconds": round(exact_time, 3),
            "elapsed_seconds": round(perf_counter() - start, 3),
        }
        rounds.append(summary)
        print(json.dumps(summary), flush=True)
        if first_refusal is not None:
            break
    return founder, rounds, stage.layers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="Time the first two rounds without writing results.")
    args = parser.parse_args()
    founder, rounds, history = replay(2 if args.smoke else 4)
    results = {
        "founder": founder,
        "rounds": rounds,
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    if args.smoke:
        print(json.dumps({"founder": founder, "peak_rss_kib": results["peak_rss_kib"]}), flush=True)
        return
    results["record_comparisons"] = compare_records(rounds, history) if len(rounds) == 4 else None
    (HERE / "growth_counts.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
