"""Build source seals and results from complete records on both disjoint arms."""
import json
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
import sys

p = Path(__file__).with_name("job.py")
spec = spec_from_file_location("_two_arm_summary_job", p)
job = module_from_spec(spec)
spec.loader.exec_module(job)


def group_keys():
    return [(arm, i) for arm in job.growth.ARMS for i in job.growth.GROUPS]


def donors():
    records = [job.original.read(job.path("donors", *key)) for key in group_keys()]
    groups = [{k: r[k] for k in ("arm", "group", "seed", "seed_count", "outcome", "base_sha256")} for r in records]
    return {"groups": groups, "fresh_roster_comparisons": job.growth.repeated_donor_equivalences(records)}


def enrollment():
    groups = []
    for key in group_keys():
        donor = job.original.read(job.path("donors", *key))
        row = {k: donor[k] for k in ("arm", "group", "seed", "outcome", "base_sha256")}
        row.update(selected=None)
        if donor["outcome"] == "selected":
            paths = [job.path("enrollment", *key), job.path("formation-readings", *key, True),
                     job.path("source-control", *key, True)]
            history = job.original.read(paths[0])
            readings = job.original.read(paths[1])
            control = job.original.read(paths[2])
            assert history["decision"] == control.get("source_decision")
            assert (history["decision"] is not None) == (history["stop"] == "observer")
            counts = job.Counter(t["status"] for t in readings["attempts"])
            row.update(selected=history["decision"], births=history["terminal_birth"], raw_draws=len(history["raw"]),
                       trials=dict(counts), coverage=readings["summary"]["counts"], records=list(map(job.original.reference,paths)))
        groups.append(row)
    return {"groups": groups}


def results():
    groups = job.original.read(job.OUT / "enrollment-summary.json")["groups"]
    arms = {}
    for arm in job.growth.ARMS:
        rows = [r for r in groups if r["arm"] == arm]
        enrolled = [r for r in rows if r.get("selected")]
        opened, untouched = [], []
        stopped = False
        for r in enrolled:
            key = (arm, r["group"])
            if stopped:
                assert not job.path("later", *key).exists()
                untouched.append(r["group"])
                continue
            summary = job.original.read(job.path("summary", *key))
            stopped = summary["decision"] is not None
            assert summary["later_births"] <= job.growth.USE_CAP and (stopped or summary["later_births"] == job.growth.USE_CAP)
            opened.append(summary)
        arms[arm] = {"donors": len([r for r in rows if r["outcome"] == "selected"]), "enrolled": len(enrolled),
            "opened": [r["group"] for r in opened], "untouched": untouched, "formation_births": sum(r.get("births",0) for r in rows),
            "later_births": sum(r["later_births"] for r in opened), "later_draws": sum(r["later_offers"] for r in opened),
            "counts": dict(sum((job.Counter(r["coverage"]) for r in opened),job.Counter())),
            "J_checks": dict(sum((job.Counter(r["J_checks"]) for r in opened),job.Counter())),
            "qualified_histories": sum(r["decision"] is not None for r in opened),
            "selected_use": next(({"group": r["group"], "source":r["selected"], **r["decision"]} for r in opened if r["decision"]), None),
            "uses": [dict(group=r["group"], **use) for r in opened for use in r["uses"]]}
    return {"arms": arms}


if __name__ == "__main__":
    phase, = sys.argv[1:]
    func, filename = {"donors": (donors, "donor-summary.json"), "enroll": (enrollment, "enrollment-summary.json"),
                      "later": (results, "result.json")}[phase]
    job.write(job.OUT / filename, func())
