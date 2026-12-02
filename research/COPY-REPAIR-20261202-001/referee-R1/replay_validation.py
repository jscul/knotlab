"""Cross-check the registered gate and replay the six-law unheld-slot cover."""

import argparse
import json
import resource
from time import perf_counter

from replay_compare import ARCHIVE, HERE, TOLD_UNHELD, differences, retained_details
from replay_rule import run


def registered_case(start, arm, rounds, seed):
    began = perf_counter()
    result = run(start, arm, rounds, seed, trace=True, registered_max=100)
    checked = result["registered verdicts cross-checked"]
    if checked != sum(row["prefixes read"] for row in result["rounds"]):
        raise ValueError("some prefixes fell outside the registered check")
    details = [retained_details(row, trace) for row, trace in zip(result["rounds"], result["per-parent"])]
    return {"start": start, "arm": arm, "rounds": rounds, "seed": seed, "verdicts checked": checked,
            "faithful": sum(row["prefixes faithful"] for row in result["rounds"]),
            "refused": sum(row["refused and skipped"] for row in result["rounds"]),
            "elapsed seconds": round(perf_counter() - began, 6), "repair details": details}


def unheld_slot_control(rounds):
    began = perf_counter()
    result = run(TOLD_UNHELD, "A", rounds, 1, trace=True)
    archived = [json.loads(line) for line in (ARCHIVE / "logs/u6_r3.log").read_text().splitlines()]
    for row, trace in zip(result["rounds"], result["per-parent"]):
        # Every law belongs to exactly one cover. Each parent laying the told
        # cover in the written slots gives one more power of the told cover.
        row["equals R^r under the record"] = all(parent["laid"] == TOLD_UNHELD for parent in trace)
        if row["repairs"]:
            raise ValueError("the told control triggered a repair")
    serial = json.loads(json.dumps(result))
    mismatches = list(differences(serial["rounds"], archived[:rounds], ("rounds",)))
    if rounds == 3:
        mismatches.extend(differences(serial, archived[-1]["readings"]))
    if mismatches:
        raise ValueError(mismatches)
    return {"elapsed seconds": round(perf_counter() - began, 6), "comparison mismatches": mismatches,
            "replay": serial}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    cases = [("cls:106", "B", 2, 7)]
    if not args.pilot:
        cases.extend([("cls:106", "A", 2, 6), ("K27", "A", 1, 1)])
    began = perf_counter()
    checked = [registered_case(*case) for case in cases]
    control = unheld_slot_control(1 if args.pilot else 3)
    record = {"pilot": args.pilot, "execution workers": 1, "registered gate comparisons": checked,
              "told cover with one unheld slot": control, "elapsed seconds": round(perf_counter() - began, 6),
              "maximum RSS (KiB)": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    suffix = "_pilot" if args.pilot else ""
    (HERE / f"replay_validation{suffix}.json").write_text(json.dumps(record, indent=2) + "\n")
    passed = sum(c["verdicts checked"] for c in checked)
    refused = sum(c["refused"] for c in checked)
    print(f"{passed} registered verdicts agreed ({refused} refusals). Told cover archive matched.")


if __name__ == "__main__":
    main()
