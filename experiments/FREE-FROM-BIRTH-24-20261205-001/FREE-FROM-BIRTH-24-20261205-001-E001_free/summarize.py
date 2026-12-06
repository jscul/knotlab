"""Summarize conditional exposure, signed readings, and first-repeat opportunities."""

from collections import Counter
import gzip
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ARTIFACT = HERE.parents[2] / "artifacts" / HERE.parent.name / HERE.name
OMISSIONS = ("omit_M_K", "omit_D", "omit_J")


def read(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as data:
        return json.load(data)


def intermediate_row(index, row):
    return {"stream": index, **{k: row[k] for k in ("birth", "holder", "slot", "knot", "payer",
            "axes", "words", "all_survive", "singles_absent", "raw_ancestral", "raw_full", "passes", "first_failure")},
            "counts_per_sign": [[s["before_lost"], s["after_sibling_on_same_original"]]
                                for s in row["original_supports"]],
            "cuts": {name: {k: v[k] for k in ("restores", "only_Q")} for name, v in row["cuts"].items()},
            "common_endpoint_payer": row["payments"]["passes"]}


def summarize():
    total = Counter()
    rows, intermediates, uses = [], [], []
    for index in range(8):
        folder = ARTIFACT / "streams" / f"stream-{index}"
        if not (folder / "stop.json").exists():
            break
        stop = read(folder / "stop.json")
        source = read(folder / "source.json.gz")
        marks = {k: v["birth"] for k, v in stop["marks"].items()}
        assert stop["stream"] == index and stop["start"] == marks["M"] == 24
        assert all((x in marks) == bool(source[x]) for x in ("M", "K", "N"))
        counts = Counter({k: v for k, v in source["counts"].items() if k.startswith("N_")})
        previous = None
        for phase, needed in (("K", "M"), ("N", "K"), ("use", "N")):
            if needed not in marks:
                continue
            ledger = read(folder / f"{phase}.json")
            assert ledger["phase_start_birth"] == marks[needed]
            assert len(ledger["new_accepted_events"]) == ledger["terminal_absolute_birth"] - marks[needed]
            if previous is not None:
                assert ledger["raw"][:len(previous["raw"])] == previous["raw"]
                assert ledger["accepted_events"][:len(previous["accepted_events"])] == previous["accepted_events"]
            counts[phase + "_window_births"] = len(ledger["new_accepted_events"])
            previous = ledger
        assert sum(counts[p+"_window_births"] for p in ("K", "N", "use")) == stop["new_births"]
        counts.update({"new_births": stop["new_births"], "new_offers": stop["new_offers"],
                       "refused": ledger["counts"]["rejected_offers"], "repeats": ledger["counts"]["repeat_offers"]})
        assert counts["new_births"] + counts["refused"] + counts["repeats"] == counts["new_offers"]
        k_live = None
        if "K" in marks:
            prefix = next(x for x in source["prefixes"] if x["birth"] == marks["K"])
            k_live = {x: prefix["Q_signs_live"][x] for x in OMISSIONS}
            counts["K_all_three_deletions_live"] = int(all(k_live.values()))
            counts["K_introducing_live"] = int(k_live["omit_J"])
            counts["K_lower_live"] = int(k_live["omit_D"])
        through = marks.get("K", stop["end"])
        first28 = next((ev for ev in ledger["accepted_events"] if ev["birth"] <= through and 28 in ev["knot"]), None)
        if k_live and k_live["omit_J"]:
            assert first28 is not None, "A K preserved the introducing signs without any intervening use of 28"
        for q in source["N_attempts"]:
            intermediates.append(intermediate_row(index, q))
        if "N" in marks:
            post = read(folder / "transfer.json.gz")
            for kind, tally in post["by_holder_birth"].items():
                counts.update({kind + "_" + k: v for k, v in tally.items()})
            for q in post["losses"]:
                uses.append({"stream": index, **{k: q[k] for k in ("birth", "knot", "payer", "holder",
                             "holder_birth", "slot", "axes", "words", "all_survive", "raw_local", "raw_ancestral",
                             "raw_both", "both_paid", "primary", "first_failed")}})
        total.update(counts)
        rows.append({"stream": index, "seed": stop["seed"], "marks": marks, "stop": stop["stop"],
                     "end": stop["end"], "counts": dict(counts), "earliest_post_M_28_through_K_or_cap": first28,
                     "Q_live_at_K": k_live, "first_Q_closures": source["first_Q_closures"],
                     "first_D_request": None if source["first_D_request"] is None else {
                         k: source["first_D_request"].get(k) for k in ("birth", "payer", "both_shadows_paid_actual")},
                     "winner": stop["winner"]})
        if stop["winner"]:
            break
    assert rows and (len(rows) == 8 or rows[-1]["winner"])
    return {"registered_streams": 8, "streams_reached": len(rows), "shared_lower_layers": 1,
            "shared_lower_knots": 34, "shared_originals": 27, "shared_upper_births": 24, "shared_upper_offers": 73,
            "first_repeats": sum("K" in r["marks"] for r in rows),
            "intermediates": sum("N" in r["marks"] for r in rows), "winner": rows[-1]["winner"],
            "counts": dict(total), "streams": rows, "N_exact_candidates": intermediates, "final_exact_candidates": uses}


if __name__ == "__main__":
    print(json.dumps(summarize(), indent=2))
