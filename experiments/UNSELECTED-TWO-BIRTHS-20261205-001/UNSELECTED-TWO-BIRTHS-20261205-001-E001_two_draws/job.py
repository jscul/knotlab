"""Run all 100 independent two-birth histories as one small serial unit."""
import json
from pathlib import Path
import subprocess


def cases():
    yield "hundred-independent-two-birth-histories", {}


def run(case_id, payload):
    assert case_id == "hundred-independent-two-birth-histories" and not payload
    family = Path(__file__).resolve().parent
    root = family.parents[2]
    subprocess.run([str(root / ".venv/bin/python"), "-B", str(family / "run.py"), "run"],
                   cwd=root, check=True)
    path = root / "artifacts" / family.parent.name / family.name / "result.json"
    result = json.loads(path.read_bytes())
    return {key: result[key] for key in ("histories", "accepted_births", "exact_first_formations", "late_only_formations", "qualified_histories")}
