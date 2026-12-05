"""Continue the registered stream and finish each signed intervention before the next offer."""

import argparse
import gzip
import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from time import monotonic, sleep

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name
FROZEN = "aff6b65a7b5c5adf08e54a64ebb6e78582a18e16"


def encode(value):
    return (json.dumps(value, separators=(",", ":"), sort_keys=True) + "\n").encode()


def save(path, value, *, compress=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = encode(value)
    if compress:
        data = gzip.compress(data, mtime=0)
    if path.exists():
        if data != path.read_bytes():
            raise ValueError(f"Replay differs from the issued record at {path}")
    else:
        tmp = path.with_suffix(path.suffix + ".partial")
        tmp.write_bytes(data)
        tmp.replace(path)
    return hashlib.sha256(data).hexdigest()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def compare(candidate, attempts, await_control):
    digest = hashlib.sha256(encode(candidate)).hexdigest()
    path = OUT / "readings" / "candidates" / (digest + ".json")
    assert save(path, candidate) == digest
    print("testing signed candidate", candidate["use"], candidate["target"], digest, flush=True)
    ready = FAMILY / "control_ready.json"
    if await_control:
        while not ready.exists():
            sleep(2)
    receipt = json.loads(ready.read_bytes())
    for file, expected in receipt["source_hashes"].items():
        if hashlib.sha256((ROOT / file).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Private comparator differs from its issued source: {file}")
    cmd = [sys.executable, "-B", str(FAMILY / "control/compare.py"),
           "--candidate", str(path), "--sha", digest]
    process = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if process.returncode:
        raise RuntimeError(process.stdout + "\n" + process.stderr)
    proof = json.loads(process.stdout.strip().splitlines()[-1])
    entry = {"use": candidate["use"], "target": candidate["target"], "partner": candidate.get("partner"),
             "candidate": str(path.relative_to(ROOT)), "candidate_sha256": digest, "private": proof}
    attempts.append(entry)
    print("private comparison", candidate["use"], bool(proof["qualified"]), flush=True)
    return entry if proof["qualified"] else None


def run(await_control=False):
    growth = load_module("b353_growth", FAMILY / "growth/continuation.py")
    reader_module = load_module("b353_readings", FAMILY / "readings/reader.py")
    base, previous, _ = growth.source()
    attempts = []
    read_dir = OUT / "readings"
    read_dir.mkdir(parents=True, exist_ok=True)
    trace = read_dir / "accepted.jsonl"
    seen = trace.read_bytes().splitlines(keepends=True) if trace.exists() else []
    clock = monotonic()
    with reader_module.Reader(base, previous) as reader, trace.open("ab") as stream:
        def observe(age, law, stage, *, offer):
            assert age == len(reader.births) + 1 and stage[-1] == law
            line = encode({"birth": age, "law": law, "held_pair": offer["held_pair"], "raw_draw": offer["raw_draw"]})
            offset = age - len(previous) - 1
            if offset < len(seen):
                if seen[offset] != line:
                    raise ValueError(f"Accepted stream differs at {age}")
            else:
                stream.write(line)
                stream.flush()
            reader.observe(law, offer, on_positive=lambda case: compare(case, attempts, await_control))
            if (age - 23) % 50 == 0 or reader.stop_result:
                print("accepted", age, "signed loss rows", len(reader.rows), "raw nominees", len(attempts),
                      "elapsed seconds", round(monotonic() - clock, 2), flush=True)
            return reader.stop_result

        history = growth.run_until(observe, frozen=FROZEN)
        summary = reader.summary()
        hashes = {}
        for name in ("prefixes", "rows"):
            path = read_dir / (name + ".json.gz")
            hashes[str(path.relative_to(ROOT))] = save(path, getattr(reader, name), compress=True)
    assert summary["births_read"] == history["additional_accepted_births"]
    assert history["terminal_birth"] <= 623
    assert history["decision"] or history["terminal_birth"] == 623
    history_path = OUT / "growth/history.json"
    hashes[str(history_path.relative_to(ROOT))] = hashlib.sha256(history_path.read_bytes()).hexdigest()
    result = {"schema_version": 1, "ticket": FAMILY.parent.name, "experiment_id": FAMILY.parent.name + "-E001",
              "frozen": FROZEN, "terminal_birth": history["terminal_birth"], "stop": history["stop"],
              "additional_accepted_births": history["additional_accepted_births"], "segment_counts": history["segment_counts"],
              "upper_raw_counts": history["upper_raw_counts"], "decision": history["decision"],
              "paid_comparisons": attempts, "reader": summary, "sha256": hashes}
    save(OUT / "result.json", result)
    print("complete", history["terminal_birth"], history["stop"], "paid comparisons", len(attempts), flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--await-control", action="store_true",
                     help="Wait at the first nominee for the sealed comparator before testing it.")
    run(cli.parse_args().await_control)
