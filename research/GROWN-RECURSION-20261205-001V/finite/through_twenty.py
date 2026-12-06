"""Extend the first passing sealed V schedule through the registered cutoff."""

from hashlib import sha256
from pathlib import Path
from time import perf_counter
import json
import resource

import trace


HERE, ROOT = trace.HERE, trace.ROOT
SCREEN_SEAL = "3ca1a2db8a65f1dc6d91cfe3adbc53e63217fc10"
SCREEN_SHA = "466dbe5f8d7763512af8233013f653dfc7f5f083f29af8bbecd4175335f30597"
BOUND = 20


def replay_short(o, current, previous):
    """Check the full sealed short prefix without comparing timing fields."""
    for actual, archived in zip(current["steps"][:4], previous["steps"], strict=True):
        body = lambda x: {key: value for key, value in x.items() if key != "seconds"}
        trace.require("seconds" in actual and o.json_value(body(actual)) == body(archived),
                      "The extended replay changes its sealed short prefix")


def main():
    trace.limit()
    overall = perf_counter()
    o, compact, prior_refs = trace.interfaces()
    input_file = (HERE / "screen.json.gz").relative_to(ROOT)
    screened, seen = trace.read(SCREEN_SEAL, input_file)
    code_ref = trace.bound(SCREEN_SEAL, (HERE / "trace.py").relative_to(ROOT))
    calibration_ref = trace.bound(SCREEN_SEAL, (HERE / "calibration.json").relative_to(ROOT))
    trace.require(seen["sha256"] == SCREEN_SHA and code_ref["sha256"] == screened["implementation_sha256"]
                  and len(screened["short_results"]) == len(trace.RULES) and screened["new_draws"] == 0,
                  "The sealed short screen differs")
    starts = [row for row in screened["short_results"] if row["first_break"] is None]
    trace.require([row["rule"] for row in starts] == screened["passed_rules"]
                  and starts[0]["rule"] == [40, 28] and all(row["completed_and_enrolled"] == 4 for row in starts),
                  "The risk set or its first declared order differs")
    origin, proof = trace.source(o)
    origin["references"]["O_kernels"] = prior_refs
    trace.require(o.json_value(origin) == screened["source"]
                  and proof["assembled_sha256"] == screened["source_proof"]["assembled_sha256"], "The source for the full replay has changed")
    max_short = max(step["seconds"] for row in starts for step in row["steps"])
    predicted = max_short * BOUND * (9 + 3 * BOUND) / 21 * ((45 + BOUND) / 49) ** 3
    trace.require(predicted < 7200, "The projected extension exceeds the declared experimental budget")
    target = HERE / "twenty.json.gz"
    trace.require(not target.exists(), "The selected-depth certificate already exists")
    begins = perf_counter()
    reports = []
    gate = o.sat.gate_book()
    for old in starts:
        detail = trace.schedule(o, compact, origin, tuple(old["rule"]), BOUND, book=gate)
        replay_short(o, detail, old)
        reports.append(detail)
        print(json.dumps(trace.short_report(detail), separators=(",", ":")), flush=True)
        if detail["first_break"] is None:
            break
    result = {"input": {"screen": seen, "trace": code_ref, "calibration": calibration_ref},
              "source": origin, "bound": BOUND, "screened_passers_order": screened["passed_rules"],
              "cases": reports, "summary": [trace.short_report(case) for case in reports],
              "first_full_20": next((case["rule"] for case in reports if case["first_break"] is None), None),
              "implementation_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "pilot_max_step_seconds": max_short, "conservative_projected_seconds": predicted,
              "measured_case_seconds": perf_counter() - begins, "total_seconds": perf_counter() - overall,
              "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, "new_draws": 0}
    digest = o.persist(target, result, exclusive=True)
    with (HERE / "twenty_summary.json").open("x") as out:
        compact_result = {k: v for k, v in result.items() if k not in ("source", "cases")}
        compact_result.update(certificate=target.relative_to(ROOT).as_posix(), sha256=digest)
        out.write(json.dumps(compact_result, indent=2) + "\n")
    print(json.dumps(compact_result, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
