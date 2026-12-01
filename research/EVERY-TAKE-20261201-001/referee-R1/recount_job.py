"""Independent recount of regenerated read stages, grouped in fixed input order."""
from pathlib import Path
import base64
import gzip
import json
import resource
import sys
import time
import zlib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lower import read_stage

jobs = []


def setup(params):
    global jobs
    panel = params["panel"]
    shard = int(params.get("shard", "0"))
    slices = int(params.get("slices", "1"))
    group_size = int(params.get("group", "1"))
    cases_here = []
    for kind in ("stored", "signs", "other"):
        with gzip.open(HERE / f"replay_stages_{kind}.jsonl.gz", "rt") as stream:
            for i, line in enumerate(stream):
                d = json.loads(line)
                arm = d["refs"][0][0]
                if panel == "weighted_sign":
                    include = arm != "DEV" and kind != "other"
                elif panel == "saved_dev":
                    include = arm == "DEV" and kind == "stored"
                elif panel == "dev_other":
                    include = arm == "DEV" and kind != "stored"
                else:
                    include = arm != "DEV" and kind == "other"
                if include:
                    cases_here.append([kind, i, d])
    if "first" in params:
        cases_here = cases_here[:int(params["first"])]
    selected = cases_here[shard::slices]
    jobs = [selected[i:i+group_size] for i in range(0,len(selected),group_size)]


def cases():
    for i, _ in enumerate(jobs):
        yield str(i), i


def pack(result):
    pairs = sorted({b for r in result["triples"] for b in r})
    index = {b:i for i,b in enumerate(pairs)}
    distinct_needed = sorted(set(result["needed"]))
    need_index = {s:i for i,s in enumerate(distinct_needed)}
    compressed = [[index[b] for b in row] + [need_index[ns], int(alone) + 2*int(full)]
                  for row, ns, alone, full in zip(result["triples"],result["needed"],result["alone"],result["full"])]
    return [pairs, distinct_needed, compressed]


def run(case_id, payload):
    output = []
    for kind, i, stage in jobs[payload]:
        start = time.perf_counter()
        result = read_stage(stage["stage"], stage["n_start"])
        carrier = sum(bool(needed) and needed[-1]>=stage["n_start"] and yes
                      for needed,yes in zip(result["needed"],result["alone"]))
        full_carrier = sum(bool(needed) and needed[-1]>=stage["n_start"] and yes and all_held
                           for needed,yes,all_held in zip(result["needed"],result["alone"],result["full"]))
        row = dict(archive=kind,index=i,refs=stage["refs"],n_start=stage["n_start"],
                   triples=len(result["triples"]),birth_needed=result["birth_needed"],
                   sign_pairs=result["sign_pairs"],sign_blocks=result["sign_blocks"],
                   share_two=result["share_two"],disjoint=result["disjoint_sign_blocks"],
                   sufficient_birth=carrier,full_sufficient_birth=full_carrier,
                   projection=result["projection"],six_words=result["six_words"],
                   local_rejections=result["local_rejections"],
                   inv=pack(result),seconds=round(time.perf_counter()-start,4))
        output.append(row)
    return dict(records=base64.b64encode(zlib.compress(json.dumps(output,separators=(",",":")).encode(),3)).decode(),
                seconds=sum(x["seconds"] for x in output), peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
