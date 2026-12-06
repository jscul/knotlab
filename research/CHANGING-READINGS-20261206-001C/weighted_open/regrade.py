"""Check only frozen sampled offers, with the unchanged exact event grader."""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from functools import cache
import gzip
from hashlib import sha256
from itertools import accumulate
import json
from math import ceil, comb, isclose, lcm
import os
from random import Random
from subprocess import run as subprocess_run, TimeoutExpired
import sys
from tempfile import NamedTemporaryFile
from time import perf_counter

from frame import (C_DIR, HERE, LIMITS, ROOT, STATUSES, detached_inputs, digest, exact, git_bytes,
                   load, open_frame, packed, pilot_inputs, require)


OBSERVER_SEAL = "fe004e48c0b89856faf9822238bed9a3e959c919"
SUPPORT_SEAL = "a0aa4e9e277ff2ec7aaa258f041d95e11163bca1"
SEED_NAMESPACE = "Prespatial Labs/CHANGING-READINGS-20261206-001C/weighted-open/iid-v1"
WORKERS = 4
CASE_TIMEOUT_SECONDS = 200
CASE_MEMORY = 2 * 1024**3
TOTAL_RUNTIME = 58 * 60
PLAN = None


def write_once(path, data):
    contents = packed(data) + b"\n"
    if path.suffix == ".gz":
        contents = gzip.compress(contents, mtime=0)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.", delete=False) as scratch:
        scratch.write(contents)
        temp_path = scratch.name
    try:
        os.link(temp_path, path)
    finally:
        os.unlink(temp_path)
    return sha256(contents).hexdigest()


def read_file(path):
    contents = path.read_bytes()
    return json.loads(gzip.decompress(contents) if path.suffix == ".gz" else contents), sha256(contents).hexdigest()


def import_bound(revision, files):
    authority = []
    for file in files:
        immutable = git_bytes(revision, file)
        require(immutable == (ROOT / file).read_bytes(), f"Scoring dependency changed since {revision}: {file}")
        authority.append({"revision": revision, "path": str(file), "sha256": sha256(immutable).hexdigest()})
    return authority


@cache
def scorer():
    spec = load(SUPPORT_SEAL, C_DIR / "settings.json")[0]["observer"]
    require(spec["seal"] == OBSERVER_SEAL, "A different observer was specified")
    c_files = [C_DIR / x for x in ("resolve.py", "job.py", "observe.py", "physical.py", "frame_audit.py", "intervals.py")]
    authority = import_bound(SUPPORT_SEAL, c_files) + import_bound(OBSERVER_SEAL, spec["files"])
    sys.path.insert(0, str(ROOT / C_DIR))
    try:
        from resolve import support_necessary
        from job import load_evaluate
    finally:
        sys.path.pop(0)
    return support_necessary, load_evaluate(spec), authority


def verify_event(base, prior, event):
    stage = list(base) + [e["knot"] for e in prior]
    require({v for k in base for v in k} == set(range(27)) and len(set(map(tuple, stage))) == len(stage), "Detached raw roster")
    payer, third = event["held_pair"], event["third"]
    payers = [i for i, knot in enumerate(stage) if set(payer) <= set(knot)]
    knot = sorted(payer + [third])
    require(event["birth"] == len(prior) + 1 and event["verdict"] == "accepted" and payer == sorted(payer)
            and payers == event["payer_roster_indices"] and bool(payers) and len(set(knot)) == 3
            and 0 <= third <= max(x for k in stage for x in k) and knot not in stage and knot == event["knot"]
            and digest(stage + [knot]) == event["stage_sha256"], "The sealed detached offer changed")
    return digest(stage)


def score(base, prior, event):
    before = verify_event(base, prior, event)
    necessary, evaluate, authority = scorer()
    evidence = necessary(base, prior, event)
    require(evidence["before_stage_sha256"] == before, "The support test used a different prefix")
    if not evidence["possible_output_pairs"]:
        result = {"status": "absent", "reason": "no_common_private_support_for_any_first_joint_paid_pair"}
    else:
        result = evaluate(base, prior, event, limits=LIMITS)
        require(result["before_sha256"] == before and result["actual_offer"] == event, "The observer graded a different offer")
    require(result["status"] in STATUSES, "Unrecognized exact grader verdict")
    return {"prior_sha256": digest(prior), "before_stage_sha256": before, "event": event,
            "limits": LIMITS, "authority": authority, "necessary_support": evidence, "result": result,
            "offer_is_counterfactual": True, "new_physical_draws": 0}


def pilot_cell(case_id):
    _, controls = pilot_inputs()
    row = next(r for r in controls if r["id"] == case_id)
    started = perf_counter()
    result = score(row["base"], row["prior"], row["event"])
    if row["kind"] == "qualified":
        require(result["result"]["status"] == "qualified", "Higher-limit calibration missed a known positive")
    print(json.dumps({"id": case_id, "kind": row["kind"], "lower_sha256": digest(row["base"]),
                      "grade": result, "seconds": perf_counter() - started}))


def run_pilot():
    source, controls = pilot_inputs()

    def timed(row):
        command = ["prlimit", f"--as={CASE_MEMORY}", "--", sys.executable, "-B", __file__, "pilot-cell", row["id"]]
        started = perf_counter()
        try:
            child = subprocess_run(command, cwd=ROOT, capture_output=True, text=True, timeout=CASE_TIMEOUT_SECONDS, check=True)
        except TimeoutExpired:
            return {"id": row["id"], "kind": row["kind"], "lower_sha256": digest(row["base"]), "status": "timed_out",
                    "wall_seconds": perf_counter() - started}
        return json.loads(child.stdout) | {"wall_seconds": perf_counter() - started}

    started = perf_counter()
    with ThreadPoolExecutor(max_workers=WORKERS) as executor:
        rows = list(executor.map(timed, controls))
    capped = [r for r in rows if r["kind"] == "unresolved"]
    require(len(capped) == 6 and any(r.get("grade", {}).get("result", {}).get("status") == "qualified"
                                     and r["kind"] == "qualified" for r in rows), "Calibrations are incomplete")
    # Two times the worst excluded wall time, rounded up to five seconds, plus two minutes of overhead.
    maximum = max(r["wall_seconds"] for r in capped)
    conservative_cell_seconds = 2 * (5 * ceil(maximum / 5))
    planned_seconds_64 = ceil(64 / WORKERS) * conservative_cell_seconds + 120
    decision = 64 if planned_seconds_64 <= TOTAL_RUNTIME and all("grade" in r for r in capped) else 32
    result = {"prior_excluded_pilot_sha256": source, "rows": rows, "workers": WORKERS, "case_memory_bytes": CASE_MEMORY,
              "case_timeout_seconds": CASE_TIMEOUT_SECONDS, "overall_seconds": perf_counter() - started,
              "slowest_open_cell_seconds": maximum, "forecast_seconds_for_64": planned_seconds_64,
              "forecast_seconds_for_32": ceil(32 / WORKERS) * conservative_cell_seconds + 120,
              "decision_n": decision, "new_physical_draws": 0, "production_outcomes_read": 0}
    print(write_once(HERE / "pilot.json.gz", result))
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}))


def draw_plan():
    frame = open_frame()
    pilot, pilot_hash = read_file(HERE / "pilot.json.gz")
    require(pilot["production_outcomes_read"] == pilot["new_physical_draws"] == 0 and pilot["decision_n"] in (32, 64)
            and all(r["lower_sha256"] not in frame["lower_digests"] for r in pilot["rows"]), "Timing calibration overlaps the primary lower roster")
    rows = frame.pop("rows")
    frame.pop("lower_digests")
    masses = [Fraction(*r["mass"]) for r in rows]
    multiplier = lcm(*(w.denominator for w in masses))
    thresholds = tuple(accumulate(w.numerator * (multiplier // w.denominator) for w in masses))
    seed = int(digest([SEED_NAMESPACE, frame["primary_aggregate_sha256"]]), 16)
    rng = Random(seed)
    count = pilot["decision_n"]
    positions = []
    for slot in range(count):
        ticket = rng.randrange(thresholds[-1])
        index = bisect_right(thresholds, ticket)
        positions.append({"slot": slot, "ticket": ticket, "index": index, "id": rows[index]["id"]})
    sampled = sorted({pos["index"] for pos in positions})
    source_files = {p.name: sha256(p.read_bytes()).hexdigest() for p in (HERE / "frame.py", HERE / "regrade.py")}
    source_files["registration.md"] = sha256((HERE / "registration.md").read_bytes()).hexdigest()
    return {"schema": 1, "registration": source_files, "frame": frame, "complete_weight_index_sha256": digest(rows),
            "pilot_sha256": pilot_hash, "pilot_forecast_seconds_for_n": pilot[f"forecast_seconds_for_{count}"],
            "n": count, "method": "global iid PPS with replacement over exact combined unresolved influence",
            "seed_namespace": SEED_NAMESPACE, "seed": seed, "integer_weight_multiplier": multiplier, "ticket_count": thresholds[-1],
            "slots": positions, "unique_rows": [rows[i] for i in sampled], "limits": LIMITS,
            "rules": {"workers": WORKERS, "case_timeout_seconds": CASE_TIMEOUT_SECONDS, "case_memory_bytes": CASE_MEMORY,
                      "total_runtime_seconds": TOTAL_RUNTIME, "unresolved": "negative in lower count, positive in upper count",
                      "duplicates": "grade once, count every slot", "stop": "never replace a sampled or censored slot"},
            "new_physical_draws": 0}


def setup(params):
    global PLAN
    frozen, checksum = read_file(HERE / "frozen.json")
    require(params["freeze"] == checksum and frozen == draw_plan(), "The sealed choice list or its dependencies changed")
    PLAN = frozen | {"sha256": checksum}
    scorer()


def cases():
    require(PLAN is not None, "Freeze the draw before opening any sampled outcome")
    for row in PLAN["unique_rows"]:
        yield row["id"], row


def run(case_id, row):
    require(row["id"] == case_id and row in PLAN["unique_rows"], "Only sampled open cases may be opened")
    file = HERE / "cases" / (case_id + ".json.gz")
    if not file.is_file():
        started = perf_counter()
        base, prior, event = detached_inputs(row)
        require(event["raw_draw"] == row["prefix"]["first_raw"] and event["birth"] == row["age"] + 1,
                "The sampled choice was attached to a different raw risk interval")
        result = score(base, prior, event)
        write_once(file, {"case": case_id, "frozen_sha256": PLAN["sha256"], "input": row, "score": result,
                          "seconds": perf_counter() - started})
    receipt, checksum = read_file(file)
    require(receipt["case"] == case_id and receipt["input"] == row and receipt["frozen_sha256"] == PLAN["sha256"],
            "The saved cell does not certify the sampled row")
    return {"case": case_id, "sha256": checksum, "status": receipt["score"]["result"]["status"], "seconds": receipt["seconds"]}


def exact_upper(k, n, alpha):
    """Invert the finite binomial lower tail by bisection."""
    if k == n:
        return 1.0
    if k == 0:
        return 1 - alpha ** (1 / n)
    left, right = 0.0, 1.0
    for _ in range(60):
        p = (left + right) / 2
        tail = sum(comb(n, j) * p**j * (1 - p)**(n - j) for j in range(k + 1))
        if tail > alpha:
            left = p
        else:
            right = p
    return (left + right) / 2


def interval_fixture():
    for n in (1, 32, 64):
        for alpha in (.025, .05):
            bounds = [exact_upper(k, n, alpha) for k in range(n + 1)]
            require(bounds == sorted(bounds) and bounds[-1] == 1.0, "Bound is nonmonotone")
            require(all(isclose(sum(comb(n, j) * p**j * (1 - p)**(n - j) for j in range(k + 1)), alpha,
                                rel_tol=1e-12) for k, p in enumerate(bounds[:-1])), "Endpoint does not invert its binomial tail")


def report(freeze):
    interval_fixture()
    setup({"freeze": freeze})
    case_results = {}
    for case, row in cases():
        file = HERE / "cases" / (case + ".json.gz")
        if not file.is_file():
            case_results[case] = {"status": "unresolved", "reason": "no_saved_scientific_verdict"}
            continue
        saved, checksum = read_file(file)
        score = saved["score"]
        require(saved["input"] == row and saved["case"] == case and saved["frozen_sha256"] == freeze
                and score["new_physical_draws"] == 0 and score["offer_is_counterfactual"] and score["event"] == row["event"],
                "The case receipt is not from the registered resolution run")
        case_results[case] = {"status": score["result"]["status"], "sha256": checksum, "seconds": saved["seconds"],
                              "reason": score["result"].get("reason"),
                              "unresolved_reasons": score["result"].get("unresolved_reasons", []),
                              "distinct_read_tables": score["result"].get("distinct_read_tables")}
    slots = [slot | {"status": case_results[slot["id"]]["status"]} for slot in PLAN["slots"]]
    status_counts = Counter(slot["status"] for slot in slots)
    unique_counts = Counter(case["status"] for case in case_results.values())
    n = PLAN["n"]
    k_low = status_counts["qualified"]
    k_high = k_low + status_counts["unresolved"]
    fraction = (Fraction(k_low, n), Fraction(k_high, n))
    baseline = Fraction(*PLAN["frame"]["verified_mean"])
    open_component = Fraction(*PLAN["frame"]["unresolved_mean"])
    moved = tuple(baseline + open_component * f for f in fraction)
    two_sided = 1 - exact_upper(n - k_low, n, .025), exact_upper(k_high, n, .025)
    one_sided_upper = exact_upper(k_high, n, .05)
    transformed = tuple(float(baseline) + float(open_component) * f for f in two_sided)
    result = {"freeze_sha256": freeze, "scope": "conditional on the sealed 256 physical tapes and their first-stage menu sample",
              "frame": PLAN["frame"], "n": n, "distinct_sampled_cases": len(case_results), "slots": slots, "unique_results": case_results,
              "counts": dict(status_counts), "distinct_counts": dict(unique_counts), "true_success_count_bounds": [k_low, k_high],
              "resolved_component_point_bounds": list(map(exact, fraction)), "resolved_component_joint_95_bounds": two_sided,
              "resolved_component_one_sided_95_upper": one_sided_upper,
              "updated_full_window_point_bounds": list(map(exact, moved)), "updated_full_window_point_bounds_decimal": list(map(float, moved)),
              "updated_full_window_joint_95_bounds": transformed,
              "updated_full_window_one_sided_95_upper": float(baseline) + float(open_component) * one_sided_upper,
              "propagates_conditional_second_stage_sampling_only": True, "new_physical_draws": 0}
    checksum = write_once(HERE / "result.json.gz", result)
    print(json.dumps({k: v for k, v in result.items() if k not in {"frame", "slots", "unique_results"}} | {"result_sha256": checksum}))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("pilot")
    modes.add_parser("freeze")
    modes.add_parser("interval-fixture")
    modes.add_parser("pilot-cell").add_argument("case")
    modes.add_parser("report").add_argument("freeze")
    args = parser.parse_args()
    if args.mode == "pilot":
        run_pilot()
    elif args.mode == "pilot-cell":
        pilot_cell(args.case)
    elif args.mode == "freeze":
        plan = draw_plan()
        print(json.dumps({"freeze_sha256": write_once(HERE / "frozen.json", plan), "n": plan["n"],
                          "unique": len(plan["unique_rows"]), "pilot_forecast_seconds": plan["pilot_forecast_seconds_for_n"]}))
    elif args.mode == "interval-fixture":
        interval_fixture()
    else:
        report(args.freeze)
