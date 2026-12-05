"""Summarize only the consecutively reached streams, tracking eligible births and controls separately."""
from collections import Counter
import gzip
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "artifacts" / HERE.parent.name / HERE.name


def read(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as f:
        return json.load(f)


def report():
    groups, exact = [], []
    totals = {"post_mark": Counter(), "preexisting": Counter()}
    overall = Counter()
    for group in range(8):
        path = OUT / "readings" / f"group-{group}.json.gz"
        if not path.exists():
            break
        data = read(path)
        physical = read(OUT / "physical" / f"group-{group}.json")
        assert data["group"] == group == physical["group"]
        assert len(data["prefixes"]) == len(physical["births"]) == data["end"] - 99
        first_closures = {label: item["birth"] for label, item in data["lifetime"]["closed"].items()}
        first_stop = {}
        for label, event in data["first_paid_failures"].items():
            if event is not None:
                first_stop[label] = event["birth"]
        first_r_close = min(first_closures.values(), default=data["end"] + 1)
        paid_births = 0
        timely_direct = Counter()
        for phase in data["prefixes"]:
            paid = all(phase["reached_paid_controls"].values())
            paid_births += paid
            if paid and phase["birth"] < first_r_close:
                for kind, counts in phase["counts"].items():
                    timely_direct[kind] += counts.get("panels", 0)
        for kind in totals:
            totals[kind].update(data["by_holder_birth"][kind])
        for loss in data["losses"]:
            exact.append({"group": group, **{k: loss[k] for k in ("birth", "knot", "payer", "holder", "holder_birth", "slot",
                "axes", "words", "retains_g", "all_survive", "raw_local", "raw_ancestral", "raw_both", "local_paid",
                "ancestral_paid", "both_paid", "primary", "first_failed")},
                "cohort": [r["cohort"] for r in loss["intact_originals"]],
                "survival": [r["signed_counts"] for r in loss["intact_originals"]],
                "cuts": {label: {k: v[k] for k in ("restores", "only_R", "only_Q")} for label,v in loss["raw_cuts"].items()}})
        counts = Counter({"accepted": data["end"]-99, "draws": len(physical["raw"]),
                          "gate_refusals": len(physical["refusals"]), "all_paid_births": paid_births,
                          "all_paid_and_open_post_mark_panels": timely_direct["post_mark"],
                          "all_paid_and_open_preexisting_panels": timely_direct["preexisting"],
                          "new_names":len(data["lifetime"]["marked_holders"]), **data["lifetime"]["exposure"]})
        overall.update(counts)
        groups.append({"group": group, "seed": data["seed"], "end": data["end"], "counts": dict(counts),
                       "by_holder_birth": data["by_holder_birth"], "first_r_closures": first_closures,
                       "first_paid_failure_by_role": first_stop, "open_at_end": data["lifetime"]["open_at_end"],
                       "decision": data["decision"]})
        if data["decision"]:
            break
    assert groups and (len(groups) == 8 or groups[-1]["decision"])
    return {"groups": groups, "group_count": len(groups), "counts": dict(overall), "by_holder_birth": totals,
            "exact_losses": exact, "winner": groups[-1]["decision"]}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
