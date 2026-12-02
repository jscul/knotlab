"""Run the carrier recount or compare its binary rows with the archived data."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
import resource
import struct
import subprocess
from time import perf_counter


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
COVERS_PATH = OUT / "covers.json"
ROW = struct.Struct("<5I")
TRIPLES = ((0, 3, 6), (0, 4, 7), (1, 3, 7), (2, 4, 6), (0, 5, 8))
ARCHIVE_LABELS = ("t1", "t2", "t4", "t5", "t3")
ORIGINAL_PREFIX = 200_000
SAMPLE_SIZE = 200


def write_json(path, data):
    pending = path.with_name(f"enumerate_pending_{path.name}")
    pending.write_text(json.dumps(data, indent=2) + "\n")
    pending.replace(path)


def search(prefix):
    suffix = f"_pilot_{prefix:02d}" if prefix else ""
    masks = json.loads(COVERS_PATH.read_bytes())["sets"]
    rows_path = HERE / f"enumerate{suffix}_rows.bin"
    pending = HERE / f"enumerate{suffix}_pending_rows.bin"
    start = perf_counter()
    try:
        result = subprocess.run(
            [str(HERE / "enumerate-bin"), str(prefix), str(pending)],
            input="\n".join(map(str, masks)),
            text=True,
            capture_output=True,
            check=True,
        )
        stats = json.loads(result.stdout)
        assert pending.stat().st_size == ROW.size * stats["complete"]
        pending.replace(rows_path)
    finally:
        pending.unlink(missing_ok=True)
    stats["resources"] = {
        "seconds": round(perf_counter() - start, 3),
        "peak_rss_kib_linux": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
    }
    write_json(HERE / f"enumerate{suffix}_stats.json", stats)
    print(json.dumps(stats))


def seed_choices_by_profile():
    """Evaluate C3 directly for all 32 sets of four-law covers."""
    choices = {}
    for profile in product((False, True), repeat=len(TRIPLES)):
        four = tuple(i for i, enabled in enumerate(profile) if enabled)
        count = 0
        for pairs in product(*(tuple(combinations(TRIPLES[i], 2)) for i in four)):
            occupancies = Counter(block for pair in pairs for block in pair)
            if any(holds > 1 for holds in occupancies.values()):
                continue
            own = dict(zip(four, pairs))
            if all(
                len(set(triple).intersection(occupancies).difference(own.get(i, ()))) <= 1
                for i, triple in enumerate(TRIPLES)
            ):
                count += 1
        choices[profile] = count
    return choices


def decode_row(row):
    covers = []
    for triple, mask in zip(TRIPLES, row):
        covers.append([
            [3 * block + member for block, member in zip(triple, (law // 9, law // 3 % 3, law % 3))]
            for law in range(27) if mask >> law & 1
        ])
    return covers


def verify_sample_laws(laws):
    """Check finished C1 and C2 using holders counted from the law arrays."""
    assert len(laws) == len(set(map(tuple, laws)))
    holders = Counter(distinction for law in laws for distinction in law)
    assert sum(max(holds - 2, 0) for holds in holders.values()) <= len(laws) - 2
    remaining = list(laws)
    while remaining:
        for i, law in enumerate(remaining):
            if sum(holders[distinction] >= 3 for distinction in law) <= 1:
                holders.subtract(remaining.pop(i))
                break
        else:
            raise AssertionError("C2 survived the producer and failed the replay")


def deposited_agreement(stats, survivors):
    raw_path = OUT / "dfs5.json"
    raw_bytes = raw_path.read_bytes()
    recorded = json.loads(raw_bytes)
    source_stats = recorded["stats"]
    for level, counters in enumerate(stats["levels"]):
        assert counters["options"] == source_stats[f"options {ARCHIVE_LABELS[level]}"]
        assert counters["tried"] == source_stats[f"tried at level {level}"]
        assert counters["kept"] == source_stats[f"kept at level {level}"]
        assert counters["failed_c2"] == source_stats.get(f"failed C2 at level {level}", 0)
        assert counters["failed_c1_bound"] == counters["tried"] - counters["kept"] - counters["failed_c2"]
    assert stats["complete"] == source_stats["complete, passing C1 and C2"]
    assert stats["failed_c3"] == source_stats["failed C3"]
    assert stats["survived"] == recorded["survivors"]
    assert not source_stats.get("cut by time", 0)
    listed = recorded["survivor_list"]
    for row, saved in zip(survivors[:len(listed)], listed, strict=True):
        assert dict(zip(ARCHIVE_LABELS, decode_row(row), strict=True)) == saved
    log_path = OUT / "dfs5.log"
    log_agrees = None
    if log_path.is_file():
        echoed, _ = json.JSONDecoder().raw_decode(log_path.read_text())
        log_agrees = all(recorded[key] == value for key, value in echoed.items())
        assert log_agrees
    return {
        "dfs5_json_sha256": sha256(raw_bytes).hexdigest(),
        "all_options_and_search_counts_match": True,
        "recorded_search_seconds": recorded["seconds"],
        "recorded_role_unsat": source_stats["roles unsat"],
        "recorded_role_nonsuccess_rows": len(recorded["admitted"]),
        "recorded_c3_failure_control": recorded["C3 cross-check on a sample of 200 C3 failures (roles.py)"],
        "saved_survivor_rows_match_in_order": len(listed),
        "log_agrees_with_json": log_agrees,
    }


def sampling_rows(survivors, failures, choices):
    strata = (
        ("survivor_full", survivors, len(survivors), 20261203),
        ("c3_failure_full", failures, len(failures), 20261202),
        ("c3_failure_original_prefix", failures, ORIGINAL_PREFIX, 20261201),
    )
    samples = []
    weightings = {}
    for stratum, rows, population, seed in strata:
        assert len(rows) >= population >= SAMPLE_SIZE
        indices = Random(seed).sample(range(population), SAMPLE_SIZE)
        weightings[stratum] = {
            "population": population,
            "sample_size": SAMPLE_SIZE,
            "seed": seed,
            "method": "Uniform without replacement over the stated ordered population of rows.",
            "prefix": stratum == "c3_failure_original_prefix",
        }
        for index in indices:
            row = rows[index]
            cover_sizes = list(map(int.bit_count, row))
            covers = decode_row(row)
            laws = [law for cover in covers for law in cover]
            verify_sample_laws(laws)
            samples.append({
                "id": f"{stratum}-{index}",
                "stratum": stratum,
                "index": index,
                "cover_sizes": cover_sizes,
                "c3_seed_choices": choices[tuple(size == 4 for size in cover_sizes)],
                "covers": covers,
                "laws": laws,
            })
    return samples, weightings


def classification_counts(rows):
    return {
        "ordered_sizes": dict(sorted(Counter(
            "+".join(str(mask.bit_count()) for mask in row) for row in rows
        ).items())),
        "ordered_first_cover_masks_in_dfs_order": [
            [mask, count] for mask, count in Counter(row[0] for row in rows).items()
        ],
    }


def analyze(row_limit):
    start = perf_counter()
    stats = json.loads((HERE / "enumerate_stats.json").read_bytes())
    raw_rows = (HERE / "enumerate_rows.bin").read_bytes()
    assert len(raw_rows) == ROW.size * stats["complete"]
    checked_rows = raw_rows[:row_limit * ROW.size] if row_limit else raw_rows
    table = seed_choices_by_profile()
    failures = []
    survivors = []
    for row in ROW.iter_unpack(checked_rows):
        profile = tuple(mask.bit_count() == 4 for mask in row)
        if table[profile]:
            survivors.append(row)
        else:
            failures.append(row)
    if row_limit:
        for row in (survivors + failures)[: min(20, row_limit)]:
            verify_sample_laws([law for cover in decode_row(row) for law in cover])
        print(json.dumps({
            "checked": len(checked_rows) // ROW.size,
            "failed_c3": len(failures),
            "survived": len(survivors),
            "seconds": round(perf_counter() - start, 3),
        }))
        return
    assert len(failures) == stats["failed_c3"] and len(survivors) == stats["survived"]
    assert len(set(failures)) == len(failures) and len(set(survivors)) == len(survivors)
    comparison = deposited_agreement(stats, survivors)
    samples, weightings = sampling_rows(survivors, failures, table)
    c3_prefix_counts = classification_counts(failures[:ORIGINAL_PREFIX])
    search_pilots = []
    for prefix in (1, 4):
        pilot_path = HERE / f"enumerate_pilot_{prefix:02d}_stats.json"
        if pilot_path.is_file():
            pilot = json.loads(pilot_path.read_bytes())
            search_pilots.append({
                "first_cover_choices": prefix,
                "complete": pilot["complete"],
                "failed_c3": pilot["failed_c3"],
                "survived": pilot["survived"],
                **pilot["resources"],
            })
    growth_inputs = {
        "middle_triples": TRIPLES,
        "sample_index": "Zero-based in DFS order, separately within C3-pass and C3-fail rows.",
        "original_prefix_note": "The original random draw used only the first 200,000 C3 failures.",
        "weightings": weightings,
        "samples": samples,
    }
    write_json(HERE / "growth_inputs.json", growth_inputs)
    stats.update({
        "middle_triples": TRIPLES,
        "deposited_cover_sha256": sha256(COVERS_PATH.read_bytes()).hexdigest(),
        "comparison_with_deposited_rows": comparison,
        "binary_rows": {
            "format": "Five little-endian unsigned 32-bit cover masks per row. Bit 9*a+3*b+c denotes the law using members a, b, c of the indicated middle triple.",
            "order": "All complete rows passing C1 and C2 in the archived DFS order.",
            "sha256": sha256(raw_rows).hexdigest(),
        },
        "failure_strata": classification_counts(failures),
        "survivor_strata": classification_counts(survivors),
        "original_failure_prefix_strata": c3_prefix_counts,
        "sample_weightings": weightings,
        "search_pilots": search_pilots,
        "sample_unique_rows": len({tuple(tuple(law) for law in row["laws"]) for row in samples}),
        "first_cover_masks_in_original_failure_sample": sorted({
            failures[row["index"]][0] for row in samples
            if row["stratum"] == "c3_failure_original_prefix"
        }),
        "analysis_seconds": round(perf_counter() - start, 3),
        "analysis_peak_rss_kib_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    })
    write_json(HERE / "search_counts.json", stats)
    print(json.dumps({"agreement": comparison, "sample_rows": len(samples)}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--search", action="store_true", help="regenerate the carrier rows")
    parser.add_argument("--prefix", type=int, default=0, help="first-cover prefix for a search pilot")
    parser.add_argument("--analysis-prefix", type=int, default=0, help="complete-row prefix for an analysis pilot")
    args = parser.parse_args()
    if args.prefix < 0 or args.analysis_prefix < 0:
        parser.error("prefixes must be nonnegative")
    if args.search:
        search(args.prefix)
    else:
        analyze(args.analysis_prefix)


if __name__ == "__main__":
    main()
