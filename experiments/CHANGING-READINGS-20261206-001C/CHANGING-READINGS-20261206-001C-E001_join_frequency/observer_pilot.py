"""Time the shared B observer on excluded records and a certified four-birth fixture."""

from argparse import ArgumentParser
from collections import Counter
import gzip
from hashlib import sha256
import json
from math import ceil
from pathlib import Path
from resource import getrusage, RUSAGE_SELF
from time import perf_counter

from frame_audit import ARMS, ROOT, require
from job import git_bytes, load_evaluate
from physical import CODE, NativeStage
import observe


BID = "CHANGING-READINGS-20261206-001B"
B_CODE = f"experiments/{BID}/{BID}-E001_separate_parts/observer.py"
REFERENCE = f"artifacts/{BID}/{BID}-E001_separate_parts/reference_template.json.gz"
OLD = "WEIGHTED-PASSING-20261205-001A"
PILOTS = f"artifacts/{OLD}/{OLD}-E001_sampling/pilot/families"
CAPS = (16, 24, 32)
LIMITS = {"colorings_per_pair": 384, "distinct_quartets": 8192, "conflicts_per_query": 60000,
          "backgrounds_per_comparison": 128, "original_private_measurement": True}
KNOWN = (((1, 21), 27), ((2, 20), 27), ((5, 22), 28), ((1, 27), 28))


class Stopwatch:
    def __init__(self, evaluate):
        self.evaluate = evaluate
        self.rows = []

    def __call__(self, base, prior, event, *, limits):
        now = perf_counter()
        found = self.evaluate(base, prior, event, limits=limits)
        self.rows.append({"birth": event["birth"], "offered": [event["held_pair"], event["third"]],
                          "class": found["status"], "seconds": perf_counter() - now,
                          "distinct_quartets": found.get("distinct_read_tables"), "graded_root": found.get("unresolved_reasons")})
        return found


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--write", type=Path)
    args = p.parse_args()
    evaluate = load_evaluate({"entry": B_CODE})
    reference_bytes = (ROOT / REFERENCE).read_bytes()
    data = json.loads(gzip.decompress(reference_bytes))["evidence"]
    positive = NativeStage(data["base"])
    for pair, third in KNOWN:
        require(positive.offer(pair, third)[5] == "accepted", "A published calibration spelling was refused")
    mark_clock = Stopwatch(evaluate)
    result = mark_clock(positive.base, tuple(positive.accepted[:-1]), positive.accepted[-1], limits=LIMITS)
    require(result["status"] == "qualified", "The shared prospective observer missed the certified original/private four-birth fixture")
    exclusions = []
    for bias in ARMS:
        path = f"{PILOTS}/{bias}/root-0.json.gz"
        blob = git_bytes(CODE, path)
        family = json.loads(gzip.decompress(blob))
        require(family["registration"]["kind"] == "timing_only_outcomes_excluded_from_inference",
                "The feasibility pilot would inspect a source from the evaluation frame")
        watch = Stopwatch(evaluate)
        run = observe.archived(family, watch, LIMITS, CAPS[-1], 512)
        exclusions.append({"legacy_file": path, "legacy_sha256": sha256(blob).hexdigest(),
                           "activity_at_32": run["eligible_birth_counts"], "per_distinct_eligible_accepted_prefix": watch.rows})
    all_calls = [r for e in exclusions for r in e["per_distinct_eligible_accepted_prefix"]]
    caps = {}
    for h in CAPS:
        rows = [r for r in all_calls if r["birth"] <= h]
        times = sorted(r["seconds"] for r in rows)
        caps[h] = {"distinct_eligible_prefixes": len(rows), "statuses": dict(Counter(r["class"] for r in rows)),
                   "cpu_proxy_seconds": sum(times), "largest_seconds": max(times, default=0),
                   "90th_percentile_seconds": times[ceil(.9 * len(times)) - 1] if times else None}
    out = {"proposal_draws": 0, "evaluation_frame_outcomes_read": 0, "observer_bytes_sha256": sha256((ROOT / B_CODE).read_bytes()).hexdigest(),
           "observer_limits": LIMITS, "calibration": {"published_fixture_sha256": sha256(reference_bytes).hexdigest(),
               "same_law_spellings": KNOWN, "result": mark_clock.rows[0],
               "axes": result["certificate"]["axes"], "loss": result["certificate"]["signed_lost_words"]},
           "excluded_historical_observer_clock": exclusions, "summaries": caps, "peak_memory_kib": getrusage(RUSAGE_SELF).ru_maxrss}
    text = json.dumps(out, sort_keys=True, indent=2) + "\n"
    if args.write:
        args.write.write_text(text)
    print(json.dumps({k: out[k] for k in ("calibration", "summaries", "peak_memory_kib", "observer_bytes_sha256")}, indent=2))


if __name__ == "__main__":
    main()
