"""Open the next unconsumed registered seed after its predecessor has stopped."""

import argparse
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "streams"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--code", required=True, help="Frozen Git revision of this job and its readers")
    parser.add_argument("--runner-dir", type=Path, required=True, help="Persistent case logs and resource receipts")
    args = parser.parse_args()
    runner = [sys.executable, "-B", str(ROOT / "scripts/longrun.py")]
    for index in range(8):
        case = args.runner_dir.resolve() / f"stream-{index}"
        stop = OUT / f"stream-{index}/stop.json"
        if not stop.exists():
            subprocess.run(runner + ["launch", str(HERE / "job.py"), "--out", str(case),
                           "--unit", f"grown-recursion-b392-{index}", "--workers", "1", "--case-mem", "3G",
                           "--mem-max", "4G", "--case-timeout", "600", "--param", f"stream={index}",
                           "--param", "code=" + args.code, "--prepare-only"], cwd=ROOT, check=True)
            subprocess.run(runner + ["run", "--out", str(case), "--foreground"], cwd=ROOT, check=True)
        issued = json.loads((case / "results.jsonl").read_text().splitlines()[-1])
        if issued["status"] != "ok":
            raise RuntimeError(f"Continuation {index} stopped in the runner: {issued['error']}")
        result = json.loads(stop.read_bytes())
        if result != issued["result"] or result["code_seal"] != args.code:
            raise ValueError("Physical stop and runner receipt differ")
        print(f"Stream {index + 1}: {result['stop']}, absolute birth {result['end']}", flush=True)
        if result["menu_disagreements"]:
            raise ValueError("A pre-offer menu disagrees with its observed chronological mark; the saved prefix needs independent replay.")
        if result["winner"]:
            break


if __name__ == "__main__":
    main()
