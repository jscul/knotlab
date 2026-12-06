"""Verify fixed-seed observations, original labels and the completed lower's older reading."""
from itertools import combinations
from pathlib import Path
import json

from grow_lowers import ART, STUDY, archive, checker, digest, label, load_j, pg


def verify(body, spec, coarse):
    assert body["seed"] == spec["seed"] == label(spec["stream"])
    assert body["coarse_sha256"] == digest(coarse)
    whole = tuple(map(tuple, body["all_retained_raw_knots"]))
    units = pg.components(coarse)
    for start, end, index in body["successfully_retained_units"]:
        assert start < end and set(tuple(v//3 for v in knot) for knot in whole[start:end]) <= set(units[index])
    previous_names, next_target, first = set(), 0, {}
    thresholds = spec["thresholds"]
    for birth, knot in enumerate(whole, 1):
        previous_names.update(knot)
        while next_target < len(thresholds) and len(previous_names) >= thresholds[next_target]:
            first[thresholds[next_target]] = birth
            next_target += 1
    assert body["unreached_thresholds"] == thresholds[next_target:]
    summaries = []
    for sample in body["snapshots"]:
        active = sample["physical_name_for_original_index"]
        compact = sample["roster"]
        assert sorted(set(active)) == active
        physical = [tuple(active[v] for v in row) for row in compact]
        assert digest(physical) == sample["physical_roster_sha256"]
        assert digest(compact) == sample["roster_sha256"]
        assert len(active) == sample["original_n"] == len(set(v for row in physical for v in row))
        gate = checker.gate(physical,27)
        assert gate["faithful"]
        summary = {"requested":sample["target_sizes"], "actual_distinctions":len(active),
                   "original_knots":len(physical), "held_pairs":len({p for row in physical for p in combinations(row,2)}),
                   "sha256":digest(compact), "all_native":True}
        if sample["state"] == "completed and thinned":
            assert body["outcome"] == "complete" and set(physical) <= set(whole)
            tower=pg.tied.Tower(physical,3,{1:pg.A.P6,2:coarse})
            try:
                reading=tower.read()
            finally:
                tower.s.delete()
            assert reading["top bound"] and reading["crossings"][2]["bound"] == len(coarse)
            summary["older_top"] = {"bound":bool(reading["top bound"]), "strict":bool(reading["strict"]),
                                    "necessary_knots":reading["knots needed at the top"]}
        else:
            assert all(first[t] == len(physical) for t in sample["target_sizes"])
            assert tuple(physical) == whole[:len(physical)]
        summaries.append(summary)
    return {"stream":spec["stream"], "seed":body["seed"], "outcome":body["outcome"],
            "final_retained_appearing_names":len(previous_names), "registered_unit_succeeded":len(body["successfully_retained_units"]),
            "snapshots":summaries}


if __name__=="__main__":
    coarse=load_j()[0]
    config=json.loads(Path(__file__).with_name("series.json").read_bytes())
    series=[verify(json.loads((ART/f"growth-{s['stream']}.json").read_bytes()),s,coarse) for s in config["streams"]]
    archive(ART/"growth_checks.json",{"study":STUDY,"series":series})
    print([(item["stream"],[detail["older_top"] for detail in item["snapshots"] if "older_top" in detail]) for item in series])
