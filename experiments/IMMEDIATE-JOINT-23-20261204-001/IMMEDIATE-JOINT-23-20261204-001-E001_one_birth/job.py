"""Keep the stop-sensitive order in a single memory-capped runner case."""
import json
import subprocess
from pathlib import Path

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]


def cases():
    yield "immediate-alternatives", {}


def run(case_id, payload):
    assert case_id == "immediate-alternatives" and not payload
    subprocess.run([str(ROOT / ".venv/bin/python"), "-B", str(FAMILY / "run.py")], cwd=ROOT, check=True)
    result = json.loads((ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "result.json").read_bytes())
    return {"tested": result["counts"]["tested_funded_triples"], "stop": result["stop"], "winner": result["winner"]}
