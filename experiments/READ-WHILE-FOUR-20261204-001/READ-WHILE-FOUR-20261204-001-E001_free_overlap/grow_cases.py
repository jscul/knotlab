"""Generate all 100 frozen free histories and seal the complete pre-use eligibility list."""

import argparse
from collections import Counter
from datetime import datetime
from functools import cache
import importlib.util
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "growth"
SEED = 202612040500000
COUNT = 100
HORIZON = 600
FIXED = tuple(range(27))
ORIGIN_FAMILY = "FOUR-FROM-A-GROWN-LAYER-20261204-001/FOUR-FROM-A-GROWN-LAYER-20261204-001-E001_independent_start"
ORIGIN_SOURCE = ROOT / "experiments" / ORIGIN_FAMILY
SOURCE_DATA = ROOT / "artifacts" / ORIGIN_FAMILY / "growth"
REFEREE_PATH = ROOT / "experiments/SECOND-BINDING-20261203-001/SECOND-BINDING-20261203-001-E001_free_continuations/referee.py"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


origin = load_module("_overlap_grown_start", ORIGIN_SOURCE / "grow.py")
ref = load_module("_overlap_terminal_referee", REFEREE_PATH)


@cache
def base_laws():
    source = origin.start()
    base = source["base"]
    previous = json.loads((SOURCE_DATA / "start.json").read_bytes())
    replay = json.loads((SOURCE_DATA / "origin.json").read_bytes())
    if (tuple(map(tuple, previous["base"])) != base or tuple(map(tuple, replay["regenerated_thinned_knots"])) != base
            or not replay["source_order_and_evidence_equal"] or list(range(27)) != source["original_names"]
            or origin.digest(base) != origin.LAYER_SHA or len(base) != 32):
        raise ValueError("the starting layer is not the previously regenerated seed-one list")
    return base


def file_hashes(paths):
    return {str(p.relative_to(ROOT)): origin.file_digest(p) for p in paths}


def states_for_two_values(stage, holder):
    with Minisat22(bootstrap_with=ref.naes(stage)) as solver:
        if not solver.solve(assumptions=[-holder - 1]):
            raise AssertionError("the putative reading has no zero output")
        zero = sum(1 << (x - 1) for x in solver.get_model() if x > 0)
    width = 1 + max(v for knot in stage for v in knot)
    one = zero ^ ((1 << width) - 1)
    if (zero & (1 << holder) or not one & (1 << holder)
            or not ref.state_accepts(zero, stage) or not ref.state_accepts(one, stage)):
        raise AssertionError("explicit raw states failed to exhibit both outputs")
    return [hex(zero), hex(one)]


def preuse_checks(base, births, terminal):
    """Check every repeated use of every terminally determined fresh name at its own prefix."""
    checks, identified = [], []
    for entry in terminal["determined"]:
        holder = entry["output"]
        incident = [step for step, knot in enumerate(births, 1) if holder in knot]
        if not incident or incident[0] != entry["first_seen"]:
            raise AssertionError("the calculated first appearance differs")
        det = entry["determined_at"]
        first_stage = base + births[:det]
        if ref.exact_twin(first_stage, FIXED, holder) is not None:
            raise AssertionError("the reported first determining stage remains ambiguous")
        immediately_before = None
        if det > incident[0]:
            immediately_before = ref.exact_twin(base + births[:det-1], FIXED, holder)
            if immediately_before is None:
                raise AssertionError("the reported first determining stage was already determined")
        identified.append({"holder": holder, "introduced": incident[0], "determined_at": det,
                           "opposing_states_immediately_before_determination": immediately_before})
        for use in incident[1:]:
            stage = base + births[:use-1]
            opposing = ref.exact_twin(stage, FIXED, holder)
            is_reading = opposing is None
            if is_reading != (use > det):
                raise AssertionError("direct pre-use result disagrees with monotonic determination")
            row = {"use": use, "holder": holder, "introduced": incident[0], "determined_at": det,
                   "joining": births[use-1], "pre_use_stage_sha256": origin.digest(stage), "pre_use_knots": len(stage),
                   "pre_use_names": 1 + max(v for k in stage for v in k), "eligible": is_reading}
            if is_reading:
                row["states_with_holder_zero_and_one"] = states_for_two_values(stage, holder)
            else:
                row["opposing_states_hex"] = opposing
            checks.append(row)
    return sorted(checks, key=lambda row: (row["use"], row["holder"])), identified


def legal_prefixes(base, births):
    endpoint = ref.endpoint_gate(base + births)
    if not endpoint["passes"]:
        raise AssertionError("independent full endpoint checker refused")
    prefixes = ref.certified_prefixes(base, births, endpoint)
    offers = ref.offer_replay(base, births)
    if prefixes["prefixes_certified"] != len(births) or offers["failures"]:
        raise AssertionError("independent offer or individual prefix check failed")
    return {"endpoint": endpoint, "prefixes": prefixes, "offers": offers}


def cases():
    for i in range(COUNT):
        yield f"h{i:04d}", {"index": i, "seed": SEED + i}


def run(case_id, payload):
    i = payload["index"]
    if not 0 <= i < COUNT or case_id != f"h{i:04d}" or payload["seed"] != SEED + i:
        raise ValueError("history outside the frozen sequence")
    base = base_laws()
    t = perf_counter()
    raw, diagnostics = origin.generate(base, "pair", 1, 0.9, SEED + i, HORIZON)
    births = tuple(map(tuple, raw))
    generated = perf_counter()
    if (len(births) != HORIZON or diagnostics["accepted_batches"] != HORIZON
            or diagnostics["failed_intermediate_prefixes"]):
        raise ValueError("history ended before its registered horizon or has an invalid prefix")
    diagnostics.pop("seconds")
    terminal = origin.determine(base, births)
    origin.verify_certificates(base, births, terminal)
    checks, first = preuse_checks(base, births, terminal)
    classified = perf_counter()
    legal = legal_prefixes(base, births)
    audited = perf_counter()
    eligible = [(r["use"], r["holder"]) for r in checks if r["eligible"]]
    if eligible != origin.usable(terminal):
        raise AssertionError("independent pre-use roster differs from the exhaustive terminal screen")
    birth_blob, birth_sha = origin.packed(births)
    twins_blob, twins_sha = origin.packed(terminal.pop("twin_states_hex"))
    data = {"case": case_id, "index": i, "seed": SEED + i, "start_sha256": origin.LAYER_SHA,
            "weighting": "W_pair", "old_probability": 0.9, "cadence": 1, "accepted_births": HORIZON,
            "growth": diagnostics, "births_zlib": birth_blob, "births_sha256": birth_sha,
            "twins_zlib": twins_blob, "twins_sha256": twins_sha, "determination": terminal,
            "first_determining_stages": first, "preuse_checks": checks, "independent_gate_and_prefixes": legal}
    path = OUT / "histories" / (case_id + ".json")
    origin.immutable(path, data)
    return {"case": case_id, "index": i, "seed": SEED + i, "births_sha256": birth_sha,
            "stored_history_sha256": origin.file_digest(path), "fresh_names": terminal["examined"],
            "determined_holders": len(terminal["determined"]), "eligible_uses": len(eligible),
            "seconds": {"generation": generated - t, "functional_and_preuse_checks": classified - generated,
                        "independent_gate_and_prefixes": audited - classified, "storage": perf_counter() - audited}}


def calibrate():
    base = base_laws()
    archive = SOURCE_DATA / "histories/h0009.json"
    fixture = json.loads(archive.read_bytes())
    births = tuple(map(tuple, origin.unpack(fixture["births_zlib"], fixture["births_sha256"])))
    began = perf_counter()
    record = origin.determine(base, births)
    origin.verify_certificates(base, births, record)
    checks, first = preuse_checks(base, births, record)
    legal = legal_prefixes(base, births)
    eligible = [[r["use"], r["holder"]] for r in checks if r["eligible"]]
    if eligible != [[379, 27], [458, 27], [483, 27], [566, 27]] or first[0]["determined_at"] != 364:
        raise AssertionError("the archive ambiguity/eligibility calibration failed")
    frozen = json.loads((SOURCE_DATA / "selection.json").read_bytes())
    first_use = next(row for row in checks if row["eligible"])
    if first_use["pre_use_stage_sha256"] != frozen["pre_use_stage_sha256"]:
        raise AssertionError("canonical pre-use digest differs from the sealed old stage")
    elapsed = perf_counter() - began
    result = {"fixture_case": fixture["case"], "source": file_hashes([archive, SOURCE_DATA / "selection.json"]),
              "eligible": eligible, "first_determining_prefixes": first, "preuse_checks": checks,
              "independent_gate_and_prefixes": legal, "first_eligible_prefix_sha256": first_use["pre_use_stage_sha256"]}
    origin.immutable(OUT / "eligibility_calibration.json", result)
    print("Prior fixture", eligible, "in", round(elapsed, 3), "seconds.")


def seal():
    base = base_laws()
    latest = {}
    for line in (OUT / "runner/results.jsonl").read_text().splitlines():
        event = json.loads(line)
        latest[event["case"]] = event
    if set(latest) != {f"h{i:04d}" for i in range(COUNT)} or any(e["status"] != "ok" for e in latest.values()):
        raise ValueError("all 100 complete successful histories are required before sealing")
    eligible = []
    histogram = Counter()
    counts = Counter()
    phase = Counter()
    histories, raw_hashes = {}, {}
    for i in range(COUNT):
        case = f"h{i:04d}"
        receipt = latest[case]["result"]
        p = OUT / "histories" / (case + ".json")
        row = json.loads(p.read_bytes())
        file_sha = origin.file_digest(p)
        if (row["case"] != case or row["index"] != i or row["seed"] != SEED + i or row["start_sha256"] != origin.LAYER_SHA
                or row["births_sha256"] != receipt["births_sha256"] or file_sha != receipt["stored_history_sha256"]):
            raise ValueError("archived history identity changed")
        births = tuple(map(tuple, origin.unpack(row["births_zlib"], row["births_sha256"])))
        terminal = dict(row["determination"], twin_states_hex=origin.unpack(row["twins_zlib"], row["twins_sha256"]))
        origin.verify_certificates(base, births, terminal)
        if (len(births) != HORIZON or row["independent_gate_and_prefixes"]["prefixes"]["prefixes_certified"] != HORIZON
                or row["independent_gate_and_prefixes"]["offers"]["failures"]):
            raise ValueError("incomplete legal-prefix record")
        relpath = str(p.relative_to(ROOT))
        histories[relpath] = file_sha
        raw_hashes[case] = {"births_sha256": row["births_sha256"], "disagreement_states_sha256": row["twins_sha256"]}
        use_count = 0
        for candidate in row["preuse_checks"]:
            if not candidate["eligible"]:
                counts["ambiguous_uses_of_terminally_determined_names"] += 1
                continue
            j = candidate["use"]
            prefix = base + births[:j-1]
            if (candidate["pre_use_stage_sha256"] != origin.digest(prefix) or births[j-1] != tuple(candidate["joining"])
                    or candidate["holder"] not in births[j-1]):
                raise ValueError("actual joined name or matching pre-use prefix differs")
            eligible.append({"case": case, "index": i, **candidate, "history_path": relpath,
                             "births_sha256": row["births_sha256"], "pre_use_stage": prefix})
            use_count += 1
        if use_count != receipt["eligible_uses"]:
            raise AssertionError("the generator and seal disagree on eligible uses")
        histogram[use_count] += 1
        counts.update({"histories": 1, "accepted_births": len(births), "fresh_names": receipt["fresh_names"],
                       "terminal_determined_names": receipt["determined_holders"], "eligible_uses": use_count,
                       "histories_with_eligible_use": int(use_count > 0)})
        phase.update(receipt["seconds"])
    if sorted(eligible, key=lambda r: (r["index"], r["use"], r["holder"])) != eligible:
        raise ValueError("eligibility roster is out of frozen order")
    finishes = [datetime.fromisoformat(e["finished_at"]) for e in latest.values()]
    manifest_paths = [HERE / "grow_cases.py", HERE / "contract.json", ORIGIN_SOURCE / "grow.py",
                      origin.PREVIOUS / "determination.py", origin.PREVIOUS / "growth.py", origin.PREVIOUS / "gate_words.cpp",
                      origin.SOURCE, origin.ISO, REFEREE_PATH, SOURCE_DATA / "start.json", SOURCE_DATA / "origin.json",
                      OUT / "eligibility_calibration.json"]
    ledger = {"base": base, "base_sha256": origin.LAYER_SHA, "fixed_inputs": FIXED, "seed_base": SEED,
              "history_count": COUNT, "horizon": HORIZON, "weighting": "W_pair", "old_probability": 0.9, "cadence": 1,
              "inputs": file_hashes(manifest_paths), "histories": histories, "raw_hashes": raw_hashes,
              "counts": dict(counts), "histories_by_eligible_uses": dict(sorted(histogram.items())),
              "eligible": eligible,
              "metric": "The unchanged pre-use stage admits no opposite holder values at a shared complete original input; both output values are attained.",
              "phases_worker_seconds": dict(phase), "seconds_from_first_to_last_return": (max(finishes) - min(finishes)).total_seconds(),
              "total_worker_seconds": sum(e["seconds"] for e in latest.values())}
    origin.immutable(OUT / "eligibility.json", ledger)
    print(json.dumps({"counts": ledger["counts"], "histories_by_eligible_uses": ledger["histories_by_eligible_uses"],
                      "events": [(r["case"], r["use"], r["holder"]) for r in eligible],
                      "sha256": origin.file_digest(OUT / "eligibility.json")}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("calibrate", "seal"))
    mode = parser.parse_args().mode
    (calibrate if mode == "calibrate" else seal)()
