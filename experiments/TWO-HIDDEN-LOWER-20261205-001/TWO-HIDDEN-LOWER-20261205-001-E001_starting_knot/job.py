"""A single ordered job respects the scientific stop at the first verified case."""

import json
from pathlib import Path
import subprocess


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]


def cases():
    yield "ordered-offers", {}


def run(case_id, payload):
    if case_id != "ordered-offers" or payload:
        raise ValueError("Expected one ordered search")
    subprocess.run([str(ROOT / ".venv/bin/python"), "-B", str(FAMILY / "run.py")], cwd=ROOT, check=True)
    result = json.loads((ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "result.json").read_bytes())
    return {key: result[key] for key in ("offered", "last_rank", "lawful", "refused", "stop")}
