"""Reaggregate the saved study rows without loading either study engine."""

from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
WINDOWS = ((0, 200), (200, 400), (400, 800), (800, 1600))
NARROWING_TYPES = (
    "no inside birth",
    "spent parent (1,6,4)",
    "local, part<64",
    "local, part>=64",
)
INPUT_DIGESTS = {}


def read_text(filename):
    data = (RESULTS / filename).read_bytes()
    INPUT_DIGESTS[filename] = sha256(data).hexdigest()
    return data.decode()


def read_json(filename):
    return json.loads(read_text(filename))


def classify(event):
    inside = event["inside"]
    outward = event["outward"]
    unpaid = event["unpaid"]
    assert 0 < unpaid == 6 + 4 * inside - outward
    if inside == 0:
        return NARROWING_TYPES[0]
    if (inside, outward, unpaid) == (1, 6, 4):
        return NARROWING_TYPES[1]
    if event["divided_part"] < 64:
        return NARROWING_TYPES[2]
    return NARROWING_TYPES[3]


def census_counts(draw, published):
    archive = read_json(f"census_{draw}_1_201_1600.json")
    runs = archive["runs"]
    log = [json.loads(line) for line in read_text(f"census_{draw}.out").splitlines()]
    assert [run["seed"] for run in runs] == list(range(1, 201))
    assert [row["seed"] for row in log[:-1]] == list(range(1, 201))
    assert log[-1] == archive["summary"]
    for run, log_row in zip(runs, log[:-1]):
        assert run["draw"] == draw and run["births"] == 1600
        assert len(run["events"]) == log_row["events"]
        assert len(run["joint_departures"]) == log_row["joint"]
        assert len({event["origin"] for event in run["events"]}) == len(run["events"])
        assert all(1 <= event["origin"] <= event["t"] <= run["births"] for event in run["events"])
    bands = []
    for lo, hi in WINDOWS:
        events = [
            event for run in runs for event in run["events"] if lo < event["t"] <= hi
        ]
        counts = Counter(classify(event) for event in events)
        counts = {kind: counts[kind] for kind in NARROWING_TYPES}
        births = len(runs) * (hi - lo)
        rates = {kind: 1000 * count / births for kind, count in counts.items()}
        expected = published[f"{lo}-{hi}"]
        for kind, rate in rates.items():
            assert round(rate, 3) == expected.get(kind, 0), (draw, lo, kind)
        bands.append({
            "birth_band": [lo, hi],
            "births": births,
            "counts": counts,
            "per_1000_births": rates,
            "per_1000_births_inside_excluding_spent_parent": sum(
                rates[kind] for kind in NARROWING_TYPES[2:]
            ),
            "new_origins_immediately_narrow": sum(event["origin"] == event["t"] for event in events),
        })
    return bands


def keeper_key(draw, row, unordered=False):
    pair = sorted(row["pair"]) if unordered else row["pair"]
    return draw, row["seed"], row["t"], *pair


def keeper_signature(row):
    return sorted(
        (
            candidate["closure"],
            candidate["outcome"],
            candidate.get("inside_births"),
            candidate["dropped_users"],
        )
        for candidate in row["keepers"]
    )


def keeper_counts(draw, published, checked):
    records = []
    for lo, hi in ((1, 51), (51, 101)):
        batch = read_json(f"keeper_{draw}_{lo}_{hi}_1600_L3_W40.json")
        batch_by_seed = defaultdict(list)
        for row in batch:
            batch_by_seed[row["seed"]].append(row)
        log = [
            json.loads(line) for line in read_text(f"keeper_{draw}_{lo}.out").splitlines()
        ]
        assert sorted(batch_by_seed) == [row["seed"] for row in log] == list(range(lo, hi))
        for row in log:
            entries = batch_by_seed[row["seed"]]
            assert len(entries) == row["losses"]
            assert max(entry["k"] for entry in entries) == row["max_k"]
        records.extend(batch)

    by_ordered = {}
    by_unordered = defaultdict(list)
    per_birth = Counter()
    for row in records:
        assert 1 <= row["t"] <= 1600 and len(set(row["pair"])) == 2
        assert row["candidates"] == len(row["keepers"])
        assert len({candidate["closure"] for candidate in row["keepers"]}) == row["candidates"]
        assert row["k"] == sum(candidate["outcome"] == "keeper" for candidate in row["keepers"])
        ordered = keeper_key(draw, row)
        assert ordered not in by_ordered
        by_ordered[ordered] = row
        by_unordered[keeper_key(draw, row, unordered=True)].append(row)
        per_birth[row["seed"], row["t"]] += 1
    assert max(per_birth.values()) == 3
    for group in by_unordered.values():
        assert len(group) <= 2
        assert all(keeper_signature(row) == keeper_signature(group[0]) for row in group)
    distinct = [group[0] for group in by_unordered.values()]
    positive = [row for row in records if row["k"] == 2]
    checked_here = [row for row in checked if row["draw"] == draw]
    for row in checked_here:
        original = by_ordered[keeper_key(draw, row)]
        assert original["k"] >= 2
        success = {
            f"without {candidate['closure']}": True
            for candidate in original["keepers"]
            if candidate["outcome"] == "keeper"
        }
        assert row["ref"] == row["law3"] == {"full_meets": False, **success}
    checked_exact = {keeper_key(draw, row) for row in checked_here}
    checked_unordered = {keeper_key(draw, row, True) for row in checked_here}
    assert len(checked_exact) == len(checked_here)

    bands = []
    for (lo, hi), report in zip(WINDOWS, published["windows"]):
        band = [row for row in records if lo < row["t"] <= hi]
        unique = [row for row in distinct if lo < row["t"] <= hi]
        positively_weighted = [row for row in band if row["k"] == 2]
        k = Counter(row["k"] for row in band)
        unique_k = Counter(row["k"] for row in unique)
        assert {str(key): num for key, num in k.items()} == report["k"]
        with_candidate = sum(row["candidates"] > 0 for row in band)
        unique_with_candidate = sum(row["candidates"] > 0 for row in unique)
        assert with_candidate == report["with_candidates"]
        assert len(band) == report["losses"]
        rate = 1000 * k[2] / len(band)
        assert round(rate, 2) == report["k2_per_1000_losses"]
        assert len({row["seed"] for row in positively_weighted}) == report["k2_histories"]
        birth_rows = Counter(
            n_rows for (_, birth), n_rows in per_birth.items() if lo < birth <= hi
        )
        bands.append({
            "birth_band": [lo, hi],
            "all_births_in_logs": 100 * (hi - lo),
            "births_with_one_two_or_three_records": dict(sorted(birth_rows.items())),
            "recorded": len(band),
            "recorded_with_candidate": with_candidate,
            "recorded_k": dict(sorted(k.items())),
            "recorded_k2_per_1000": rate,
            "recorded_k2_per_1000_with_candidate": 1000 * k[2] / with_candidate,
            "unique_unordered": len(unique),
            "unique_unordered_k": dict(sorted(unique_k.items())),
            "unique_unordered_k2_per_1000": 1000 * unique_k[2] / len(unique),
            "unique_unordered_with_candidate": unique_with_candidate,
            "unique_unordered_k2_per_1000_with_candidate": 1000 * unique_k[2] / unique_with_candidate,
        })

    by_history = Counter(row["seed"] for row in positive)
    unique_by_history = Counter(row["seed"] for row in distinct if row["k"] == 2)
    birth_by_history = Counter(seed for seed, _ in {(row["seed"], row["t"]) for row in positive})
    assert sum(by_history.values()) == published["k2_losses"]
    assert len(by_history) == published["k2_histories"]
    assert max(row["k"] for row in records) == published["max_k"]
    outcomes = Counter(candidate["outcome"] for row in records for candidate in row["keepers"])
    assert outcomes["replay illegal"] == published["replay_illegal"]
    drops = sorted(
        candidate["dropped_users"]
        for row in positive
        for candidate in row["keepers"]
        if candidate["outcome"] == "keeper"
    )
    total_removed = [
        candidate["dropped_users"] + candidate["inside_births"]
        for row in positive
        for candidate in row["keepers"]
        if candidate["outcome"] == "keeper"
    ]
    assert drops == published["dropped_users_k2"]
    return {
        "bands": bands,
        "histories_from_logs": len({row["seed"] for row in records}),
        "positive_ordered_by_seed": dict(sorted(by_history.items())),
        "positive_unordered_by_seed": dict(sorted(unique_by_history.items())),
        "positive_births_by_seed": dict(sorted(birth_by_history.items())),
        "max_k": max(row["k"] for row in records),
        "max_candidates": max(row["candidates"] for row in records),
        "last_positive_birth": max(row["t"] for row in positive),
        "candidate_outcomes": dict(outcomes),
        "min_and_max_dropped_user_births": [min(drops), max(drops)],
        "min_and_max_total_dropped_births": [min(total_removed), max(total_removed)],
        "exact_replayed_positives": len(checked_exact),
        "missing_ordered_positives": [
            list(keeper_key(draw, row)[1:])
            for row in positive
            if keeper_key(draw, row) not in checked_exact
        ],
        "missing_unordered_positives": [
            {
                "seed_birth_pair": list(keeper_key(draw, row, True)[1:]),
                "keepers": [
                    candidate for candidate in row["keepers"] if candidate["outcome"] == "keeper"
                ],
            }
            for row in distinct
            if row["k"] == 2 and keeper_key(draw, row, True) not in checked_unordered
        ],
    }


def main():
    types = read_json("census_types.json")
    summary = read_json("keeper_summary.json")
    checked = read_json("keeper_events_check.json")
    output = {
        "method": "Independent reaggregation of saved rows; no growth or withholding replay.",
        "census": {draw: census_counts(draw, types[draw]) for draw in ("first", "pairs")},
        "keeper": {draw: keeper_counts(draw, summary[draw], checked) for draw in ("first", "pairs")},
        "input_sha256": INPUT_DIGESTS,
    }
    (HERE / "counts.json").write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
