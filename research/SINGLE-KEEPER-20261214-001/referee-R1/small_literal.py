"""Check singleton restorations from the projected literal eight-name predicate."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter

from small_replay import HERE

from replay_literal import replay, truth_table_validation


def singleton_scenarios(event):
    return [scenario for scenario in event["all_subsets"]
            if len(scenario["omitted"]) <= 1 and "queries" in scenario]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--event", nargs=2, type=int, action="append", metavar=("SEED", "BIRTH"), required=True)
    parser.add_argument("--prefix", type=int)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    sys.setrecursionlimit(5000)
    input_path = HERE / "small_results.json"
    raw = input_path.read_bytes()
    events = {(row["seed"], row["birth"]): row for row in json.loads(raw)["events"]}
    output = []
    started = perf_counter()
    for key in args.event:
        event = events[tuple(key)]
        rows = []
        for scenario in singleton_scenarios(event):
            omitted = tuple(scenario["omitted"])
            cases = [(tuple(row["pair"]), row) for row in scenario["queries"]]
            print(key, "omitted", omitted, flush=True)
            rows.append(replay(event, omitted, cases, args.prefix, "guided"))
            if args.prefix is not None:
                break
        output.append({"seed": event["seed"], "birth": event["birth"], "replays": rows})
    with args.output.open("x") as stream:
        json.dump({"tapes_sha256": sha256(raw).hexdigest(), "prefix": args.prefix,
                   "events": output, "truth_table_validation": truth_table_validation(),
                   "elapsed_seconds": perf_counter() - started,
                   "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss}, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
