"""Independently replay the paired growth histories over the complete seed roster."""

import argparse
from collections import Counter
import json
from pathlib import Path
from time import perf_counter

from rates_audit_replay import OUT, archive, compare, growth_only_checks, replay


ARMS = "refuse-all", "take-all", "take1-all", "take-born"
BIASES = 0.3, 0.6, 0.9


def candidate_counts(row):
    v = row["gate verdicts"]
    p = row["proposal totals"]
    count = sum(v.values())
    assert count == p["all attempts"] - p.get("already held", 0) - p.get("repeated distinction", 0)
    assert v.get("kept", 0) + v.get("kept, implied knots laid", 0) == row["births"] - 1
    only_implied = sum(v.get(name, 0) for name in ("kept, implied knots laid", "two or more implied relations", "implied relation unheld"))
    return {"evaluated proposals": count, "only implied relations": only_implied, **p}


def aggregate(total, row, refusing, laying, observed):
    events = row["laying events"]
    sizes = row["accepted prefix distinction counts"]
    v = row["gate verdicts"]
    checks = row["implied-knot checks"]
    assert checks.get("laws taken up", 0) == checks.get("implied by born knots", 0)
    assert checks.get("brute-force checked", 0) == checks.get("states unchanged (brute force)", 0)
    n_laid = row["knots"] - row["births"]
    assert n_laid == sum(len(e["implied knots"]) for e in events)
    proposals = candidate_counts(row)
    total["counts"].update({
        "runs": 1, "runs reaching the cap": not row["stalled"], "runs laying": bool(events), "knots laid": n_laid,
        "stalled before cap": row["stalled"], "accepted births excluding founder": row["births"] - 1,
        "runs with a gate evaluation whose only fault was an implied relation": proposals["only implied relations"] > 0,
        "runs reaching 27 distinctions": max(sizes, default=3) >= 27,
        "runs with at least one birth laying multiple knots": any(len(e["implied knots"]) > 1 for e in events),
        "ordering differs from refusing": row["final stage"] != refusing["final stage"],
        "born ordering differs from refusing": row["final born"] != refusing["final born"],
        "stall differs from refusing": row["stalled"] != refusing["stalled"],
        "ordering differs from unbounded laying": row["final stage"] != laying["final stage"],
        "born ordering differs from unbounded laying": row["final born"] != laying["final born"],
        "stall differs from unbounded laying": row["stalled"] != laying["stalled"],
        "recorded completed reading": observed is not None,
        "missing completed reading, laid": observed is None and bool(events),
        "missing completed reading, no laying": observed is None and not events,
    })
    if events:
        total["first laying birth"][row["first implied knot at birth"]] += 1
    total["verdicts"].update(v)
    total["proposal totals"].update(proposals)
    total["implied-knot checks"].update(checks)
    total["births by laid knots"].update(row["births laying k implied knots"])
    total["final distinction counts"][max(sizes, default=3)] += 1


def packed(row):
    return {"births": row["births"], "knots": row["knots"], "stalled": row["stalled"],
            "first implied knot at birth": row["first implied knot at birth"],
            "most at one birth": max(map(int, row["births laying k implied knots"]), default=0),
            "distinctions": max(row["accepted prefix distinction counts"], default=3),
            "verdicts": row["gate verdicts"], "checks": row["implied-knot checks"]}


def comparison_to_growth_all(result, raw):
    if not raw:
        return None
    full = {(r["b"], r["run"]): r for r in raw["runs"]}
    verdicts = Counter()
    for key, record in result.items():
        expected = full.get(key)
        if expected is None:
            continue
        for arm in ARMS:
            rechecked = record[arm]
            observed = expected[arm]
            for f in ("births", "stalled", "first implied knot at birth", "most at one birth", "verdicts", "checks",
                      "same history as refuse", "same history as take-all"):
                assert rechecked[f] == observed[f], (key, arm, f)
            assert rechecked["knots"] - rechecked["births"] == observed["implied knots"]
            verdicts[arm] += 1
    return dict(verdicts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--runs", type=int, default=300)
    args = parser.parse_args()
    start = perf_counter()
    archived = {arm: archive(arm) for arm in ARMS}
    study_growth_path = OUT / "growth_all.json"
    companion = {(r["b"], r["run"]): r for r in json.loads((OUT / "take1_vs_take.json").read_text())}
    reports = {}
    stages = {}
    for b in BIASES:
        tallies = {
            arm: {f: Counter() for f in ("counts", "verdicts", "proposal totals", "implied-knot checks",
                                        "births by laid knots", "final distinction counts", "first laying birth")}
            for arm in ARMS
        }
        for run in range(args.runs):
            key = b, run
            rows = {arm: replay(b, run, arm) for arm in ARMS}
            for arm, row in rows.items():
                observed = archived[arm].get(key)
                if observed is not None:
                    checks = compare(row, observed)
                    assert all(checks.values()), (key, arm, checks)
                growth = growth_only_checks(row, companion[key])
                assert all(growth.values()), (key, arm, growth)
                aggregate(tallies[arm], row, rows["refuse-all"], rows["take-all"], observed)
            assert companion[key]["same history"] == (rows["take-all"]["final stage"] == rows["take1-all"]["final stage"]), key
            stages[key] = {arm: {**packed(row), "same history as refuse": row["final stage"] == rows["refuse-all"]["final stage"],
                                 "same history as take-all": row["final stage"] == rows["take-all"]["final stage"]}
                           for arm, row in rows.items()}
            if (run + 1) % 100 == 0:
                print(f"bias {b}, {run + 1} paired seeds in {perf_counter() - start:.1f} seconds", flush=True)
        reports[str(b)] = tallies
    raw = json.loads(study_growth_path.read_text()) if study_growth_path.exists() else None
    report = {
        "seeds per bias and arm": args.runs,
        "per bias and arm": reports,
        "study growth_all record comparisons": comparison_to_growth_all(stages, raw),
        "rows": [{"b": b, "run": run, **row} for (b, run), row in stages.items()],
        "seconds": round(perf_counter() - start, 3),
    }
    args.output.write_text(json.dumps(report, separators=(",", ":")) + "\n")
    print("seconds", report["seconds"])


if __name__ == "__main__":
    main()
