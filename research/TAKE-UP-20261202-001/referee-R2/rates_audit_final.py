"""Reconcile the finalized records with the saved independent growth replay."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from time import perf_counter

from rates_audit_archive import ARMS as READER_ARMS
from rates_audit_archive import BASELINE, BIASES, EXPECTED, LIMIT, OUT, TAKE, by_key, key, lenses, named, opportunities, read_runner, subset
from rates_audit_census import ARMS, comparison_to_growth_all


def load(path):
    return json.loads(path.read_text())


def extrema(values):
    if not values:
        return None
    order = sorted(values)
    return {"min": order[0], "median": median(order), "upper median": order[len(order) // 2], "max": order[-1]}


def growth_summary(rows, b, arm):
    records = [r[arm] for r in subset(rows, b)]
    verdicts, checks = Counter(), Counter()
    for r in records:
        verdicts.update(r["verdicts"])
        checks.update(r["checks"])
    return {"runs": len(records), "stalled before 49 births": sum(r["stalled"] for r in records),
            "runs laying an implied knot": sum(r["knots"] > r["births"] for r in records),
            "implied knots": sum(r["knots"] - r["births"] for r in records),
            "most at one birth": max(r["most at one birth"] for r in records),
            "same history as the refusing rule": sum(r["same history as refuse"] for r in records),
            "same history as the laying rule": sum(r["same history as take-all"] for r in records),
            "verdicts": dict(verdicts), "implied-knot checks": dict(checks)}


def percentages(counts, all_attempts):
    evaluated = sum(counts.values())
    only_implied = sum(counts.get(f, 0) for f in ("implied relation unheld", "kept, implied knots laid", "two or more implied relations"))
    numerators = {"only implied relations": only_implied, "bond of another shape": counts["bond of another shape"],
                  "frozen or tie": counts["frozen or tie"]}
    return {"all proposals including repeated distinctions and already held knots": all_attempts,
            "evaluated proposals": evaluated, "numerators": numerators,
            "percentage of evaluated proposals": {k: round(100 * v / evaluated, 6) for k, v in numerators.items()},
            "percentage of all proposals": {k: round(100 * v / all_attempts, 6) for k, v in numerators.items()}}


def compact_stage(checkpoint, row):
    return {"born knots": checkpoint, "knots": row["knots"], "distinctions": row["distinctions"],
            "strict bound triples": row["strict bound triples"], "sign pairs": row["sign pairs"],
            "most compatible": row.get("most compatible", 0), "binding sets": row.get("binding sets", 0),
            "screen finished": row.get("screen finished")}


def compare_twin(laying, refusing):
    labels = "all knots", "born knots only", "refusing twin"
    whole = [p["births"] for p in laying["rows"]]
    rows = {lens: [compact_stage(k, r) for k, r in zip(whole, lenses(laying, lens))] for lens in labels[:2]}
    rows[labels[2]] = [compact_stage(r["knots"], r) for r in refusing["rows"]]
    first = {lens: next((r["born knots"] for r in series if r["strict bound triples"]), None) for lens, series in rows.items()}
    aligned = {k: {label: r for label, series in rows.items() for r in series if r["born knots"] == k}
               for k in sorted({r["born knots"] for series in rows.values() for r in series})}
    assert all(len(x) == 3 for x in aligned.values())
    differences = {}
    for lens in labels[1:]:
        counts = Counter()
        for readings in aligned.values():
            a, b = readings[labels[0]], readings[lens]
            for field in a.keys() - {"born knots"}:
                counts[field] += a[field] != b[field]
            counts["strict bound triple present"] += bool(a["strict bound triples"]) != bool(b["strict bound triples"])
            counts["strict bound triple only with laying rule"] += bool(a["strict bound triples"]) and not b["strict bound triples"]
        differences[lens] = dict(counts)
    return {"b": laying["b"], "run": laying["run"], "first implied knot at birth": laying["first implied knot at birth"],
            "first checkpoint with a strict bound triple": first, "different checkpoints by measured field": differences,
            "checkpoint readings": aligned}


def changed_summary(twins):
    labels = "all knots", "born knots only", "refusing twin"
    summaries = {}
    for b in BIASES:
        cases = [r for r in twins if r["b"] == b]
        summaries[str(b)] = {}
        for lens in labels:
            readings = [[r[lens] for r in case["checkpoint readings"].values()] for case in cases]
            counts = opportunities(readings)
            for title, accept in (("sign pair at any size", lambda r: r["sign pairs"] > 0),
                                  ("sign pair below 27 distinctions", lambda r: r["sign pairs"] > 0 and r["distinctions"] < 27)):
                counts[title] = {"runs": sum(any(accept(p) for p in history) for history in readings),
                                 "checkpoints": sum(accept(p) for history in readings for p in history)}
            summaries[str(b)][lens] = counts
        for lens in labels[1:]:
            totals = Counter()
            for case in cases:
                totals.update(case["different checkpoints by measured field"][lens])
                same = case["first checkpoint with a strict bound triple"]
                totals["runs with differing first strict hit"] += same[lens] != same["all knots"]
                totals["runs with differing strict roster counts"] += case["different checkpoints by measured field"][lens]["strict bound triples"] > 0
            summaries[str(b)][f"differences from all knots: {lens}"] = dict(totals)
    return summaries


def bounded_differences(replay, completed, unbounded):
    bounded_records = by_key(completed)
    unbounded_records = by_key(unbounded)
    output = {}
    for b in BIASES:
        counts = Counter()
        reused_keys = []
        for k, bundle in replay.items():
            if k[0] != b:
                continue
            bounded = bundle["take1-all"]
            if bounded["same history as take-all"]:
                continue
            counts["different from unbounded laying"] += 1
            counts["can reuse refusing readings"] += bounded["same history as refuse"]
            counts["completed unbounded readings"] += k in unbounded_records
            counts["completed unbounded readings and refusing readings transferable to second form"] += (
                k in unbounded_records and bounded["same history as refuse"])
            row = bounded_records.get(k)
            if row is not None:
                counts["completed second-form readings"] += 1
                if row["readings"] == "PAIR-TOWER (same history)":
                    counts["archived second-form readings reused"] += 1
                    reused_keys.append(k[1])
                else:
                    counts["completed fresh second-form readings"] += 1
            elif not bounded["same history as refuse"]:
                counts["second-form readings requiring a fresh reading with no completed record"] += 1
        output[str(b)] = {**dict(counts), "runs with reused completed records": sorted(reused_keys)}
    return output


def missing_reads(reader_name, arm, completed, replay):
    latest = {d["case"]: d for line in (OUT / reader_name / "results.jsonl").read_text().splitlines() if (d := json.loads(line))}
    sparse = Counter()
    failures = []
    for d in latest.values():
        if d["status"] == "ok":
            continue
        _, _, b_tag, run_tag = d["case"].split("-")
        b, run = float(b_tag[1:]), int(run_tag[1:])
        independent = replay.get((b, run))
        if independent is None:
            continue
        first = independent[arm]["first implied knot at birth"]
        failures.append({"b": b, "run": run, "status": d["status"], "first implied knot at birth": first})
        sparse[(b, "changed" if first else "unchanged", d["status"])] += 1
    complete = by_key(completed)
    records = {}
    for b in BIASES:
        rows = {k: r for k, r in replay.items() if k[0] == b and r[arm]["first implied knot at birth"] is not None}
        done = len(rows.keys() & complete.keys())
        problems = sum(n for (bias, group, _), n in sparse.items() if bias == b and group == "changed")
        records[str(b)] = {"growth histories that differ from refusing": len(rows), "completed checkpoint readings": done,
                           "failed reader records": problems, "no archived reader record": len(rows) - done - problems}
    return {"records for changed histories": records, "failed reader records": failures}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--census", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    full = load(args.census)
    source = load(OUT / "growth_all.json")
    replay = by_key([r for r in full["rows"] if not args.pilot or r["run"] < 12])
    if not args.pilot:
        assert set(replay) == set(by_key(source["runs"])) == EXPECTED
        assert len(full["rows"]) == len(source["runs"]) == 900
    agreements = comparison_to_growth_all(replay, source)
    summary = named(lambda b: {arm: growth_summary(list(replay.values()), b, arm) for arm in ARMS})
    if not args.pilot:
        assert {b: arms for b, arms in source["summary"].items() if b != "seconds"} == summary
    final = {arm: read_runner(arm, None) for arm in READER_ARMS}
    old = by_key([r for path in BASELINE.glob("rates_b*_*.json") for r in load(path)])
    completed = [r for r in final[TAKE][0] if key(r) in replay]
    changed = [r for r in completed if r["first implied knot at birth"] is not None]
    twins = [compare_twin(r, old[key(r)]) for r in changed]
    percent = named(lambda b: {arm: percentages(source["summary"][str(b)][arm]["verdicts"],
        full["per bias and arm"][str(b)][arm]["proposal totals"]["all attempts"]) for arm in ARMS})
    growth_first = named(lambda b: {arm: extrema([r[arm]["first implied knot at birth"] for r in replay.values()
        if r["b"] == b and r[arm]["first implied knot at birth"] is not None]) for arm in ARMS})
    reading_first = named(lambda b: {name: extrema([r["first implied knot at birth"] for r in subset(rows, b)
        if r.get("first implied knot at birth") is not None]) for name, (rows, _) in final.items() if name != "run_rates_take_v1"})
    summary_files = [OUT / "growth_all.json", OUT / "rates_summary.json", OUT.parent / "decision.md"]
    stage_files = [OUT / arm / name for arm in READER_ARMS for name in ("state.json", "results.jsonl")]
    data = {"matched independent growth histories by arm": agreements, "final growth summary matched": not args.pilot,
            "growth summary": summary, "percentages by bias and arm": percent,
            "first implied knot, full growth": growth_first, "first implied knot, completed readers": reading_first,
            "reader job states": {arm: state for arm, (_, state) in final.items()},
            "changed histories with completed records": twins, "changed checkpoint opportunities": changed_summary(twins),
            "second form differs from unbounded laying": bounded_differences(replay, final[LIMIT][0], final[TAKE][0]),
            "missing changed readings": {name: missing_reads(name, "-".join(READER_ARMS[name]), final[name][0], replay)
                                         for name in READER_ARMS if name != "run_rates_take_v1"},
            "finalized input sha256": {str(p.relative_to(OUT.parent)): sha256(p.read_bytes()).hexdigest()
                                       for p in summary_files + stage_files}, "seconds": round(perf_counter() - start, 3)}
    args.output.write_text(json.dumps(data, indent=2) + "\n")
    print(f"matched {sum(agreements.values())} growth histories and compared {len(changed)} changed reading records in {data['seconds']} seconds")


if __name__ == "__main__":
    main()
