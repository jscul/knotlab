"""Dispatch already sealed per-family commands by their original CPU lane."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter

root = Path.cwd()
family = "WEIGHTED-PASSING-20261205-001A-E001_sampling"
ticket = "WEIGHTED-PASSING-20261205-001A"
program = root / "experiments" / ticket / family
sys.path.insert(0, str(program))
import runner

p = ArgumentParser(description=__doc__)
p.add_argument("--skip-slot", type=int)
p.add_argument("--only-slot", type=int)
p.add_argument("--design-seal", required=True)
p.add_argument("--code-seal", required=True)
args = p.parse_args()
config = runner.configuration(args.design_seal, args.code_seal)
output = runner.ARTIFACTS
log = Path(__file__).resolve().parent
lanes = range(runner.WORKERS_PER_ARM * len(runner.smc.BIASES))
selected = [slot for slot in lanes if slot != args.skip_slot and (args.only_slot is None or slot == args.only_slot)]
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")


def checked(bias, family, path):
    blob = path.read_bytes()
    row = json.loads(gzip.decompress(blob))
    runner.require(row["registration"] == config["authority"] and row["assignment"] == config["arms"][bias][family]
                   and row["family"] == family and row["bias"] == bias, "The existing receipt mismatches its schedule")
    return row, sha256(blob).hexdigest()


def lane(slot):
    bias = runner.smc.BIASES[slot // runner.WORKERS_PER_ARM]
    offset = slot % runner.WORKERS_PER_ARM
    failed = []
    for index in range(offset, len(config["arms"][bias]), runner.WORKERS_PER_ARM):
        path = output / "families" / bias / f"root-{index}.json.gz"
        issued = path.exists()
        if not issued:
            command = [sys.executable, "-B", str(program / "runner.py"), "family", "--bias", bias, "--family", str(index),
                       "--design-seal", args.design_seal, "--code-seal", args.code_seal]
            report_path = log / f"{bias}-{index:03d}.console.txt"
            with report_path.open("xb") as f:
                state = subprocess.run(command, stdout=f, stderr=subprocess.STDOUT, env=env)
            if state.returncode or not path.exists():
                problem = {"bias":bias, "family":index, "returncode":state.returncode, "console":str(report_path)}
                print(json.dumps({"problem":problem}), flush=True)
                if not path.exists():
                    failed.append(problem)
                    continue
        row, digest = checked(bias,index,path)
        print(json.dumps({"bias":bias, "family":index, "slot":slot, "cpu":row["cpu"], "reused":issued,
                          "seconds":row["seconds"], "sha256":digest, "lower":row["lower"]["status"],
                          "raw":{k:v["raw_offers"] for k,v in row["phases"].items()},
                          "hits":{k:v["first_hits"] for k,v in row["phases"].items()}},sort_keys=True),flush=True)
    return failed


started = perf_counter()
with ThreadPoolExecutor(max_workers=len(selected)) as pool:
    tasks = [pool.submit(lane,key) for key in selected]
    failed = [item for task in as_completed(tasks) for item in task.result()]
print(json.dumps({"lanes":selected, "unissued":failed, "wall_seconds":perf_counter()-started}),flush=True)
sys.exit(bool(failed))
