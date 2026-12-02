"""Condense the saved-run recount, independent replay and control readings."""
import argparse
from collections import Counter
import json
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
MAIN = {"least8", "spare30"}


def load(stem):
    return json.loads((HERE / f"{stem}.json").read_text())


def summarize(rows):
    totals = Counter()
    for item in rows:
        run = item["replay"]
        cover = run["rounds"][-1]["covers laid"]
        details = item["observed repair details"][-1]
        all_bound = all(x["bound"] == x["crossings"] for x in run["crossings"])
        totals.update({
            "runs": 1, "runs with every crossing bound": all_bound, "strict stages": run["strict"],
            "covers": cover["covers"], "covers differing from the read cover": cover["covers"] - cover["copied unchanged"],
            "covers holding a law absent from the told start": cover["new laws"],
            "of those, least binding alone": cover["new and least binding"],
            "of those, bound with a spare law": details["new spare covers"],
            "of those, unbound alone": details["new unbound covers"],
            "covers with a kept repair law this round": details["covers with a kept repair law"],
            "of those, least binding alone with a law absent from the told start": details["new least covers with a kept repair law"],
            "knots reading a least cover with a law absent from the told start": cover["read new least binding"],
            "of those, knots copying unchanged": cover["new least binding, copied unchanged"],
        })
    return dict(totals)


def main(pilot):
    suffix = "_pilot" if pilot else ""
    r2 = load("replay_round2" + suffix)
    r3 = load("replay_round3" + suffix)
    assert r2["mismatched fields"] == r3["mismatched fields"] == 0
    cohort2 = [x for x in r2["runs"] if x["group"] in MAIN]
    cohort3 = [x for x in r3["runs"] if x["group"] in MAIN]
    summaries = {
        "round 2, full panel": summarize(r2["runs"]),
        "round 2, starts with a refused round-two copy": summarize(cohort2),
        "round 3, selected runs from those starts": summarize(cohort3),
        "round 3, all selected runs": summarize(r3["runs"]),
    }
    for g in ("least8", "spare30"):
        for arm in ("A", "B"):
            summaries[f"round 2, {g}, arm {arm}"] = summarize(
                x for x in cohort2 if x["group"] == g and x["replay"]["arm"] == arm)
    provenance = []
    for item in cohort3:
        r = item["replay"]
        for parent in r["per-parent"][-1]:
            if parent["new"] and parent["least binding alone"] and parent["repair kept"]:
                provenance.append({"first cover in founder class table": r["start"], "arm": r["arm"], "seed": r["seed"],
                                   "parent knot": parent["parent"], "read": parent["read"], "laid": parent["laid"],
                                   "number of copy refusals": len(parent["copy refused"]), "laws kept in repair": parent["repair kept"],
                                   "class": parent["class if least binding"]})
    controls = load("controls")
    earlier = controls["earlier class results for the thirteen round-two hits"]
    named_cases = []
    required = {("cls:106", "A", 6), ("cls:106", "B", 7), ("P6-3", "B", 3)}
    for row in r3["runs"]:
        r = row["replay"]
        if (r["start"], r["arm"], r["seed"]) in required:
            named_cases.append({"start": r["start"], "arm": r["arm"], "seed": r["seed"],
                                "round-three cover census": r["rounds"][2]["covers laid"],
                                "top bound": r["top bound"], "laws needed at the top": r["laws needed at the top"],
                                "crossings": r["crossings"], "strict": r["strict"]})
    assert len(named_cases) == 3
    if not pilot:
        raw = load("recount")
        for key, summary in (
            ("round 2 all groups", summaries["round 2, full panel"]),
            ("round 3 all selected continuations", summaries["round 3, all selected runs"]),
        ):
            assert raw[key]["runs"] == summary["runs"] and raw[key]["strict"] == summary["strict stages"]
        assert len(provenance) == 4
        assert sum(row["round-2 occurrences"] for row in earlier) == 13
        assert all(not row["whole second layer if told"]["strict"] for row in earlier)
    result = {
        "unit": "One cover occurrence per parent knot in a round. Classes identify covers up to group and slot renaming.",
        "least8": "Eight least first covers refused at round two.",
        "spare30": "Thirty first covers with a spare law refused at round two.",
        "samples": summaries,
        "three requested round-three replays": named_cases,
        "round-two hits followed one round": r3["totals"]["round-2 new least covers from the 38 refused starts"],
        "changed least covers gaining a repair law at round three": provenance,
        "previously known classes among thirteen round-two hits": earlier,
        "round-two copy-only comparison and catalogue opportunities": controls["totals by group"],
        "founder one-pass vs rescanned order": controls["founder comparisons"],
        "full evidence": ["recount.json", "replay_round2.json", "replay_round3.json", "replay_validation.json", "controls.json"],
    }
    if not pilot:
        (HERE / "counts.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    began = perf_counter()
    main(args.pilot)
    print(f"Summary checked in {perf_counter() - began:.3f} seconds")
