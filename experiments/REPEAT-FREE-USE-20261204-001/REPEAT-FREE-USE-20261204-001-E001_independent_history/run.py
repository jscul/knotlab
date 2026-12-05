"""Run the single chronological history. A control is decided before the next actual draw."""

import argparse
import gzip
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from time import monotonic

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name
FROZEN = "f014739d9bb4e429e5d087d815de85b7a4843073"
DONOR = "fb78ebe2d1bac96d21ab43bd0bb6ff06f0a61e53"


def encoded(data):
    return (json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n").encode()


def write_data(path, data, compressed=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    content = encoded(data)
    if compressed:
        content = gzip.compress(content, compresslevel=5, mtime=0)
    temp = path.with_suffix(path.suffix + ".partial")
    temp.write_bytes(content)
    temp.replace(path)
    return hashlib.sha256(content).hexdigest()


def save_candidate(candidate, controls):
    content = encoded(candidate)
    digest = hashlib.sha256(content).hexdigest()
    path = OUT / "readings" / "candidates" / f"{digest}.json"
    assert write_data(path, candidate) == digest
    prefix = [sys.executable, "-B", str(FAMILY / "control/compare.py")]
    arguments = ["--candidate", str(path), "--sha", digest]
    qualified = subprocess.run(prefix + ["match"] + arguments, cwd=ROOT, check=True,
                               text=True, capture_output=True)
    selection = json.loads(qualified.stdout.splitlines()[-1])
    entry = {"candidate": str(path.relative_to(ROOT)), "sha256": digest, **selection}
    controls.append(entry)
    print("control", candidate["use"], candidate["holder"], digest, selection["matched"], flush=True)
    if not selection["matched"]:
        return None
    subprocess.run(prefix + ["score"] + arguments + ["--selection-sha", selection["selected_sha256"]],
                   cwd=ROOT, check=True)
    folder = OUT / "control" / f'birth-{candidate["use"]:04d}-holder-{candidate["holder"]:04d}-{digest}'
    measured = json.loads((folder / "deletions.json").read_bytes())
    assert measured["number_of_singletons"] == len(candidate["base"])
    assert measured["private_positive_singletons"] == 0
    assert measured["real_positive_singletons"] == candidate["qualifying_raw_cut_indices"]
    entry["cut_measurement"] = str((folder / "deletions.json").relative_to(ROOT))
    return {"witness": entry, "birth": candidate["use"], "holder": candidate["holder"],
            "source_birth": candidate["source_birth"], "lower_knots": measured["real_positive_singletons"]}


def run():
    sys.path.insert(0, str(FAMILY / "growth"))
    from history_growth import frozen_source, run_until

    sys.path.insert(0, str(FAMILY / "readings"))
    from reader import Reader

    base, _ = frozen_source(FROZEN, DONOR)
    controls = []
    timer = monotonic()
    read_dir = OUT / "readings"
    read_dir.mkdir(parents=True, exist_ok=True)
    with Reader(base) as reader, (read_dir / "live.jsonl").open("w") as live:
        def observe(birth, knot, stage, *, offer):
            assert len(stage) == len(base) + birth and stage[-1] == knot
            result = reader.observe(knot, offer, on_positive=lambda c: save_candidate(c, controls))
            snap = {"birth": birth, "knot": knot, "held_pair": offer["held_pair"],
                    "determining_sources_so_far": len(reader.sources), "control_attempts": len(controls)}
            live.write(encoded(snap).decode())
            live.flush()
            if birth % 25 == 0 or reader.stop_result:
                print("observed", birth, "sources", len(reader.sources), "controls", len(controls),
                      "elapsed_seconds", round(monotonic()-timer, 2), flush=True)
            return reader.stop_result

        history = run_until(observe, tag="history", frozen=FROZEN, donor_seal=DONOR)
        summary = reader.summary()
        receipts = {}
        for name in ("prefixes", "sources", "uses"):
            path = read_dir / f"{name}.json.gz"
            receipts[str(path.relative_to(ROOT))] = write_data(path, getattr(reader, name), compressed=True)
    history_path = OUT / "growth/history.json"
    receipts[str(history_path.relative_to(ROOT))] = hashlib.sha256(history_path.read_bytes()).hexdigest()
    report = {"frozen": FROZEN, "donor": DONOR, "history_stop": history["stop"],
              "accepted_births": history["terminal_birth"], "growth_counts": history["upper_raw_counts"],
              "decision": history["decision"], "controls": controls, "reader": summary, "sha256": receipts}
    write_data(OUT / "result.json", report)
    print("complete", history["terminal_birth"], history["stop"], len(controls), flush=True)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    run()
