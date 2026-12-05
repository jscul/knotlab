"""The shared runner has exactly one case, a synchronous growth trajectory."""

import json
import subprocess
from pathlib import Path

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]


def cases():
    yield "one-independent-history", {}


def run(case_id, payload):
    assert case_id == "one-independent-history" and payload == {}
    subprocess.run([str(ROOT / ".venv/bin/python"), "-B", str(FAMILY / "run.py")],
                   cwd=ROOT, check=True)
    report = json.loads((ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "result.json").read_bytes())
    return {"accepted_births": report["accepted_births"], "stop": report["history_stop"],
            "growth_sha256": next(v for k, v in report["sha256"].items() if k.endswith("/history.json"))}
