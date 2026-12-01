"""Check the saved history sample, exact take probabilities and reweighting."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import islice
from math import log2, prod
import gzip
import json
import random

from replay_growth import ARMS, HERE, STUDY, census, deviations, grow, iter_file, replay


OUT = STUDY / "out"
READ_ROUNDS = {
    "W1": (4, 6, 8, 10, 12),
    "ROUTES": (4, 6, 8, 10, 12),
    "DEV": (12,),
}
FIELDS = (
    ("birth_needed", "with a birth needed", 1),
    ("sign", "sign pairs", 1),
    ("four", "most compatible", 4),
    ("disjoint_sign_blocks", "two disjoint sign-bearing blocks", 1),
    ("binding", "binding sets", 1),
)


def identity(record):
    return record["mode"], record["start"], record["history"]


def job(record):
    departure = record["deviation"]
    return record["start"], record["history"], tuple(departure) if departure is not None else None


def roots(filename):
    return json.loads((OUT / filename).read_text())


def complete_gzip(path):
    try:
        with gzip.open(path, "rb") as reader:
            while reader.read(65_536):
                pass
    except EOFError:
        return False
    return True


def sample():
    census_sample = roots("census_sample.json")
    assert census_sample == sorted(random.Random(20261202).sample(range(len(census())), 1000))
    sign_starts = roots("sign_starts.json")
    plans = {}
    for arm in ARMS:
        if arm == "DEV":
            plans[arm] = [
                (start, index, departure)
                for start in sign_starts
                for index, departure in enumerate([None] + deviations(start))
            ]
        else:
            plans[arm] = [(start, index, None) for start in census_sample for index in range(5)]

    records, cut = {}, {}
    for arm, plan in plans.items():
        paths = sorted(
            (OUT / "run").glob(f"{arm}_*.jsonl.gz"),
            key=lambda path: int(path.name.split("_")[1].split(".")[0]),
        )
        size = 16 if arm == "DEV" else 3
        assert [path.name for path in paths] == [f"{arm}_{i}.jsonl.gz" for i in range(size)]
        records[arm] = []
        chunks = []
        positions = set()
        for chunk, path in enumerate(paths):
            registered = plan[chunk::size]
            present = list(iter_file(path))
            assert all(r["mode"] == arm for r in present)
            assert list(map(job, present)) == registered[:len(present)]
            records[arm].extend(present)
            positions.update(range(chunk, chunk + size * len(present), size))
            chunks.append({
                "file": path.name,
                "planned": len(registered),
                "saved": len(present),
                "complete_gzip": complete_gzip(path),
            })
        assert len(positions) == len(records[arm]) == len(set(map(identity, records[arm])))
        assert positions == set(range(len(plan))) or arm == "DEV"
        global_prefix = next((index for index in range(len(plan)) if index not in positions), len(plan))
        cut[arm] = {
            "planned_jobs": len(plan),
            "started_controls_with_saved_row": sum(
                row["deviation"] is None for row in records[arm]
            ) if arm == "DEV" else 0,
            "saved_jobs": len(positions),
            "complete_global_prefix_jobs": global_prefix,
            "last_saved_job_position_counting_from_one": max(positions) + 1,
            "unsaved_jobs_before_last_saved_job": max(positions) + 1 - len(positions),
            "chunks": chunks,
        }
    cut["DEV"]["planned_controls"] = len(sign_starts)
    cut["DEV"]["planned_departures"] = len(plans["DEV"]) - len(sign_starts)
    planned_per_start = Counter(start for start, index, dev in plans["DEV"] if dev is not None)
    per_start = {}
    for start in sign_starts:
        attempts = [r for r in records["DEV"] if r["start"] == start and r["deviation"] is not None]
        per_start[start] = {
            "planned_departures": planned_per_start[start],
            "departures_with_saved_row": len(attempts),
            "timed_out_departures_with_saved_row": sum("takes" not in r for r in attempts),
            "round_12_departures_read": sum(
                any("triples" in row and row["round"] == 12 for row in r.get("rounds", ()))
                for r in attempts
            ),
            "newest_controls_with_saved_row": sum(
                r["start"] == start and r["deviation"] is None for r in records["DEV"]
            ),
        }
    cut["DEV"]["by_start"] = per_start
    return records, cut


def events(record):
    rows = record.get("rounds", ())
    return {
        name for name, key, threshold in FIELDS
        if any(row.get(key, 0) >= threshold for row in rows)
    }


def counts(records):
    status, start_hits = Counter(), {name: set() for name, _, _ in FIELDS}
    funded, hit_histories, hit_stages = set(), Counter(), Counter()
    read_rounds, first_sign, screened_maxima = Counter(), Counter(), Counter()
    archives = Counter()
    support_paths = set()
    never_read, known_no_read, all_newest, sign_and_newest = 0, 0, 0, 0
    for record in records:
        status[record["outcome"]] += 1
        rows = record.get("rounds", ())
        start = record["start"]
        if rows and rows[0]["round"] == 1 and rows[0]["knots"] > census()[start][0]:
            funded.add(start)
        sign_rounds = []
        for row in rows:
            if "triples" in row:
                read_rounds[row["round"]] += 1
            if "stage" in row:
                archives[row["round"]] += 1
            if "screen finished" in row:
                screened_maxima[(row["screen finished"], row["most compatible"])] += 1
            if row.get("sign pairs", 0):
                sign_rounds.append(row["round"])
            hit_stages.update(
                name for name, key, threshold in FIELDS if row.get(key, 0) >= threshold
            )
        if not any("triples" in row for row in rows):
            never_read += 1
            known_no_read += "takes" in record
        if sign_rounds:
            first_sign[min(sign_rounds)] += 1
        for hit in events(record):
            hit_histories[hit] += 1
            start_hits[hit].add(start)
        if "takes" in record:
            choices = tuple(index for _, index, *_ in record["takes"])
            support_paths.add((start, choices))
            newest = all(index == number - 1 for number, index, *_ in record["takes"])
            all_newest += newest
            sign_and_newest += newest and bool(sign_rounds)
    return {
        "jobs": len(records),
        "status": dict(status),
        "funded_starts": len(funded),
        "read_rounds": dict(sorted(read_rounds.items())),
        "without_any_read_stage": never_read,
        "completed_without_any_read_stage": known_no_read,
        "distinct_start_and_take_index_sequences": len(support_paths),
        "all_newest_index_sequences": all_newest,
        "sign_on_all_newest_index_sequences": sign_and_newest,
        "first_sign_rounds": dict(sorted(first_sign.items())),
        "screened_stages_by_completion_and_maximum": [
            [finished, maximum, number]
            for (finished, maximum), number in sorted(screened_maxima.items())
        ],
        "stored_stage_occurrences_by_round": dict(sorted(archives.items())),
        "events": {
            name: {
                "histories": hit_histories[name],
                "stage_occurrences": hit_stages[name],
                "funded_starts": len(start_hits[name] & funded),
            }
            for name, _, _ in FIELDS
        },
    }


def probabilities(takes):
    """The two mathematical probabilities given the same start and a full take list."""
    return {
        "W1": Fraction(1, prod(len(take.candidates) for take in takes)),
        "ROUTES": Fraction(
            prod(take.route_weights[take.chosen] for take in takes),
            prod(sum(take.route_weights) for take in takes),
        ),
    }


def log2_inverse(probability):
    return log2(probability.denominator) - log2(probability.numerator)


def fractions_for_record(record, takes):
    chances = probabilities(takes)
    return {
        "id": identity(record),
        "exact_probability": {arm: str(probability) for arm, probability in chances.items()},
        "log2_inverse_probability": {
            arm: log2_inverse(probability) for arm, probability in chances.items()
        },
    }


def importance(records, probabilities_by_record, arm):
    """Pooled weighting by inverse chance given each selected start."""
    cases = [(1 / probabilities_by_record[identity(record)][arm], record) for record in records]
    total = sum(weight for weight, _ in cases)
    squares = sum(weight * weight for weight, _ in cases)
    largest, case = max(cases, key=lambda entry: entry[0])
    second = sorted((weight for weight, _ in cases), reverse=True)[1] if len(cases) > 1 else 0
    ess = total * total / squares
    event_weights = Counter()
    for weight, record in cases:
        for hit in events(record):
            event_weights[hit] += weight
    return {
        "effective_sample_size": float(ess),
        "effective_sample_size_minus_one": float(ess - 1),
        "largest_weight_id": identity(case),
        "largest_weight_events": sorted(events(case)),
        "largest_weight": str(largest),
        "log2_largest_weight": log2(largest.numerator) - log2(largest.denominator),
        "second_to_largest_weight_ratio": float(second / largest),
        "mass_outside_largest_observation": float((total - largest) / total),
        "mean_inverse_chance_per_observation": str(total / len(cases)),
        "self_normalized_event_estimates": {
            name: float(event_weights[name] / total) for name, _, _ in FIELDS
        },
    }


def audit_pilots(records):
    files = {"W1": "pilot_W1", "ROUTES": "pilot_R", "DEV": "pilot_dev"}
    audit = {}
    for arm, filename in files.items():
        pilot = list(iter_file(OUT / f"{filename}.jsonl.gz"))
        final = {identity(record): record for record in records[arm]}
        shared_ids, shared_starts = set(), set()
        read_matches = 0
        for record in pilot:
            key = identity(record)
            assert key in final, key
            later = final[key]
            assert record["takes"] == later["takes"]
            assert [r["stage hash"] for r in record["rounds"]] == [
                r["stage hash"] for r in later["rounds"]
            ]
            shared_ids.add(key)
            shared_starts.add(record["start"])
            pilot_reads = {row["round"] for row in record["rounds"] if "triples" in row}
            later_reads = {row["round"] for row in later["rounds"] if "triples" in row}
            read_matches += len(pilot_reads & later_reads)
        audit[arm] = {
            "exact_repeated_histories": len(shared_ids),
            "repeated_read_stage_occurrences": read_matches,
            "overlapping_census_entries": sorted(shared_starts),
            "excluding_pilot_histories": counts([
                record for record in records[arm] if identity(record) not in shared_ids
            ]),
            "excluding_pilot_census_entries": counts([
                record for record in records[arm] if record["start"] not in shared_starts
            ]),
        }
        if arm == "DEV":
            audit[arm]["departures_excluding_pilot_histories"] = counts([
                record for record in records[arm]
                if identity(record) not in shared_ids and record["deviation"] is not None
            ])
    return audit


def estimate_timeout_growth(records):
    """Regrow supports of jobs with no saved log and leave them unread."""
    outcomes, last_rounds, last_sizes = Counter(), Counter(), Counter()
    for record in records:
        if "takes" in record:
            continue
        growth = grow(record["start"], mode="DEV", deviation=record["deviation"])
        outcomes[growth.outcome] += 1
        last_round = max(growth.stages)
        last_rounds[last_round] += 1
        last_sizes[growth.stages[last_round].n_distinctions] += 1
    return {
        "regrown_without_a_saved_log": sum(outcomes.values()),
        "growth_outcomes": dict(outcomes),
        "last_rounds": dict(sorted(last_rounds.items())),
        "last_distinction_counts": dict(sorted(last_sizes.items())),
    }


def main():
    args = ArgumentParser(description=__doc__)
    args.add_argument("--limit", type=int, help="verify a small prefix per arm")
    args = args.parse_args()
    records, cut = sample()
    audit = {"allocation": cut, "replay": {}, "counts_from_saved_readings": {}, "weighted_signs": []}
    completed = {}
    probability_table = {}
    for arm in ARMS:
        selected = list(islice(records[arm], args.limit))
        completed[arm] = [record for record in selected if "takes" in record]
        stats = Counter()
        for record in completed[arm]:
            growth = replay(record)
            assert [row["round"] for row in record["rounds"] if "triples" in row] == [
                stage for stage in growth.stages if stage in READ_ROUNDS[arm]
            ], identity(record)
            probability_table[identity(record)] = probabilities(growth.takes)
            if arm != "DEV" and "sign" in events(record):
                audit["weighted_signs"].append(fractions_for_record(record, growth.takes))
            stats["replayed_histories"] += 1
            stats["checked_stage_hashes"] += len(growth.stages)
            stats["checked_take_tuples"] += len(growth.takes)
            stats["multiple_candidates"] += sum(len(take.candidates) > 1 for take in growth.takes)
            stats["unequal_route_multiplicities"] += sum(
                len(set(take.route_weights)) > 1 for take in growth.takes
            )
            stats["checked_stored_support_lists"] += sum("stage" in row for row in record["rounds"])
            stats["join_takes"] += sum(take.kind == "join" for take in growth.takes)
            stats["offshoot_takes"] += sum(take.kind == "offshoot" for take in growth.takes)
        stats["without_a_take_log"] = len(selected) - len(completed[arm])
        audit["replay"][arm] = dict(stats)
        audit["counts_from_saved_readings"][arm] = counts(selected)

    audit["departure_counts"] = counts([
        r for r in islice(records["DEV"], args.limit) if r["deviation"] is not None
    ])
    audit["timed_out_growth_only"] = estimate_timeout_growth(islice(records["DEV"], args.limit))
    audit["importance_for_pooled_equal_history_target"] = {
        arm: importance(completed[arm], probability_table, arm) for arm in ("W1", "ROUTES")
    }
    audit["pilot_overlap"] = audit_pilots(records)
    audit["newest_controls"] = []
    for record in iter_file(OUT / "check_newest.jsonl.gz"):
        growth = replay(record)
        item = fractions_for_record(record, growth.takes)
        item["branching_takes"] = sum(len(take.candidates) > 1 for take in growth.takes)
        item["through_round_8"] = fractions_for_record(
            record, [take for take in growth.takes if take.round <= 8]
        )
        audit["newest_controls"].append(item)

    name = "weights_counts.json" if args.limit is None else "weights_smoke.json"
    (HERE / name).write_text(json.dumps(audit, indent=2) + "\n")
    print(json.dumps(audit["replay"], indent=2))


if __name__ == "__main__":
    main()
