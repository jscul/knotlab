"""Recount the saved and current rates and compare the corresponding seed records."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter


OUT = Path(__file__).resolve().parents[1] / "out"
BASELINE = OUT.parents[1] / "PAIR-TOWER-20261202-001" / "out"
TAKE, LIMIT, BORN, PILOT = "run_rates_take", "run_rates_take1_all", "run_rates_take_born", "run_rates_take_v1"
ARMS = {TAKE: ("take", "all"), LIMIT: ("take1", "all"), BORN: ("take", "born"), PILOT: ("take", "all")}
BIASES = 0.3, 0.6, 0.9
EXPECTED = {(b, r) for b in BIASES for r in range(300)}
LAUNCH = {TAKE: 190, LIMIT: 59, BORN: 65, PILOT: 65}


def load(path):
    return json.loads(path.read_text())


def key(row):
    return row["b"], row["run"]


def subset(rows, bias):
    return [r for r in rows if r["b"] == bias]


def named(rows):
    return {str(b): rows(b) for b in BIASES}


def by_key(rows):
    return {key(r): r for r in rows}


def read_runner(name, limit):
    path = OUT / name
    state = load(path / "state.json")
    job = load(path / "job.json")
    content = (path / "results.jsonl").read_text()
    updates = [json.loads(line) for line in content.splitlines(keepends=True)[:limit] if line.endswith("\n")]
    latest = {row["case"]: row for row in updates}
    statuses = Counter(d["status"] for d in latest.values())
    rows = [d["result"] for d in latest.values() if d["status"] == "ok"]
    assert len(by_key(rows)) == len(rows)
    for row in rows:
        assert (row["rule"], row["pairs from"]) == ARMS[name]
        b, run = key(row)
        assert f"{row['rule']}-{row['pairs from']}-b{b}-r{run}" in latest
    return rows, {
        "configuration": job["params"], "state started": state["started"], "state heartbeat": state["heartbeat"],
        "state counts": state["counts"], "state flags": {k: state[k] for k in ("final", "stopped", "complete")},
        "state in flight": len(state["in_flight"]), "record status counts": dict(statuses),
        "archived updates": len(updates), "ignored older updates": len(updates) - len(latest),
        "record time range": extremes([d["finished_at"] for d in latest.values()]),
        "ok runs by bias": named(lambda b: len(subset(rows, b))),
        "missing ok key counts by bias": named(lambda b: 300 - len(subset(rows, b))),
    }


def extremes(data):
    if not data:
        return None
    ordered = sorted(data)
    return [ordered[0], ordered[len(ordered) // 2], ordered[-1]]


def distinctions(knots):
    return len({v for t in knots for v in t})


def read_flags(rows):
    return (any(r["strict bound triples"] > 0 for r in rows),
            any(r.get("binding sets", 0) > 0 for r in rows),
            any(r.get("binding sets", 0) > 0 and r["distinctions"] >= 27 for r in rows))


def lenses(row, name, post_only=False):
    rows = row["rows"]
    if name == "all knots":
        return [r[name] for r in rows]
    if post_only and any(name in r for r in rows):
        return [r.get(name) for r in rows if name in r]
    return [r.get(name, r["all knots"]) for r in rows]


def first_lay(row):
    return row.get("first implied knot at birth")


def laid_counts(row):
    return row.get("births laying k implied knots", row.get("births taking up k laws"))


def check_knots_and_rows(row):
    """Decode the ordered raw stages independently of the growth counter."""
    stage = [tuple(k) for k in row["final stage"]]
    born = [tuple(k) for k in row["final born"]]
    assert stage[0] == born[0] == (0, 1, 2)
    assert len(set(stage)) == len(stage) == row["knots"]
    assert len(set(born)) == len(born) == row["births"]
    assert set(born) <= set(stage)
    assert all(tuple(sorted(set(k))) == k and len(k) == 3 for k in stage)
    assert row["stalled"] == (len(born) < 49)
    layout = defaultdict(list)
    index = 0
    pairs = set()
    held = set()
    for knot in stage:
        if index < len(born) and knot == born[index]:
            assert not pairs or any(pair in pairs for pair in combinations(knot, 2))
            unheld = set(knot) - held
            assert index == 0 or unheld <= {len(held)}
            held.update(knot)
            index += 1
        else:
            assert knot not in born and set(knot) <= held
            layout[index].append(knot)
        if knot in born or row["pairs from"] == "all":
            pairs.update(combinations(knot, 2))
    assert index == len(born)
    layoffs = Counter(str(len(layout.get(i, []))) for i in range(2, len(born) + 1))
    assert layoffs == laid_counts(row)
    if "first implied knot at birth" in row:
        assert first_lay(row) == min(layout, default=None)
    checks = row.get("implied-knot checks", row.get("uptake checks"))
    assert checks.get("uptake events", 0) == len(layout)
    assert checks.get("laws taken up", 0) == len(stage) - len(born)
    assert checks.get("implied by born knots", 0) == len(stage) - len(born)
    assert checks.get("brute-force checked", 0) == checks.get("states unchanged (brute force)", 0)
    expected_checkpoints = sorted(set(range(7, len(born) + 1, 7)) | {len(born)})
    assert [r["births"] for r in row["rows"]] == expected_checkpoints
    for checkpoint in row["rows"]:
        k = checkpoint["births"]
        total = k + sum(len(adds) for i, adds in layout.items() if i <= k)
        a = checkpoint["all knots"]
        assert (a["knots"], a["distinctions"]) == (total, distinctions(stage[:total]))
        assert ("born knots only" in checkpoint) == (total != k)
        if total != k:
            z = checkpoint["born knots only"]
            assert (z["knots"], z["distinctions"]) == (k, distinctions(born[:k]))
    return min(layout, default=None)


def summarize(rows, post_only=False):
    verdicts = Counter()
    checks = Counter()
    lays = Counter()
    for row in rows:
        verdicts.update(row["gate verdicts"])
        checks.update(row["implied-knot checks"])
        lays.update({k: n for k, n in laid_counts(row).items() if k != "0"})
    proposals = sum(verdicts.values())
    implicated = sum(verdicts[k] for k in ("kept, implied knots laid", "implied relation unheld", "two or more implied relations"))
    whole = [read_flags(lenses(r, "all knots")) for r in rows]
    born = [read_flags(lenses(r, "born knots only", post_only)) for r in rows]
    first = [first_lay(r) for r in rows if first_lay(r) is not None]
    reuse_key = "same history as PAIR-TOWER (final stage equal)"
    return {
        "runs": len(rows), "stalled before 49 births": sum(r["stalled"] for r in rows),
        "runs laying an implied knot (history differs from the refusing rule)": len(first),
        "implied knots laid in all": sum(int(k) * n for k, n in lays.items()),
        "births by implied knots laid (k > 0)": dict(lays),
        "first implied knot at birth (min, median, max)": extremes(first),
        "proposals evaluated": proposals, "verdicts": dict(verdicts),
        "share of proposals whose only fault is implied relations": round(implicated / proposals, 5) if proposals else None,
        "implied-knot checks": dict(checks),
        "PAIR-TOWER history reused (stage equal)": sum(r.get(reuse_key) is True for r in rows),
        "PAIR-TOWER history differs though nothing laid": sum(r.get(reuse_key) is False for r in rows),
        "one layer (all knots)": sum(f[0] for f in whole), "one layer (born knots only)": sum(f[0] for f in born),
        "free-reading binding found (all knots)": sum(f[1] for f in whole),
        "free-reading binding found on 27 or more distinctions (all knots)": sum(f[2] for f in whole),
        "free-reading binding found on 27 or more distinctions (born knots only)": sum(f[2] for f in born),
        "readings differ between all knots and born knots only (runs)": sum(a != b for a, b in zip(whole, born)),
        "final distinctions (min, median, max)": extremes([distinctions(r["final stage"]) for r in rows]),
    }


def baseline_summary(rows):
    for row in rows:
        flags = read_flags(row["rows"])
        assert flags[:2] == (row["one layer"], row["two layers"])
        assert row["knots"] == len(row["final stage"])
        assert row["stalled"] == (row["knots"] < 49)
        assert [r["knots"] for r in row["rows"]] == sorted(set(range(7, row["knots"] + 1, 7)) | {row["knots"]})
        assert all(r["distinctions"] == distinctions(row["final stage"][:r["knots"]]) for r in row["rows"])
    sizes = [distinctions(r["final stage"]) for r in rows]
    first = [next((p["knots"] for p in r["rows"] if p["strict bound triples"]), None) for r in rows]
    return {
        "runs": len(rows), "stalled before 49 knots": sum(r["stalled"] for r in rows),
        "one layer by 49 knots (a strict bound triple)": sum(f is not None for f in first),
        "first seen at knots": dict(Counter(map(str, first))),
        "free-reading binding sets by 49 knots": sum(r["two layers"] for r in rows),
        "two-layer reading possible (27 or more distinctions) with a binding set": sum(read_flags(r["rows"])[2] for r in rows),
        "final distinctions (min, median, max)": extremes(sizes), "runs reaching 27 distinctions": sum(n >= 27 for n in sizes),
    }


def opportunities(values):
    tests = {
        "at least 9 distinctions": lambda r: r["distinctions"] >= 9,
        "strict bound triple": lambda r: r["strict bound triples"] > 0,
        "at least 27 distinctions": lambda r: r["distinctions"] >= 27,
        "at least 27 distinctions and sign pair": lambda r: r["distinctions"] >= 27 and r["sign pairs"] > 0,
        "at least 27 distinctions and four compatible crossings": lambda r: r["distinctions"] >= 27 and r.get("most compatible", 0) >= 4,
        "at least 27 distinctions and five compatible crossings": lambda r: r["distinctions"] >= 27 and r.get("most compatible", 0) >= 5,
        "positive free-reading screen": lambda r: r.get("binding sets", 0) > 0,
        "positive free-reading screen with at least 27 distinctions": lambda r: r["distinctions"] >= 27 and r.get("binding sets", 0) > 0,
        "unfinished free-reading screen": lambda r: r.get("screen finished") is False,
        "unfinished free-reading screen with at least 27 distinctions": lambda r: r["distinctions"] >= 27 and r.get("screen finished") is False,
    }
    counts = {"recorded runs": len(values), "checkpoint readings": sum(map(len, values))}
    for name, predicate in tests.items():
        per_history = [sum(predicate(r) for r in group) for group in values]
        counts[name] = {"runs": sum(n > 0 for n in per_history), "checkpoints": sum(per_history)}
    return counts


def compare_reuse(rows, baseline, name):
    counts = Counter()
    for row in rows:
        ref = baseline[key(row)]
        first = check_knots_and_rows(row)
        old = {x["knots"]: x for x in ref["rows"]}
        if first is None:
            counts["no-laying histories"] += 1
            assert row["final stage"] == row["final born"] == ref["final stage"]
            assert row["stalled"] == ref["stalled"]
            assert [c["all knots"] for c in row["rows"]] == ref["rows"]
            counts["no-laying checkpoints identical"] += len(old)
            if name != PILOT:
                assert row["readings"] == "PAIR-TOWER (same history)"
                assert row["same history as PAIR-TOWER (final stage equal)"] is True
        else:
            counts["laying histories"] += 1
            assert row["final born"][:first - 1] == ref["final stage"][:first - 1]
            assert row["final born"][first - 1:first] != ref["final stage"][first - 1:first]
            if name != PILOT:
                assert row["readings"] == "read here"
            for c in row["rows"]:
                if c["births"] < first and c["births"] in old:
                    assert c["all knots"] == old[c["births"]]
                    counts["shared pre-laying checkpoints identical"] += 1
    return dict(counts)


def matched(rows, others, baseline=False):
    first, second = by_key(rows), by_key(others)
    counts = Counter()
    for k in sorted(first.keys() & second.keys()):
        a, b = first[k], second[k]
        counts["matched seeds"] += 1
        counts["ordered final stage differs"] += a["final stage"] != b["final stage"]
        counts["ordered born knots differ"] += a["final born"] != (b["final stage"] if baseline else b["final born"])
        counts["stall differs"] += a["stalled"] != b["stalled"]
        first_checks = {p["births"]: p["all knots"] for p in a["rows"]}
        if baseline:
            second_checks = {p["knots"]: p for p in b["rows"]}
        else:
            second_checks = {p["births"]: p["all knots"] for p in b["rows"]}
        shared_checks = [(first_checks[m], second_checks[m]) for m in first_checks.keys() & second_checks.keys()]
        counts["shared checkpoint counts"] += len(shared_checks)
        changed = sum(x["strict bound triples"] != y["strict bound triples"] for x, y in shared_checks)
        counts["strict hit count differs at shared checkpoints"] += changed
        counts["runs with a strict hit count difference"] += changed > 0
        for name in ("all knots", "born knots only"):
            a_read = lenses(a, name)
            b_read = b["rows"] if baseline else lenses(b, name)
            a_flags, b_flags = read_flags(a_read), read_flags(b_read)
            for i, signal in enumerate(("strict hit", "screen hit", "eligible screen hit")):
                counts[f"{name}, {signal} gained"] += a_flags[i] and not b_flags[i]
                counts[f"{name}, {signal} lost"] += b_flags[i] and not a_flags[i]
    return dict(counts)


def compare_full_reading_pilot(pilot, current):
    old, now = by_key(pilot), by_key(current)
    count = Counter()
    for k in old.keys() & now.keys():
        earlier, later = old[k], now[k]
        assert all(earlier[x] == later[x] for x in ("births", "knots", "final born", "final stage", "stalled", "rows"))
        assert earlier["uptake checks"] == later["implied-knot checks"]
        assert laid_counts(earlier) == laid_counts(later)
        previous = {"bond of another shape" if k == "twisted bond" else k: v for k, v in earlier["gate verdicts"].items()}
        current_gate = later["gate verdicts"].copy()
        if "kept, implied knots laid" in current_gate:
            current_gate["kept"] = current_gate.get("kept", 0) + current_gate.pop("kept, implied knots laid")
        assert previous == current_gate
        count["identical ordered stages and complete reading records"] += 1
        count["checkpoints in these records"] += len(earlier["rows"])
    return dict(count)


def recount_companion(rows, by_arm, baseline):
    counts = defaultdict(Counter)
    matches = Counter()
    known = {arm: by_key(records) for arm, records in by_arm.items()}
    for row in rows:
        k = key(row)
        b, _ = k
        count = counts[b]
        count["runs"] += 1
        for arm in ("take", "take1"):
            count[f"{arm} laid in runs"] += row[f"{arm} laid"] > 0
            count[f"{arm} knots laid"] += row[f"{arm} laid"]
            count[f"{arm} stalls"] += row[f"{arm} stalled"]
            count[f"{arm} stall differences versus refusing"] += row[f"{arm} stalled"] != baseline[k]["stalled"]
        count["take1 births refused for multiple implied knots"] += row["take1 verdicts"].get("two or more implied relations", 0)
        count["take1 evaluated proposals"] += sum(row["take1 verdicts"].values())
        count["ordered final stage differs (recorded)"] += not row["same history"]
        count["take1 births"] += row["take1 births"]
        if (a := known[TAKE].get(k)) is not None:
            matches["take"] += 1
            assert a["stalled"] == row["take stalled"] and a["knots"] - a["births"] == row["take laid"]
            assert max(map(int, laid_counts(a)), default=0) == row["take most at one birth"]
        if (r := known[LIMIT].get(k)) is not None:
            matches["take1"] += 1
            assert r["stalled"] == row["take1 stalled"] and r["knots"] - r["births"] == row["take1 laid"]
            assert (r["births"], r["gate verdicts"]) == (row["take1 births"], row["take1 verdicts"])
            if a is not None:
                matches["ordered stage equality independently checkable"] += 1
                assert row["same history"] == (a["final stage"] == r["final stage"])
    return {"per bias": {str(b): dict(c) for b, c in counts.items()}, "matching reader records": dict(matches)}


def identify_growth_only_reads(growth, reader_records, baseline, arm):
    """Use the no-laying equality and available pre-laying checkpoints to bound finite-roster counts."""
    counts = Counter()
    lower = Counter()
    remaining = Counter()
    matched_refusing = defaultdict(Counter)
    names = "strict first-layer hit", "screen hit", "eligible screen hit"
    for run in growth:
        k = key(run)
        replay = run[arm]
        first_laying = replay["first implied knot at birth"]
        first_to_end = replay["births"]
        counts["runs"] += 1
        if k in reader_records:
            counts["completed reader record"] += 1
            r = reader_records[k]
            assert first_laying == first_lay(r) and first_to_end == r["births"]
            rows = {lens: lenses(r, lens) for lens in ("all knots", "born knots only")}
            complete = True
        elif first_laying is None:
            assert replay["same history as refuse"]
            counts["additional complete reading by no-laying equality"] += 1
            rows = dict.fromkeys(("all knots", "born knots only"), baseline[k]["rows"])
            complete = True
        else:
            counts["laid without a completed reader record"] += 1
            prefix = [r for r in baseline[k]["rows"] if r["knots"] % 7 == 0 and r["knots"] < first_laying]
            counts["pre-laying checkpoints transferred"] += len(prefix)
            rows = dict.fromkeys(("all knots", "born knots only"), prefix)
            complete = False
        reference = read_flags(baseline[k]["rows"])
        for lens, available in rows.items():
            for f, ref, measure, minimum in zip(read_flags(available), reference, names, (9, 15, 27)):
                field = f"{lens}: {measure}"
                if f:
                    lower[field] += 1
                    matched_refusing[field]["known gain over refusing"] += not ref
                elif not complete and replay["distinctions"] >= minimum:
                    remaining[field] += 1
                    matched_refusing[field]["unidentified with a refusing hit"] += ref
                    matched_refusing[field]["unidentified without a refusing hit"] += not ref
                else:
                    matched_refusing[field]["known loss versus refusing"] += ref
    return {**dict(counts), "finite roster hit bounds": {
        f"{lens}: {measure}": {"known positive": lower[f"{lens}: {measure}"],
                               "known negative": counts["runs"] - lower[f"{lens}: {measure}"] - remaining[f"{lens}: {measure}"],
                               "unidentified": remaining[f"{lens}: {measure}"],
                               **dict(matched_refusing[f"{lens}: {measure}"])}
        for lens in ("all knots", "born knots only") for measure in names
    }}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--census", type=Path)
    args = parser.parse_args()
    start = perf_counter()
    latest, state = {}, {}
    for name in ARMS:
        latest[name], state[name] = read_runner(name, args.limit)
    base = [r for path in sorted(BASELINE.glob("rates_b*_*.json")) for r in load(path)]
    pt = by_key(base)
    assert len(base) == len(pt) == len(EXPECTED) and set(pt) == EXPECTED
    base_summary = named(lambda b: baseline_summary(subset(base, b)))
    assert base_summary == load(BASELINE / "rates_summary.json")
    current = {name: named(lambda b: summarize(subset(latest[name], b))) for name in (TAKE, LIMIT, BORN)}
    saved_prefix, present = {}, {}
    if args.limit is None:
        saved = load(OUT / "rates_summary.json")
        for name in (TAKE, LIMIT, BORN):
            count = sum(r["runs"] for r in saved[name].values())
            prefix = latest[name][:count]
            assert saved[name] == named(lambda b: summarize(subset(prefix, b), post_only=True))
            saved_prefix[name] = {"by bias": {b: saved[name][b]["runs"] for b in saved[name]}, "summary reproduced": True,
                                  "unchanged with pre-laying born readings restored": saved[name] == named(lambda b: summarize(subset(prefix, b)))}
            present[name] = latest[name][:LAUNCH[name]]
        assert saved["PAIR-TOWER refusing rule (its rates_summary.json)"] == base_summary
        present[PILOT] = latest[PILOT][:LAUNCH[PILOT]]
    reuse = {name: compare_reuse(rows, pt, name) for name, rows in latest.items()}
    complete_growth = load(OUT / "take1_vs_take.json")
    assert len(complete_growth) == len(by_key(complete_growth)) == len(EXPECTED) and set(by_key(complete_growth)) == EXPECTED
    pilot = latest[PILOT]
    pilot_keys = set(by_key(pilot))
    expected_pilot = [(b, run) for run in range(300) for b in BIASES][:len(pilot)]
    result = {
        "launch successful records by bias": {name: named(lambda b: len(subset(rows, b))) for name, rows in present.items()},
        "current runner state": state, "saved prefix": saved_prefix, "current rates": current, "refusing summary": base_summary,
        "reused and fresh comparison": reuse,
        "full-reading first completion sample": {"records": len(pilot), **compare_full_reading_pilot(pilot, latest[TAKE]),
                                                 "matching first scheduled cases": len(pilot_keys & set(expected_pilot)),
                                                 "missing first scheduled cases": sorted(set(expected_pilot) - pilot_keys),
                                                 "completed outside first scheduled cases": sorted(pilot_keys - set(expected_pilot))},
        "two laying forms, archived growth only": recount_companion(complete_growth, latest, pt),
        "opportunities": {name: named(lambda b: {lens: opportunities([lenses(r, lens) for r in subset(rows, b)])
                                                   for lens in ("all knots", "born knots only")})
                          for name, rows in latest.items() if name != PILOT},
        "refusing opportunities": named(lambda b: opportunities([r["rows"] for r in subset(base, b)])),
        "matched seed differences": {
            **{f"{name} versus refusing": named(lambda b: matched(subset(latest[name], b), subset(base, b), baseline=True))
               for name in (TAKE, LIMIT, BORN)},
            f"{TAKE} versus {LIMIT}": named(lambda b: matched(subset(latest[TAKE], b), subset(latest[LIMIT], b))),
            f"{TAKE} versus {BORN}": named(lambda b: matched(subset(latest[TAKE], b), subset(latest[BORN], b))),
        },
        "all and born readings": {
            name: named(lambda b: {
                "histories read both ways": sum(any("born knots only" in c for c in r["rows"]) for r in subset(rows, b)),
                "checkpoints read both ways": sum("born knots only" in c for r in subset(rows, b) for c in r["rows"]),
                "checkpoints with different strict hit counts": sum(c["all knots"]["strict bound triples"] != c["born knots only"]["strict bound triples"]
                    for r in subset(rows, b) for c in r["rows"] if "born knots only" in c),
                "histories changed when restoring pre-laying born readings": [r["run"] for r in subset(rows, b)
                    if read_flags(lenses(r, "born knots only")) != read_flags(lenses(r, "born knots only", post_only=True))],
            }) for name, rows in latest.items() if name != PILOT},
        "study growth_all.json present": (OUT / "growth_all.json").exists(),
        "seconds": round(perf_counter() - start, 3),
    }
    if args.census:
        census = load(args.census)["rows"]
        result["finite roster coverage using independent growth replay"] = {
            arm: named(lambda b: identify_growth_only_reads(subset(census, b), by_key(latest[name]), pt, arm))
            for name, arm in ((TAKE, "take-all"), (LIMIT, "take1-all"), (BORN, "take-born"))
        }
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print("saved structural checks and rates", result["seconds"], "seconds")


if __name__ == "__main__":
    main()
