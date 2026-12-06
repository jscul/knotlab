"""Follow the one registered continuation and bind its raw and signed receipts."""
import argparse
import gzip
import hashlib
import json
import subprocess
from pathlib import Path
from time import perf_counter

import physical

HERE = Path(__file__).resolve().parent
ROOT = physical.ROOT
STUDY = physical.TICKET
OUTPUT = ROOT / "artifacts" / STUDY / HERE.name
CALIBRATION = ROOT / "research" / STUDY / "calibration"


def emit(path, data):
    raw = (json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n").encode()
    content = gzip.compress(raw, mtime=0) if path.suffix == ".gz" else raw
    with path.open("xb") as handle:
        handle.write(content)
    return hashlib.sha256(content).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--design-seal", required=True)
    parser.add_argument("--code-seal", required=True)
    parser.add_argument("--check-source", action="store_true")
    args = parser.parse_args()
    physical.enforce_budget()
    sources = [HERE / "run.py", HERE / "observer.py", CALIBRATION / "science_source.py", CALIBRATION / "science_source.json"]
    for item in sources:
        rel = item.relative_to(ROOT).as_posix()
        content = subprocess.check_output(["git", "show", f"{args.code_seal}:{rel}"], cwd=ROOT)
        if content != item.read_bytes():
            raise ValueError(f"The released observer changed in {rel}")
    physical.authorize(args.design_seal, args.code_seal)
    import observer

    start = perf_counter()
    reader = observer.build_observer(physical.fixed())
    if reader.age != 60 or reader.decision is not None:
        raise ValueError("The source check did not end live at birth 60")
    if args.check_source:
        print(json.dumps({"birth": reader.age, "arms": len(reader.arms), "new_offers": 0}))
        return
    OUTPUT.mkdir(parents=True, exist_ok=True)
    raw, readings, summary = (OUTPUT / v for v in ("physical.json.gz","readings.json.gz","summary.json"))
    if any(p.exists() for p in (raw, readings, summary)):
        raise FileExistsError("This single continuation already has a stored receipt")
    tape = physical.extend(reader.observe, design_seal=args.design_seal, code_seal=args.code_seal)
    report = reader.receipts()
    if reader.decision is None or reader.age != tape["terminal_absolute_birth"]:
        raise ValueError("Physical and signed stopping births differ")
    result = {"design_seal":args.design_seal,"code_seal":args.code_seal,"status":reader.decision["status"],
              "terminal_birth":reader.age,"decision":reader.decision,"additional_accepted_births":reader.age-60,
              "new_raw_offers":tape["segment_raw_offers"],"first_new_raw":tape["first_new_raw_draw"],
              "direct_holder_uses":report["actual_postmark_holder_uses"],"panel_counts":report["actual_panels_by_retained_source_holders"],
              "actual_exact_losses":len(reader.losses),"paid_roles":list(reader.arms),
              "physical_sha256":emit(raw,tape),"readings_sha256":emit(readings,report),"elapsed_seconds":perf_counter()-start}
    emit(summary,result)
    print(json.dumps({k:result[k] for k in ("status","terminal_birth","additional_accepted_births","new_raw_offers","actual_exact_losses")}))


if __name__ == "__main__":
    main()
