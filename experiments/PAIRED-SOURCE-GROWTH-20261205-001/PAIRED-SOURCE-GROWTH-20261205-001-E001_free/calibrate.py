"""Exercise the selection and endpoint observer on sealed, previously published data."""

from pathlib import Path
from time import perf_counter
import json
import job


def run():
    out = job.old.OUT
    fs = [out / key / f"group-6.{suffix}" for key,suffix in (("donors","json"),("enrollment","json"),("later","json"),("later-readings","json.gz"))]
    job.engine.check_seal("fc18fbfec51c7dc89f395eb28b792bc6d3f6120f",fs)
    donor,form,later,archive = map(job.engine.read,fs)
    base = tuple(map(tuple,donor["base"]))
    m = form["terminal_birth"]
    cases = []
    start = perf_counter()
    with job.old.previous.Reader(base) as reader:
        controls = job.start_controls(reader,base,form)
        pairs = controls[-1]
        found = []
        for age in range(m+1,100):
            law = tuple(later["births"][age-1]); event = later["accepted_events"][age-1]
            row = job.advance(controls,age,law,event)
            if row.get("first_repeat"):
                found.append(age)
            if age in (35,99):
                at = next(x for x in archive["readings"] if x["birth"]==age)
                for loss in at["losses"]:
                    if loss["offer_contains_holder"]:
                        score = pairs.test(loss)
                        cases.append(score)
    assert found==[22]
    assert any(x["birth"]==35 and x["double_Q_both_available"] and not x["primary"] for x in cases)
    hit, = [x for x in cases if x["primary"]]
    assert hit["birth"]==99 and hit["holder"]==45 and hit["survivors_and_supports"]==[(34,34),(34,34)]
    return {"selected":found,"checks":cases,"elapsed_seconds":perf_counter()-start}


if __name__ == "__main__":
    report=run()
    print(json.dumps(report))
