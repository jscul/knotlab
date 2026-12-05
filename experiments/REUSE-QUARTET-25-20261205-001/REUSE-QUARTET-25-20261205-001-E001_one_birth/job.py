"""Keep the scientific stop inside one ordered case of the shared runner."""
import json
from pathlib import Path
import subprocess


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]


def cases():
    yield "ordered-offers-after-24", {}


def run(case_id, payload):
    assert case_id == "ordered-offers-after-24" and not payload
    subprocess.run([str(ROOT/".venv/bin/python"),"-B",str(FAMILY/"run.py")],cwd=ROOT,check=True)
    result = json.loads((ROOT/"artifacts"/FAMILY.parent.name/FAMILY.name/"result.json").read_bytes())
    return {k:result[k] for k in ("stop","offered","lawful","unexamined","counts","winner")}
