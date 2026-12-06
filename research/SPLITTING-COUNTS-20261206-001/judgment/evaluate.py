"""Recompute the frozen radial decision from individual exchange branches."""
from collections import Counter, defaultdict
from math import ceil
from pathlib import Path
import gzip
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EPIC = HERE.parent.name


def cohort(view):
    kind = view["metadata"]["kind"]
    source = view["metadata"]["cohort"]
    if kind == "ordinary":
        if view["metadata"]["view"] == "founder":
            return "ordinary founder control"
        if "named" in source:
            return "ordinary growth on fixed starts"
        return "ordinary growth on weighted reference starts"
    return {"w_pair": "native held-pair", "pairgrow": "native grouped growth", "cubic": "cubic deterministic growth"}.get(kind, source)


def test(runs):
    actual = [branch["gap"] for branch in runs if branch.get("gap") is not None]
    if len(actual) < 24 or len(set(actual)) < 2:
        return None
    return sorted(actual)[ceil(.95*len(actual))-1]


def load_results():
    where = next((ROOT / "artifacts" / (EPIC+"C")).glob("*-E001_*"))
    for p in (where/"receipts.jsonl.gz", where/"run/results.jsonl", where/"run/results.jsonl.gz"):
        if p.is_file():
            opener = gzip.open if p.suffix == ".gz" else open
            with opener(p,"rt") as f:
                return [row["result"] for row in map(json.loads,f) if row["status"] == "ok"]
    raise FileNotFoundError(where)


def evaluate():
    counts = defaultdict(Counter)
    enroll = defaultdict(Counter)
    physical = []
    for view in sorted(load_results(),key=lambda v:v["key"]):
        group = cohort(view)
        tab = Counter()
        enroll[group]["views"] += 1
        enroll[group]["with_eligible_root"] += bool(view["components_with_enrolled_root"])
        enroll[group]["eligible_roots"] += sum(bool(r["enrolled"]) for r in view["roots"])
        matches = []
        for root in view["roots"]:
            for a in root["annuli"]:
                assert min(a["sphere_counts"]) == a["min_sphere"]
                gap = a["min_sphere"] - a["width"]
                assert gap >= 0 and gap == a["gap"]
                q = [test(a[mode]) for mode in ("unconditional", "root_spheres")]
                flags = [gap<=hi for hi in q if hi is not None]
                decision = ("exact_equality" if gap==0 else "unresolved" if not flags else
                            "within" if all(flags) else "exception" if not any(flags) else "exchange_rule_dependent")
                assert decision == a["assessment"]
                tab[decision] += 1
                if q[0] is not None:
                    enroll[group]["unconditional_informative"] += 1
                if q[1] is not None:
                    enroll[group]["matched_informative"] += 1
                if decision != "exception":
                    continue
                rec=dict(center=root["physical_root_name"],radius=a["r"],minimum=a["width"],smallest_sphere=a["min_sphere"],
                         gap=gap,unconditional_q95=q[0],matched_q95=q[1],
                         unconditional_available=a["unconditional_envelope"]["observed"],
                         matched_available=a["sphere_envelope"]["observed"])
                matches.append(rec)
        assert dict(tab) == view["comparison_counts"]
        counts[group].update(tab)
        physical.append(dict(view=view["key"],group=group,tally=dict(tab),exceptions=matches))
    return dict(views=physical,by_cohort=dict(counts),cohort_coverage=dict(enroll))


if __name__=="__main__":
    result=evaluate()
    (HERE/"radial_decision.json").write_text(json.dumps(result,indent=2)+"\n")
