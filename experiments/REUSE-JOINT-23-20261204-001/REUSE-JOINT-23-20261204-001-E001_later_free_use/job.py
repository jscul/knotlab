"""One case for the exact continuation of the previous growth history."""

import json
import subprocess
from pathlib import Path

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]


def cases():
    yield "same-history-from-23", {}


def run(case_id, payload):
    assert case_id == "same-history-from-23" and payload == {}
    subprocess.run([str(ROOT / ".venv/bin/python"), "-B", str(FAMILY / "run.py"), "--await-control"],
                   cwd=ROOT, check=True)
    report = json.loads((ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "result.json").read_bytes())
    return {"terminal_birth": report["terminal_birth"], "stop": report["stop"],
            "additional_accepted_births": report["additional_accepted_births"]}
