"""Run the sealed size order, preserving every attempted and unreached first-prefix cell."""
from concurrent.futures import ThreadPoolExecutor,as_completed
import gzip
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic

from interpolate import HERE, OUT, first_prefix


def cell(stream,size,deadline):
    cmd=[sys.executable,"-B",str(HERE/"interpolate.py"),"--stream",str(stream),"--size",str(size)]
    try:
        run=subprocess.run(cmd,capture_output=True,check=True,timeout=max(1,deadline-monotonic()))
        doc=json.loads(run.stdout)
    except subprocess.TimeoutExpired:
        doc={"stream":stream,"size":size,"status":"series elapsed cap, unresolved"}
    path=OUT/f"first-{size}-stream-{stream}.json.gz"
    path.write_bytes(gzip.compress(json.dumps(doc,separators=(",",":")).encode(),mtime=0))
    return {"stream":stream,"status":doc["status"],"path":path.name,"cpu_seconds":doc.get("cpu_seconds"),
            "birth_count":doc.get("source_receipt",{}).get("birth_count")}


def main():
    OUT.mkdir(exist_ok=True)
    started=monotonic()
    deadline=started+12*60
    ordered=(28,29,31,32,33,34,35)
    design_slots={n:[i for i in range(3) if first_prefix(i,n) is not None] for n in ordered}
    assert sum(map(len,design_slots.values()))==18
    record={"first_attained_cells":design_slots,"cohorts":[]}
    for size in ordered:
        if monotonic()>=deadline:
            record["stop"]="series elapsed cap"
            break
        completed=[]
        with ThreadPoolExecutor(max_workers=3) as pool:
            jobs=[pool.submit(cell,i,size,deadline) for i in design_slots[size]]
            for job in as_completed(jobs):
                summary=job.result()
                print(size,summary,flush=True)
                completed.append(summary)
        record["cohorts"].append({"size":size,"cells":sorted(completed,key=lambda c:c["stream"])})
        if any(c["status"]=="positive" for c in completed):
            record["stop"]=f"first positive at {size}"
            break
    else:
        record["stop"]="all attained requested sizes reached through 35"
    record["elapsed_seconds"]=round(monotonic()-started,3)
    (OUT/"series.json").write_text(json.dumps(record,indent=2)+"\n")
    print(record["stop"],flush=True)


if __name__=="__main__":
    main()
