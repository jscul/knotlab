"""Run one ordered case so parallel workers cannot pass the stopping rank."""
import json
from pathlib import Path
import subprocess


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]


def cases():
    yield "ordered-offers", {}


def run(case_id, payload):
    if case_id != "ordered-offers" or payload:
        raise ValueError("Expected one ordered physical search")
    subprocess.run([str(ROOT / ".venv/bin/python"), "-B", str(FAMILY / "run.py")], cwd=ROOT, check=True)
    result = json.loads((ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "result.json").read_bytes())
    return {k: result[k] for k in ("first_rank", "last_rank", "offered", "lawful", "stop")}
