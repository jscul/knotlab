"""Inspect completed histories in frozen order and seal the first controlled use."""

import argparse
from collections import Counter
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter

from grow import BATCH, COUNT, HERE, HISTORY_DIR, HORIZON, LAYER_SHA, OUT, PREVIOUS, ROOT, SEED
from grow import digest, file_digest, immutable, start, unpack, usable
from determination import verify_certificates


RUNNER = OUT / "runner"
ARCHIVE_REPLAY = ROOT / "experiments/SECOND-BINDING-20261203-001/SECOND-BINDING-20261203-001-E001_free_continuations/referee.py"


def independent_replay():
    spec = importlib.util.spec_from_file_location("_independent_growth_replay", ARCHIVE_REPLAY)
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    return reader


def runner_records():
    latest = {}
    path = RUNNER / "results.jsonl"
    if path.exists():
        for line in path.read_text().splitlines():
            row = json.loads(line)
            latest[row["case"]] = row
    return latest


def read_history(i, events):
    case = f"h{i:04d}"
    path = HISTORY_DIR / (case + ".json")
    event = events[case]
    if event["status"] != "ok":
        raise ValueError(f"history {case} is {event['status']}, so no later history can be selected")
    record = json.loads(path.read_bytes())
    if (record["base_sha256"] != LAYER_SHA or record["index"] != i or record["seed"] != SEED + i
            or record["accepted_births"] != HORIZON or event["result"]["births_sha256"] != record["births_sha256"]
            or [list(k) for k in usable(record["determination"])] != record["uses_to_test"]):
        raise ValueError("stored history has the wrong identity or candidate order")
    return record


def immutable_control(path, record, base, births, use, output, order):
    if not path.exists():
        import controls

        answer = controls.test_use(base, births, output, use, order, compare=True)
        immutable(path, {"case": record["case"], "births_sha256": record["births_sha256"],
                         "use": use, "output": output, "order": order,
                         "control_code_sha256": file_digest(HERE / "controls.py"), "result": answer})
    received = json.loads(path.read_bytes())
    if (received["births_sha256"] != record["births_sha256"] or received["use"] != use
            or received["output"] != output or received["order"] != order
            or received["control_code_sha256"] != file_digest(HERE / "controls.py")):
        raise ValueError("a recorded control was generated from a different source or use")
    return received["result"]


def words_seen(panel):
    return panel.get("before", []), panel.get("after", [])


def score_history(i, events):
    record = read_history(i, events)
    if not record["uses_to_test"]:
        return "negative", None
    base = list(start()["base"])
    births = list(map(tuple, unpack(record["births_zlib"], record["births_sha256"])))
    certificate = dict(record["determination"], twin_states_hex=unpack(record["twins_zlib"], record["twins_sha256"]))
    verify_certificates(base, births, certificate)
    for use, output in record["uses_to_test"]:
        for order in ("ascending", "descending"):
            path = OUT / "controls" / record["case"] / f"use{use:03d}_name{output}_{order}.json"
            answer = immutable_control(path, record, base, births, use, output, order)
            if answer["unresolved"]:
                note = {"case": record["case"], "history_index": i, "births_sha256": record["births_sha256"],
                        "use": use, "output": output, "order": order, "reason": answer["reason"],
                        "control_path": str(path.relative_to(ROOT)), "control_sha256": file_digest(path)}
                immutable(OUT / "unresolved.json", note)
                return "unresolved", note
            if answer["verified"]:
                panel, private = answer["panel"], answer["private"]
                before, after = words_seen(panel)
                if (not answer["candidate"] or not private["matched"] or private["panel"]["needed_start"]
                        or not panel["needed_start"] or len(before) != 8 or set(after) != set(before) - {"000", "111"}):
                    raise AssertionError("nonqualifying control marked as verified")
                referee = independent_replay()
                end = referee.endpoint_gate(tuple(base + births))
                prefixes = referee.certified_prefixes(tuple(base), tuple(births), end)
                offers = referee.offer_replay(tuple(base), tuple(births))
                if not end["passes"] or prefixes["prefixes_certified"] != len(births) or offers["failures"]:
                    raise AssertionError("selected history's independent offer or prefix check failed")
                preuse = base + births[:use - 1]
                needed = panel["needed_start"]
                selection = {
                    "case": record["case"], "history_index": i, "seed": SEED + i, "weighting": "W_pair",
                    "old_probability": 0.9, "cadence": 1, "horizon": HORIZON, "base": base, "births": births,
                    "base_sha256": LAYER_SHA, "births_sha256": record["births_sha256"],
                    "use": use, "output": output, "holder": output, "pre_use_real_holder": output, "joining": births[use-1],
                    "order": order, "support": answer["support"], "needed_start": needed,
                    "indispensable_starting_knots": [{"index": x, "members": base[x]} for x in needed],
                    "pre_use_stage": preuse, "pre_use_stage_sha256": digest(preuse),
                    "recorded_order": "0-based history, 1-based using birth, fresh output name, ascending then descending support.",
                    "raw_8_to_6": {"before": before, "after": after},
                    "deletion_witnesses": panel["deletion_witnesses"],
                    "control_path": str(path.relative_to(ROOT)), "control_sha256": file_digest(path),
                    "history_path": str((HISTORY_DIR / (record["case"] + ".json")).relative_to(ROOT)),
                    "start_regeneration_path": str((OUT / "origin.json").relative_to(ROOT)),
                    "source_digests": {str(p.relative_to(ROOT)): file_digest(p) for p in
                                       (HERE / "grow.py", HERE / "select.py", HERE / "controls.py", HERE / "contract.json",
                                        PREVIOUS / "determination.py", PREVIOUS / "growth.py", PREVIOUS / "gate_words.cpp",
                                        ARCHIVE_REPLAY, OUT / "origin.json")},
                    "independent_terminal_gate": end, "independent_all_prefixes": prefixes, "independent_offer_replay": offers,
                    "private_check": {"all_control_deletions_negative": True,
                                      "private_lower_necessary": private["panel"]["needed_start"]},
                }
                immutable(OUT / "selection.json", selection)
                return "selected", {"case": record["case"], "history_index": i, "use": use, "output": output,
                                    "order": order, "sha256": file_digest(OUT / "selection.json")}
    return "negative", None


def summary(state, ranked_count, events, stopping_record):
    reads = Counter()
    for path in (OUT / "controls").glob("*/*.json"):
        r = json.loads(path.read_text())["result"]
        reads["readings_examined"] += 1
        reads["positive_deletion_panels"] += int(r["candidate"])
        reads["matched"] += int(r["verified"])
        reads["unresolved"] += int(r["unresolved"])
    ordered = [events[f"h{i:04d}"] for i in range(ranked_count)]
    all_seconds = sum(event["seconds"] for event in events.values())
    phase_seconds = {phase: sum(x["result"]["seconds_by_phase"][phase] for x in events.values())
                     for phase in ("growth", "determination_and_compression")}
    receipts = sorted(str(p.relative_to(OUT)) for p in (OUT / "controls").glob("*/*.json"))
    complete = {
        "status": state, "ranked_histories": ranked_count, "ranked_births": ranked_count * HORIZON,
        "cap": COUNT, "completed_including_speculation": len(events),
        "speculative_indices_excluded": sorted(x["result"]["index"] for x in events.values() if x["result"]["index"] >= ranked_count),
        "unrun_histories": COUNT - len(events), "ranked_determined_names": sum(x["result"]["determined_names"] for x in ordered),
        "ranked_fresh_names": sum(x["result"]["fresh_names_examined"] for x in ordered),
        "ranked_eligible_uses": sum(len(x["result"]["later_uses"]) for x in ordered),
        "readings": dict(reads), "stopping_record": stopping_record, "control_receipts": receipts,
        "all_dispatched_worker_seconds": round(all_seconds, 5), "all_dispatched_phase_seconds": phase_seconds,
        "shared_runner": str(RUNNER.relative_to(ROOT)), "history_data": str(HISTORY_DIR.relative_to(ROOT)),
    }
    immutable(OUT / "summary.json", complete)
    return complete


def drive(classify_only=False):
    written = OUT / "summary.json"
    if written.is_file():
        return json.loads(written.read_text())
    cursor = 0
    while True:
        events = runner_records()
        while cursor < COUNT and f"h{cursor:04d}" in events:
            verdict, record = score_history(cursor, events)
            cursor += 1
            if verdict != "negative":
                return summary(verdict, cursor, events, record)
        if cursor == COUNT:
            return summary("exhausted", cursor, events, None)
        if len(events) != cursor:
            raise ValueError("unordered incomplete batch; wait for the active runner before selecting")
        print("Completed and ranked", cursor, "histories with no qualified binding.", flush=True)
        if classify_only:
            return {"status": "pending", "ranked": cursor}
        command = [sys.executable, "-B", str(ROOT / "scripts/longrun.py"), "run", "--out", str(RUNNER),
                   "--foreground", "--limit", str(min(BATCH, COUNT - cursor))]
        env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
        subprocess.run(command, cwd=ROOT, env=env, check=True)
        if len(runner_records()) == len(events):
            raise RuntimeError("shared runner finished without producing another ranked batch")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("drive", "classify"))
    args = cli.parse_args()
    began = perf_counter()
    result = drive(classify_only=args.mode == "classify")
    print(json.dumps(result, indent=2), flush=True)
    print("selection process elapsed", round(perf_counter() - began, 3), "seconds", flush=True)
