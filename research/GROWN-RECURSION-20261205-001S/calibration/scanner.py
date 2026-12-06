"""Reproduce S chronological source enrollment on the sealed historical N tape."""

from collections import Counter
import json
import os
from pathlib import Path
import resource
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S = HERE.parent.name
N_TOOLS = ROOT / "research/GROWN-RECURSION-20261205-001/recognition_check"
sys.path.insert(0, str(ROOT / "experiments" / S / f"{S}-E001_two_marks"))
sys.path.insert(0, str(N_TOOLS))

from recognize import FAMILY, SEAL, read, source
from scan import Chronological


def one(rep, base, origin, references, known, resolution):
    folder = FAMILY / "suffixes" / f"rep-{rep}"
    suffix = read(SEAL, folder / "physical.json.gz", references)
    old = origin["events"] + suffix["absolute_accepted_events"]
    found, linked, start = [], [], perf_counter()
    with Chronological(base) as reader:
        for event in old:
            losses, candidates = reader.observe(event)
            found.extend(losses)
            linked.extend(candidates)
        elapsed = perf_counter()-start
        clock = reader.clock
    receipt = next(t for t in known["suffixes"] if t["replicate"]==rep)
    expected = {(r["age"],tuple(r["axes"]),tuple(r["lost"])) for r in receipt["candidates"]+receipt["transient_14"]
                if r["age"]>49 and r["birth_has_all_axes_before"]}
    actual = {(r["age"],r["axes"],r["lost"]) for r in found if r["age"]>49}
    if actual != expected:
        raise ValueError((rep, "Chronological and terminal independent receipts disagree after b49", actual-expected,expected-actual))
    totals = Counter()
    for row in clock:
        for key,v in row.items():
            if type(v) is int and key != "age":
                totals[key]+=v
    return {"replicate":rep, "end":old[-1]["birth"], "pre49_losses":sum(r["age"]<=49 for r in found),
            "matched_archived_post49_count":len(expected), "losses":found, "links":linked,"totals":totals, "clock":clock,
            "seconds":elapsed, "ending_stage_width":max(max(k) for k in reader.stage)+1,"resolution":resolution}


def main():
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
    known = json.loads((N_TOOLS / "receipt.json").read_text())
    references = {}
    o,b,_ = source(references)
    reps = tuple(map(int,sys.argv[1:])) or (6,7)
    started = perf_counter()
    results = [one(rep,b,o,references,known,"chronological, all exact births and lower rows") for rep in reps]
    out = {"archived_inputs":references,"runs":results,"seconds":perf_counter()-started,
           "peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"new_offer_draws":0}
    print(json.dumps(out,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
