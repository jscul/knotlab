"""Reconcile all released chronological readings against the producer census."""

from argparse import ArgumentParser
import gzip
from hashlib import sha256
import json
from subprocess import check_output
from time import perf_counter

from grown_controls import literal, remove
from grown_inputs import HERE, ROOT, ancestry, at, q_tape, remember, require


def reconcile(own, published, release, q_seal):
    require(release == own["producer_science"] and q_seal == published["Q_seal"] and published["physical_draws_added"] == own["new_draws"] == 0,
            "The two finite censuses are based on different ended populations")
    ancestry(own["Q_input"], q_seal, release)
    for path, expected in published["verified_source_files"].items():
        for seal in (q_seal, own["Q_input"]):
            raw = check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
            require(sha256(raw).hexdigest() == expected, "One paired input changed during Q scientific closure")
    balanced, complete = {}, []
    for arm, theirs in zip(own["ledger"], published["groups"], strict=True):
        group, weighting = arm["group"], arm["arm"]
        require((group, weighting) == (theirs["group"], theirs["arm"]), "An arm is out of registered group order")
        started = "higher_mark" in arm
        require(theirs["higher_mark"] == started, "The two censuses enroll different actual higher marks")
        if not started:
            require(theirs["postmark_stages"] == 0 and not theirs.get("counts"), "An unopened post-R history issued a reading")
            continue
        counts, tests = arm["counts"], arm["return_counts"]["older_16_to_14"]
        tally = {"existing_16_to_14": counts["older_16_to_14"]["all"], "fresh_at_write": counts["same_birth_14"]["all"],
                 "present_at_R": counts["initial_14"]["all"], "all_writers_grown": counts["older_16_to_14"]["all_grown_knot"],
                 "D_literal": tests.get("both_return_D", 0), "R_literal": tests.get("both_return_R", 0),
                 "R_exclusive": tests.get("exclusive_R", 0), "both_literal": tests.get("literal_D_and_R", 0),
                 "both_aligned": tests.get("one_alignment_exclusive_in_both", 0), "full": len(arm["full_direct_findings"])}
        require(all(tally[k] == theirs["counts"].get(k, 0) for k in tally) and set(theirs["counts"]) <= tally.keys()
                and sum(v["transient"] for v in counts.values()) == theirs["transient"]
                and (arm["start"], arm["stop"], arm["accepted_observed"]) == (theirs["source_birth"], theirs["end"], theirs["postmark_stages"]),
                "An independent category or stopped post-R range differs")
        balanced[f"{group}/{weighting}"] = tally
        base, events, origin, _, _ = q_tape(q_seal, group, weighting)
        real = tuple(map(tuple, base)) + tuple(tuple(row["knot"]) for row in events)
        omissions = origin["cuts"]["omit_D"] + origin["cuts"]["bare_R"]
        positive = {(r["birth"], tuple(r["axes"])) for r in arm["full_direct_findings"]}
        for row in arm["losses"]["older_16_to_14"]:
            checked = row["necessary_returns"]
            b, axes, lost = row["birth"], row["axes"], row["words"]
            restored = literal(remove(real[:len(base) + b], omissions), axes, lost)
            complete.append({"group": group, "arm": weighting, "birth": b, "axes": axes, "words": lost,
                             "D": checked["both_return_D"], "R": checked["both_return_R"], "R_exclusive": checked["exclusive_R"],
                             "joint": all(x is not None for x in restored.values()), "complete": (b, tuple(axes)) in positive})
    complete.sort(key=lambda r: (r["birth"], r["group"], r["arm"] != "uniform", r["axes"]))
    aggregate = {k: sum(t[k] for t in balanced.values()) for k in published["counts"]}
    require(complete == published["ordered_physical_formations"] and aggregate == published["counts"],
            "A particular chronological signed formation differs from the released result")
    return {"arm_counts": balanced, "all_counts": aggregate, "ordered_older_formation_comparisons": complete,
            "Q_source_files_rechecked": len(published["verified_source_files"]), "no_extra_draws": True}


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--science-seal", required=True)
    p.add_argument("--q-science-seal", required=True)
    opts = p.parse_args()
    start = perf_counter()
    independent = HERE / "result.json.gz"
    own = json.loads(gzip.decompress(independent.read_bytes()))["evidence"]
    identity = HERE.parent.name
    production, reference = at(opts.science_seal, f"artifacts/{identity}/{identity}-E001_all_grown/census.json")
    result = reconcile(own, production, opts.science_seal, opts.q_science_seal)
    result.update(independent_receipt_sha256=sha256(independent.read_bytes()).hexdigest(), producer_reference=reference)
    print(json.dumps({"receipt": remember(HERE, "reconciliation.json.gz", result, {"elapsed_s": perf_counter() - start}),
                      "counts": result["all_counts"]}, separators=(",", ":")))
