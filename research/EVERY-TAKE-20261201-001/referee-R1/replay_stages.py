"""Archive the replayed read stages, grouping references with identical ordered supports."""

from argparse import ArgumentParser
from collections import Counter
from itertools import islice
from pathlib import Path
import gzip
import io
import json

from replay_growth import ARMS, HERE, iter_saved, replay


def collect(limit=None):
    by_stage = {}
    checked = Counter()
    for mode in ARMS:
        for record in islice(iter_saved((mode,)), limit):
            if "takes" not in record:
                checked["records without a take log"] += 1
                continue
            growth = replay(record)
            checked["replayed histories"] += 1
            checked["take tuples"] += len(growth.takes)
            checked["stage hashes"] += len(growth.stages)
            for row in record["rounds"]:
                if "triples" not in row:
                    continue
                number = row["round"]
                stage = growth.stages[number]
                key = (stage.n_start, stage.rows)
                priority = (
                    "stored" if "stage" in row
                    else "signs" if row["sign pairs"]
                    else "other"
                )
                entry = by_stage.setdefault(key, {"priority": priority, "refs": []})
                assert priority == entry["priority"], (mode, record["start"], record["history"], number)
                entry["refs"].append([mode, record["start"], record["history"], number])
    return by_stage, checked


def write_archive(path, priority, by_stage):
    stages, references = 0, 0
    with path.open("wb") as binary:
        with gzip.GzipFile(filename="", mode="wb", fileobj=binary, mtime=0) as compressed:
            with io.TextIOWrapper(compressed, encoding="utf-8") as output:
                for (n_start, stage), entry in by_stage.items():
                    if entry["priority"] != priority:
                        continue
                    row = {"stage": stage, "n_start": n_start, "refs": entry["refs"]}
                    output.write(json.dumps(row, separators=(",", ":")) + "\n")
                    stages += 1
                    references += len(entry["refs"])
    return {"distinct ordered stages": stages, "stage occurrences": references}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, help="replay at most this many rows per arm")
    parser.add_argument("--output-dir", type=Path, default=HERE)
    args = parser.parse_args()
    by_stage, checked = collect(args.limit)
    for priority in ("stored", "signs", "other"):
        label = "replay_stages" if args.limit is None else "replay_stages_smoke"
        path = args.output_dir / f"{label}_{priority}.jsonl.gz"
        print(priority, write_archive(path, priority, by_stage), flush=True)
    print(dict(checked))


if __name__ == "__main__":
    main()
