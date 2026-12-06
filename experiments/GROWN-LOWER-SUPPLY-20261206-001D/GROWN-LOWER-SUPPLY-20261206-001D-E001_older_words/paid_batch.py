"""Run fixed ordered shards of the paid-replay queue and retain each exact case."""

from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
import gzip
import json
from pathlib import Path
from resource import RLIMIT_AS, setrlimit
from time import perf_counter, process_time

from paid_native import assess, input_certificate, search, write_output
from paid_prefilter import load_index


CELL_ORDER = ("stream-0-51", "stream-0-thinned", "stream-2-thinned")
PARENT_ORDER = {"CC": 0, "AC": 1, "AA": 2}
SHARD_SIZE = 16
MEMORY_LIMIT = 3 * (1 << 30)


def register(index_path, digest):
    index = load_index(index_path, digest)
    cells = {roster: [] for roster in CELL_ORDER}
    for name, row in index["by_file"].items():
        if row["stage"] == "ready_for_upper_spelling":
            cells[row["roster"]].append({"source_file": name, **row})
    shards = []
    for cell, entries in cells.items():
        ordered = sorted(entries, key=lambda row: (PARENT_ORDER[row["family"]], row["rank"], row["source_file"]))
        for i in range(0, len(ordered), SHARD_SIZE):
            shards.append({"cell": cell, "shard": len(shards) + 1, "cases": ordered[i:i + SHARD_SIZE]})
    return {"index": str(index_path), "index_sha256": digest, "counts": {k: len(v) for k, v in cells.items()},
            "shard_size": SHARD_SIZE, "shards": shards, "scientific_bounds": search.BOUNDS,
            "new_draws": 0, "schedule": "Cell, C/C then A/C then A/A, signed draw rank; each case has its own trial caps."}


def output_name(name):
    return name.removeprefix("sample_distance_").replace("-full-", "-", 1)


def existing(output, candidate):
    if not output.exists():
        return None
    data = output.read_bytes()
    result = json.loads(gzip.decompress(data))
    search.require(result["results"][0]["case_id"] == candidate["case_id"]
                   and result["input_bindings"]["live_original_screen"]["sha256"] == candidate["sha256"],
                   f"The existing receipt belongs to another case: {output}")
    return result, search.sha(data)


def limits():
    setrlimit(RLIMIT_AS, (MEMORY_LIMIT, MEMORY_LIMIT))


def run_one(source_home, destination, row, prefix_cache, ordered_stop):
    path = source_home / row["source_file"]
    output = destination / output_name(path.name)
    prior = existing(output, row)
    if prior:
        result, digest = prior
    else:
        parsed, source = input_certificate(path, row["sha256"])
        started = process_time()
        result = assess(parsed, source, prefix_cache=prefix_cache, ordered_stop=ordered_stop)
        result["cpu_seconds"] = process_time() - started
        digest = write_output(output, result)
    return {"case": row["case_id"], "cell": row["roster"], "family": row["family"], "rank": row["rank"],
            "outcome": result["results"][0]["outcome"], "paid_top": result["paid_top"],
            "seconds": result["elapsed_seconds"], "cpu_seconds": result.get("cpu_seconds"),
            "peak_rss_kib": result["peak_rss_kib"],
            "receipt": str(output), "sha256": digest, "reused_existing": prior is not None}


def cohort(plan_path, digest, destination, cells, shards, jobs, journal, prefix_cache, ordered_stop):
    plan = load_index(plan_path, digest)
    source_home = Path(plan["index"]).parent.parent
    allowed = [row for section in plan["shards"] if (not cells or section["cell"] in cells)
               and (not shards or section["shard"] in shards) for row in section["cases"]]
    search.require(len(allowed) > 0, "No eligible fixed cases match this requested scope.")
    started = perf_counter()
    counts = Counter()
    with journal.open("x") as rows, ProcessPoolExecutor(max_workers=jobs, initializer=limits) as pool:
        futures = {pool.submit(run_one, source_home, destination, item, prefix_cache, ordered_stop): item
                   for item in allowed}
        for future in as_completed(futures):
            try:
                row = future.result()
            except Exception as exc:
                item = futures[future]
                row = {"case": item["case_id"], "cell": item["roster"], "stage": "technical_error",
                       "error": f"{type(exc).__name__}: {exc}"}
            rows.write(json.dumps(row, separators=(",", ":")) + "\n")
            rows.flush()
            counts[row.get("outcome", "technical_error")] += 1
            if row.get("paid_top") or "error" in row:
                print(json.dumps(row, separators=(",", ":")), flush=True)
    print(json.dumps({"total": len(allowed), "outcomes": counts, "elapsed_seconds": perf_counter() - started}))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_subparsers(dest="command", required=True)
    freeze = mode.add_parser("register")
    freeze.add_argument("--index", required=True, type=Path)
    freeze.add_argument("--index-sha256", required=True)
    freeze.add_argument("--output", required=True, type=Path)
    run = mode.add_parser("run")
    run.add_argument("--plan", required=True, type=Path)
    run.add_argument("--plan-sha256", required=True)
    run.add_argument("--destination", required=True, type=Path)
    run.add_argument("--cells", choices=CELL_ORDER, nargs="+")
    run.add_argument("--shards", type=int, nargs="+")
    run.add_argument("--jobs", type=int, required=True)
    run.add_argument("--journal", required=True, type=Path)
    run.add_argument("--prefix-cache", action="store_true")
    run.add_argument("--ordered-stop", action="store_true")
    args = parser.parse_args()
    if args.command == "register":
        snapshot = register(args.index, args.index_sha256)
        digest = write_output(args.output, snapshot)
        print(json.dumps({"counts": snapshot["counts"], "shards": len(snapshot["shards"]), "sha256": digest}))
    else:
        cohort(args.plan, args.plan_sha256, args.destination, args.cells, args.shards, args.jobs, args.journal,
               args.prefix_cache, args.ordered_stop)
