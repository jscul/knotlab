"""Summarize the reached rank prefix; preserve offer, knot and reading denominators."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import scan

OUT, RECORD = scan.OUT, scan.RECORD


def mask_flags(panel):
    if not panel["exact"]:
        return {}
    return {"exact":True, "fixed_input":panel["original_survival"], "immediate":panel["immediate"],
            "older":panel["older"], "same_input_immediate":panel["original_survival"] and panel["immediate"],
            "same_input_older":panel["original_survival"] and panel["older"], "both_cuts":panel["immediate"] and panel["older"],
            "both_raw":panel["both_raw"]}


def census(raw):
    counters = {key:Counter() for key in ("payer_labels","distinct_knots","label_readings","knot_readings")}
    lanes = defaultdict(Counter)
    paid_laws, allowed = set(), set()
    slot_metrics = defaultdict(Counter)
    frontier = []
    for row in raw["rows"]:
        idx = row["logical_index"]
        l = raw["logicals"][idx]
        physical = row["gates"]["arms"]["physical"]["passes"]
        assert l["physical"] == physical
        counters["payer_labels"]["tested"] += 1
        counters["payer_labels"]["physical"] += physical
        counters["payer_labels"]["all_eleven"] += row["gates"]["passes"]
        if row["gates"]["passes"]:
            paid_laws.add(idx)
        if physical:
            allowed.add(idx)
        for name, arm in row["gates"]["arms"].items():
            key = "passed" if arm["passes"] else arm["reason"]
            lanes[name][key] += 1
        paid_by_slot = {p["slot"]:p for p in row["paid_readings"]}
        for v in l["panels"]:
            flags = mask_flags(v)
            flags.update(paid_both=v["slot"] in row["winning_slots"])
            entered = paid_by_slot.get(v["slot"])
            if entered:
                detail = raw["paid_details"][entered["detail_index"]]["detail"]
                flags.update(paid_immediate=detail["paid_local"],paid_older=detail["paid_ancestral"])
            counters["label_readings"]["tested"] += 1
            counters["label_readings"].update({k:int(b) for k,b in flags.items()})
    counters["distinct_knots"].update(tested=len(raw["logicals"]), physical=len(allowed), any_all_eleven=len(paid_laws))
    seen_winners = {(row["logical_index"],slot) for row in raw["rows"] for slot in row["winning_slots"]}
    for idx,l in enumerate(raw["logicals"]):
        for v in l["panels"]:
            flags = mask_flags(v)
            flags["paid_both"] = (idx,v["slot"]) in seen_winners
            counters["knot_readings"]["tested"] += 1
            counters["knot_readings"].update({k:int(b) for k,b in flags.items()})
            slot_metrics[v["slot"]]["tested"] += 1
            slot_metrics[v["slot"]].update({k:int(b) for k,b in flags.items()})
            if v["exact"]:
                conditions = {"siblings":v["original_survival"], "immediate":v["immediate"],
                              "single_sources":v["singles_exclude"]}
                for name in ("MK","D","J"):
                    cut = v["cuts"][name]
                    conditions[name] = cut["only_R"] and cut["only_Q"]
                frontier.append({"rank":l["first_rank"],"knot":l["knot"],"slot":v["slot"],"axes":v["axes"],
                                 "words":v["words"],"cohorts":[c["cohort"] for c in v["cohorts"]],
                                 "conditions":conditions, "cut_summary":v["cut_summary"],
                                 "all_gates_some_label":idx in paid_laws})
    out = {"prefix":raw["prefix"],"bound":raw["bound"],"counts":counters,
           "by_arm":dict(lanes),"by_slot":dict(slot_metrics),"exact_readings":frontier,
           "winner":raw["winner"] and {k:v for k,v in raw["winner"].items() if k not in ("gate_evidence","restoring_inputs")}}
    return json.loads(json.dumps(out))


def main():
    raw = scan.earlier.archived(OUT/"scan.json.gz")
    out=census(raw)
    dest=OUT/"result.json"
    if dest.exists():
        assert json.loads(dest.read_bytes()) == out
    else:
        with dest.open("x") as target:
            json.dump(out,target,indent=2);target.write("\n")
    print(json.dumps({"bound":out["bound"],"winner":out["winner"],"counts":out["counts"]}))


if __name__=="__main__":
    main()
