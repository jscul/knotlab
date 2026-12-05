"""One ordered case preserves the registered stop."""
import json
from pathlib import Path
import subprocess


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]


def cases():
    yield "ordered-suffix", {}


def run(case_id, payload):
    assert case_id == "ordered-suffix" and not payload
    subprocess.run([str(ROOT/".venv/bin/python"), "-B", str(FAMILY/"run.py")], cwd=ROOT, check=True)
    data = json.loads((ROOT/"artifacts"/FAMILY.parent.name/FAMILY.name/"result.json").read_bytes())
    return {k: data[k] for k in ("first_rank", "last_rank", "offered", "lawful", "stop")}
