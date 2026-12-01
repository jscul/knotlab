"""Re-read explicit stage keys individually after a limit or an interrupted group."""
import json
from pathlib import Path
import sys
import gzip
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import recount_job


def setup(params):
    wanted={tuple(v) for v in json.loads((HERE/params["keys"]).read_text())}
    picked=[]
    for kind in ("stored","signs","other"):
        with gzip.open(HERE/f"replay_stages_{kind}.jsonl.gz","rt") as lines:
            for i,text in enumerate(lines):
                if (kind,i) in wanted:picked.append([[kind,i,json.loads(text)]])
    recount_job.jobs=picked


def cases():
    yield from recount_job.cases()


def run(case_id,payload):
    return recount_job.run(case_id,payload)
