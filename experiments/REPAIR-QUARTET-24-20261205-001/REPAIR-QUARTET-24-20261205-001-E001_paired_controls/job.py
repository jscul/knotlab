"""One ordered, memory-capped runner case with two independently stopped comparisons."""
import json
import subprocess
from pathlib import Path

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]


def cases():
    yield "two-controls-at-24", {}


def run(case_id, payload):
    assert case_id == "two-controls-at-24" and not payload
    subprocess.run([str(ROOT/".venv/bin/python"),"-B",str(FAMILY/"run.py")],cwd=ROOT,check=True)
    result=json.loads((ROOT/"artifacts"/FAMILY.parent.name/FAMILY.name/"result.json").read_bytes())
    return {"holder_swap":result["holder_swap"]["verdict"],"single_extra_shared":result["single_extra_shared"]}
