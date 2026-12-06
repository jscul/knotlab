"""Adjudicate an explicitly released unresolved index. Generate no further proposals."""

from argparse import ArgumentParser
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from multiprocessing import get_context
import os
from pathlib import Path
import signal
from subprocess import check_output
from time import monotonic
import gzip
import json

from solve import HERE, REGIMES, Tape, digest, require, supplemental_pair


ROOT = HERE.parents[3]
GRADING_SEAL = "0adafa4e50c1862010328b23ec63c929c19e85dd"
PROTOCOL_SEAL = "b764e6898af7cb8b72944b7f851c99dcced5ac5f"
MAIN = "primary_output_binding"


def _pair_worker(sender, args):
    os.setsid()
    try:
        sender.send((True, supplemental_pair(*args)))
    except Exception as exc:
        sender.send((False, f"{type(exc).__name__}: {exc}"))
    finally:
        sender.close()


def bounded_pair(tape, pair, axes, missing, regime, seconds, max_models):
    """Apply the wall limit to isolation/native replays as well as the selector SAT."""
    ctx = get_context("fork")
    reader, writer = ctx.Pipe(duplex=False)
    worker = ctx.Process(target=_pair_worker, args=(writer, (tape, pair, axes, missing, regime, seconds, max_models)))
    start = monotonic()
    worker.start()
    writer.close()
    try:
        if reader.poll(max(0., start + seconds - monotonic())):
            ok, result = reader.recv()
            require(ok, f"Supplemental worker failed: {result}" if not ok else "")
            return result
        return {"pair": pair, "regime": regime, "status": "unresolved", "reason": "wall_limit",
                "counts": {}, "seconds": monotonic() - start}
    finally:
        reader.close()
        worker.join(0.02)
        if worker.is_alive():
            try:
                os.killpg(worker.pid, signal.SIGKILL)
            except ProcessLookupError:
                worker.kill()
            worker.join()
        worker.close()


@lru_cache(maxsize=2)
def published_family(revision, path, expected_sha):
    raw = check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    require(sha256(raw).hexdigest() == expected_sha, "Physical family bytes differ from the indexed release")
    family = json.loads(gzip.decompress(raw))
    return {digest(row): row for row in family["ledger"] if row["kind"] == "first_hit"}


def load_case(case, revision):
    tape = None
    requests = {}
    for hit in case["source_hits"]:
        ref = hit["source"]
        require(ref["revision"] == revision, "An unresolved occurrence comes from another release")
        row = published_family(revision, ref["path"], ref["sha256"])[hit["first_hit_event_sha256"]]
        cert = row["certificate"]
        require(row["path"] == hit["path"] and row["phase"] == hit["phase"] and row["mass"] == hit["mass"]
                and digest(cert["events"]) == hit["accepted_history_sha256"]
                and digest(cert["raw"]) == hit["raw_history_sha256"], "Original weighted occurrence changed")
        if tape is None:
            tape = Tape(cert["base"], cert["events"])
            require(tuple(map(tuple, case["base"])) == tape.base and digest(tape.stage) == case["stage_sha256"],
                    "Physical roster differs from the index")
            compact = [{"birth": r["birth"], "knot": r["knot"], "payer": r["held_pair"], "third": r["third"]} for r in tape.events]
            require(compact == case["accepted_writes"], "Indexed actual payer or order differs")
        require(digest(cert["stage"]) == case["stage_sha256"], "Collapsed occurrences have different real rosters")
        axes = row["mark"].get("axes", row["mark"].get("R"))
        words = row["mark"].get("words", row["mark"].get("R_words"))
        require(axes == case["axes"] and sorted(words) == sorted(case["missing"]), "Indexed signed reading changed")
        for task, pairs in hit["unresolved_by_regime"].items():
            regime = MAIN if task == "structural_or" else task
            require(regime in REGIMES, "Unknown original grading predicate")
            requests.setdefault(regime, set()).update(tuple(item["outputs"]) for item in pairs)
    require(tape is not None, "A case has no original occurrence")
    return tape, requests


def check_authority():
    grading = HERE.parents[1] / "grading"
    binds = {}
    for name, rev in (("protocol.md", PROTOCOL_SEAL), ("parts.py", GRADING_SEAL), ("grade.py", GRADING_SEAL)):
        path = grading / name
        old = check_output(["git", "show", f"{rev}:{path.relative_to(ROOT)}"], cwd=ROOT)
        require(old == path.read_bytes(), "Frozen grading dependency changed")
        binds[name] = sha256(old).hexdigest()
    return binds


def run(index, index_hash, seconds_per_pair, job_seconds, max_models):
    began = monotonic()
    packed = index.read_bytes()
    require(sha256(packed).hexdigest() == index_hash, "Incorrect unresolved-index digest")
    source = json.loads(gzip.decompress(packed))["evidence"]
    require(source["primary_grading_code"] == GRADING_SEAL, "Unexpected grading authority")
    authority = check_authority()
    case_count = len(source["cases"])
    family_scoring_deadline = began + job_seconds
    results = {}
    occurrences = []
    for key, case in sorted(source["cases"].items()):
        tape, requests = load_case(case, source["science_seal"])
        regs = {}
        output_pairs = set(combinations((v for v in tape.closing if v in tape.born and tape.born[v] < tape.a0), 2))
        for regime, pairs in sorted(requests.items(), key=lambda row: list(REGIMES).index(row[0])):
            require(pairs <= output_pairs, "An indexed pair was not an eligible pair of actual closing operands")
            rows = []
            for pair in sorted(pairs):
                available = min(seconds_per_pair, family_scoring_deadline - monotonic())
                if available <= 0:
                    rows.append({"pair": pair, "status": "unresolved", "reason": "job_deadline"})
                    continue
                outcome = bounded_pair(tape, pair, case["axes"], case["missing"], regime, available, max_models)
                rows.append(outcome)
                print(f"{key[:12]} b{tape.a0} {regime} {pair} {outcome['status']} "
                      f"{outcome.get('counts',{})} {outcome['seconds']:.3f}s", flush=True)
                if outcome["status"] == "verified_new":
                    break
            grade = "verified_new" if any(row["status"] == "verified_new" for row in rows) else (
                "exhausted" if all(row["status"] == "exhausted" for row in rows) else "unresolved")
            regs[regime] = {"grade": grade, "indexed_unresolved_pairs": sorted(pairs), "pair_results": rows}
        results[key] = {name: case[name] for name in ("physical_prefix_sha256", "stage_sha256", "axes", "missing", "source_hits")}
        results[key]["regimes"] = regs
        for hit in case["source_hits"]:
            updated = {}
            for old in hit["unresolved_by_regime"]:
                grade = regs[MAIN if old == "structural_or" else old]["grade"]
                updated[old] = "verified_repetition" if grade == "exhausted" else grade
            occurrences.append({
                "arm": hit["arm"], "family": hit["family"], "phase": hit["phase"], "weighted_path": hit["path"],
                "mass": hit["mass"], "first_hit_event_sha256": hit["first_hit_event_sha256"],
                "stage_sha256": case["stage_sha256"], "case_id": key, "original_indexed_grades": "unresolved",
                "supplemental_grades": updated,
            })
    return {"evidence": {"science_seal": source["science_seal"], "index_sha256": index_hash,
            "primary_grading_code": GRADING_SEAL, "frozen_dependencies": authority,
            "cohort_complete": source["cohort_complete"], "cases": results, "occurrences": occurrences,
            "indexed_reading_count": case_count,
            "new_physical_draws": 0, "budget_per_pair_seconds": seconds_per_pair, "job_seconds": job_seconds,
            "max_candidate_colorings_per_pair": max_models}, "timing": {"elapsed_seconds": monotonic() - began}}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--index-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seconds-per-pair", type=float, default=240)
    parser.add_argument("--job-seconds", type=float, default=3000)
    parser.add_argument("--max-models", type=int, default=100_000)
    args = parser.parse_args()
    require(not args.output.exists(), "Choose a new name for supplemental evidence")
    receipt = run(args.index, args.index_sha256, args.seconds_per_pair, args.job_seconds, args.max_models)
    raw = json.dumps(receipt, separators=(",", ":"), allow_nan=False).encode() + b"\n"
    args.output.write_bytes(gzip.compress(raw, mtime=0))
    print(sha256(args.output.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
