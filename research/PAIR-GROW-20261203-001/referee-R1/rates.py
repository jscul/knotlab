"""Audit stored attempt, endpoint, comparison and elapsed-time counts."""

import argparse
import ast
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
PREVIOUS = HERE.parent.parent / "CHECK-ABOVE-20261203-001" / "out"
HEADER = re.compile(
    r"height (\d+) crossings (\d+) units (\[.*?\]) pool (\d+)"
    r"(?: states (\d+))? +(\d+(?:\.\d+)?)"
)
UNIT = re.compile(
    r"unit (\d+) of (\d+) crossings (\d+) attempts (\d+) done (True|False)"
    r" knots (\d+) stage (\d+) (\d+(?:\.\d+)?)"
)
ROW = re.compile(
    r"(\d+) (finished|failed) (\d+) attempts (\[.*?\])"
    r"(.*?) (\d+(?:\.\d+)?)"
)
WRITTEN = re.compile(r"wrote (\S+) (\d+(?:\.\d+)?)")


def read_json(path):
    return json.loads(path.read_text())


def bounds(values):
    values = list(values)
    return [min(values), max(values)] if values else None


def fraction(numerator, denominator):
    return {
        "numerator": numerator,
        "denominator": denominator,
        "fraction": numerator / denominator if denominator else None,
    }


def summarize_units(units):
    groups = defaultdict(list)
    for unit in units:
        groups[unit["crossings"]].append(unit)
    return {
        size: fraction(sum(u["done"] for u in group), sum(u["attempts"] for u in group))
        | {"units reached": len(group), "first-attempt finishes": sum(
            u["done"] and u["attempts"] == 1 for u in group
        )}
        for size, group in sorted(groups.items())
    }


def stage_counts(rows, stage):
    profiles = [row[stage] for row in rows if stage in row]
    return {
        "layers": len(profiles),
        "knots range": bounds(p["knots"] for p in profiles),
        "strict": sum(p["strict"] for p in profiles),
        "with off-crossing knots": sum(bool(p["off the crossings"]) for p in profiles),
        "with state-loss counts": sum("states of the layer above lost" in p for p in profiles),
        "losing states": sum(bool(p.get("states of the layer above lost")) for p in profiles),
    }


def summarize(batch_rows):
    rows = [row for data in batch_rows for row in data["rows"]]
    finishers = [row for row in rows if row["finished"]]
    units = [u for row in rows for u in row["units"]]
    planned = sum(len(data["units"]) * len(data["rows"]) for data in batch_rows)
    return {
        "finished": fraction(len(finishers), len(rows)),
        "grown retained prefixes": stage_counts(rows, "grown"),
        "grown finished layers": stage_counts(finishers, "grown"),
        "thinned finished layers": stage_counts(finishers, "thinned"),
        "attempt frequencies by unit size": summarize_units(units),
        "scheduled unit slots": planned,
        "unit slots skipped after a failure": planned - len(units),
        "terminal failed unit sizes": [row["units"][-1]["crossings"] for row in rows if not row["finished"]],
        "growth seconds range": bounds(row["seconds"] for row in rows),
        "finished layer attempts range": bounds(sum(u["attempts"] for u in row["units"]) for row in finishers),
        "finished layers with no retries in stored histories": sum(
            all(u["attempts"] == 1 for u in row["units"]) for row in finishers
        ),
        "finished attempts times crossings": [
            sum(u["attempts"] * u["crossings"] for u in row["units"]) for row in finishers
        ],
    }


def audit_batch(path):
    data = read_json(path)
    height, source, ancestor, mode, order, check, cap, count, seed = data["argv"]
    height, ancestor, cap, count, seed = map(int, (height, ancestor, cap, count, seed))
    upper = data["layers"][str(height - 1)]
    assert len(data["rows"]) == count
    assert len(data["units"]) > 0
    assert sorted(map(tuple, upper)) == sorted(tuple(k) for u in data["units"] for k in u)
    if height > 2:
        parent = read_json(HERE.parent / source)
        assert {str(height - 1): parent["rows"][ancestor]["thinned list"], **parent["layers"]} == data["layers"]

    for number, row in enumerate(data["rows"]):
        assert row["run"] == number
        trace = row["units"]
        order_seen = [u["unit"] for u in trace]
        assert len(order_seen) == len(set(order_seen))
        if order == "s":
            assert order_seen == list(range(len(trace)))
        assert all(u["crossings"] == len(data["units"][u["unit"]]) for u in trace)
        assert all(1 <= u["attempts"] <= cap for u in trace)
        assert all(u["done"] for u in trace[:-1])
        assert all(u["done"] or u["attempts"] == cap for u in trace)
        assert row["finished"] == (len(trace) == len(data["units"]) and trace[-1]["done"])
        assert row["grown"]["knots"] == len(row["knots list"]) == sum(u["knots"] for u in trace if u["done"])
        assert len(row["knots list"]) == len(set(map(tuple, row["knots list"])))
        assert row["grown"]["off the crossings"] == off_crossing(row["knots list"], upper)
        assert ("thinned" in row) == (row["finished"] and height <= 3)
        if "thinned" in row:
            assert row["thinned"]["knots"] == len(row["thinned list"])
            assert set(map(tuple, row["thinned list"])) <= set(map(tuple, row["knots list"]))
            assert row["thinned"]["off the crossings"] == off_crossing(row["thinned list"], upper)
    return data


def off_crossing(knots, upper):
    crossings = set(map(tuple, upper))
    return sum(tuple(d // 3 for d in knot) not in crossings for knot in knots)


def parse_log(path):
    header, *lines = path.read_text().splitlines()
    height, crossings, sizes, pool, states, start = HEADER.fullmatch(header).groups()
    result = {
        "height": int(height), "crossings": int(crossings), "unit sizes": ast.literal_eval(sizes),
        "unfiltered pool": int(pool), "states above": int(states) if states else None,
        "setup seconds": float(start), "rows": [], "pending unit records": [],
    }
    for line in lines:
        if unit := UNIT.fullmatch(line.strip()):
            index, total, size, attempts, done, knots, retained, elapsed = unit.groups()
            trace = result["pending unit records"]
            assert int(total) == len(result["unit sizes"])
            assert int(size) == result["unit sizes"][int(index)]
            assert int(retained) == (trace[-1]["stage"] if trace else 0) + (int(knots) if done == "True" else 0)
            assert not trace or float(elapsed) >= trace[-1]["seconds"]
            trace.append({
                "unit": int(index), "crossings": int(size), "attempts": int(attempts), "done": done == "True",
                "knots": int(knots), "stage": int(retained), "seconds": float(elapsed),
            })
        elif row := ROW.fullmatch(line):
            index, finished, knots, attempts, thinned, elapsed = row.groups()
            assert int(index) == len(result["rows"])
            result["rows"].append({
                "run": int(index), "finished": finished == "finished", "knots": int(knots),
                "attempts": ast.literal_eval(attempts), "thinned": thinned.split(), "seconds": float(elapsed),
                "units": result["pending unit records"],
            })
            result["pending unit records"] = []
        elif written := WRITTEN.fullmatch(line):
            assert line == lines[-1]
            stem, elapsed = written.groups()
            result.update({"output": stem + ".json", "total seconds": float(elapsed)})
        else:
            raise ValueError(f"{path.name}: {line}")
    return result


def compare_log(log, data):
    assert log["height"] == int(data["argv"][0])
    assert log["unit sizes"] == list(map(len, data["units"]))
    assert log["crossings"] == sum(log["unit sizes"])
    assert len(log["rows"]) == len(data["rows"])
    assert not log["pending unit records"]
    rounding_slack = 0.05 * (len(log["rows"]) + 2)
    assert log["total seconds"] + rounding_slack >= log["setup seconds"] + sum(r["seconds"] for r in log["rows"])
    for saved, printed in zip(data["rows"], log["rows"], strict=True):
        for field in ("run", "finished", "seconds"):
            assert saved[field] == printed[field]
        assert saved["grown"]["knots"] == printed["knots"]
        assert [u["attempts"] for u in saved["units"]] == printed["attempts"]
        thinned = saved.get("thinned", {})
        assert [str(thinned.get(k)) for k in (
            "knots", "strict", "gate", "states of the layer above lost", "off the crossings"
        )] == printed["thinned"]
        if printed["units"]:
            assert len(saved["units"]) == len(printed["units"])
            for saved_unit, printed_unit in zip(saved["units"], printed["units"], strict=True):
                assert {k: v for k, v in saved_unit.items() if k != "refused"} == {
                    k: v for k, v in printed_unit.items() if k not in {"stage", "seconds"}
                }
            assert printed["units"][-1]["seconds"] == printed["seconds"]


def count_static_pool(upper, height, mode):
    crossings = set(map(tuple, upper))
    if mode == "cross":
        return {"unfiltered candidates": 27 * len(crossings), "k0 candidates": 27 * len(crossings)}
    width = 3 ** (height - 1)
    pairs = {(a, b) for a, b, _ in crossings}
    candidates = {(a, b, c) for a, b in pairs for c in range(2 * width, 3 * width)}
    clauses = [[sign * (d + 1) for d in knot] for knot in crossings for sign in (-1, 1)]
    # Global bit complementation makes the all-false and all-true queries equivalent.
    with Solver(bootstrap_with=clauses) as solver:
        extra = [k for k in sorted(candidates - crossings) if not solver.solve(assumptions=[d + 1 for d in k])]
    return {
        "unfiltered candidates": 27 * len(candidates),
        "k0 candidates": 27 * (len(crossings) + len(extra)),
        "k0 off-crossing block triples": extra,
    }


def check_height_four(data, logs):
    positive = logs["log_h4_k0.txt"]
    control = logs["log_h4_none.txt"]
    for field in ("height", "crossings", "unit sizes", "unfiltered pool"):
        assert control[field] == positive[field]
    assert "output" not in control and not control["rows"]
    assert [u["unit"] for u in control["pending unit records"]] == [0, 1]
    assert all(u["done"] for u in control["pending unit records"])
    assert not list(OUT.glob("h4_*_none_*.json"))
    assert (OUT / "h4.nohup").stat().st_size == 0
    launcher = (OUT / "run_h4.sh").read_text()
    limit = int(re.search(r"timeout (\d+)", launcher)[1])
    assert data["argv"][1] in launcher and "none 20 1 62" in launcher and "k0 20 1 61" in launcher
    bound_units = positive["rows"][0]["units"]
    control_units = control["pending unit records"]
    return {
        "input crossing count": positive["crossings"],
        "unit sizes": positive["unit sizes"],
        "bound": {
            "output": positive["output"], "growth seconds": positive["rows"][0]["seconds"],
            "through output write seconds": positive["total seconds"],
            "failed unit seconds": round(bound_units[-1]["seconds"] - bound_units[-2]["seconds"], 1),
            "finished units": sum(u["done"] for u in bound_units),
            "units not reached": len(positive["unit sizes"]) - len(bound_units),
            "attempt frequencies among reached units": summarize_units(bound_units),
            "units": bound_units,
        },
        "no check": {
            "configured timeout seconds": limit, "rows with recorded outcomes": len(control["rows"]),
            "unit completion records": control_units, "completed attempts recorded": sum(u["attempts"] for u in control_units),
            "last unit completion seconds": control_units[-1]["seconds"],
            "later units without a record": len(control["unit sizes"]) - len(control_units),
            "censored": True, "terminal time recorded": False,
        },
    }


def previous_counts():
    later = [row for path in sorted(PREVIOUS.glob("h3_*.json")) for row in read_json(path)["rows"]]
    fixed_founder = read_json(PREVIOUS / "grow_any_all_k0_c1_qu_f_r_410.json")["rows"]
    isolated_pair = read_json(PREVIOUS / "grow_pair_all_k0_c1_qu_f_r_400.json")["rows"]
    return {
        "fixed-founder k0 height 2 finishes": fraction(sum(r["stop"] == "finished" for r in fixed_founder), len(fixed_founder)),
        "isolated pair binds both height-2 crossings": fraction(
            sum(r["grown"]["crossings bound"] == 2 for r in isolated_pair), len(isolated_pair)
        ),
        "height 3 finishes": fraction(sum(r["stop"] == "finished" for r in later), len(later)),
        "height 3 stop reasons": dict(Counter(r["stop"] for r in later)),
    }


def duplicate_records(batches, field):
    groups = defaultdict(list)
    for name, data in batches.items():
        for row in data["rows"]:
            if row.get(field):
                key = (int(data["argv"][0]), tuple(sorted(tuple(knot) for knot in row[field])))
                groups[key].append(f"{name}#{row['run']}")
    return [names for names in groups.values() if len(names) > 1]


def rate_diagnostics(batched):
    pair = {int(data["argv"][-1]): data for data in batched if data["argv"][3] == "pair"}
    treated = [pair[s] for s in (21, 30, 31, 32, 52)]
    check = [pair[s] for s in (40, 41, 42)]
    large_unit = [(data, u) for data in treated for row in data["rows"] for u in row["units"] if u["crossings"] >= 8]
    sizes = summarize(treated)["attempt frequencies by unit size"]
    pooled_sizes = {}
    for label, allowed in {"1": [1], "2–3": [2, 3], "4–7": [4, 5, 6, 7], "8–9": [8, 9]}.items():
        selected = [sizes[k] for k in allowed if k in sizes]
        pooled_sizes[label] = fraction(
            sum(group["numerator"] for group in selected), sum(group["denominator"] for group in selected)
        ) | {"units reached": sum(group["units reached"] for group in selected)}
    by_parent = defaultdict(list)
    for data, unit in large_unit:
        key = f"{Path(data['argv'][1]).name}#{data['argv'][2]} unit {unit['unit']}"
        by_parent[key].append(unit)
    p_single = pooled_sizes["1"]["fraction"]
    failed_unit = pair[50]["rows"][0]["units"][-1]["unit"]
    return {
        "pooled frequencies": pooled_sizes,
        "large unit frequencies by parent and unit": {name: summarize_units(units) for name, units in by_parent.items()},
        "all k0 treated parents and seeds": summarize(treated)["finished"],
        "same first three parents, with additional pilot": summarize(treated[:-1])["finished"],
        "same first three parents, balanced k0 batches": summarize([pair[s] for s in (30, 31, 32)])["finished"],
        "same first three parents, no check": summarize(check)["finished"],
        "same first parent, k0 balanced batch": summarize([pair[30]])["finished"],
        "same first parent, full check": summarize([pair[50]])["finished"],
        "attempts at failed full-check unit in the same parent": {
            "unit index": failed_unit,
            "full check": [r["units"][failed_unit]["attempts"] for r in pair[50]["rows"]],
            "k0 balanced batch": [r["units"][failed_unit]["attempts"] for r in pair[30]["rows"]],
            "k0 additional pilot": pair[21]["rows"][0]["units"][failed_unit]["attempts"],
        },
        "no-check final units and retained off-crossing knots": [
            {
                "parent index": int(data["argv"][2]), "run": row["run"],
                "failed unit crossings": row["units"][-1]["crossings"],
                "last discarded attempt knots": row["units"][-1]["knots"],
                "retained off-crossing knots": row["grown"]["off the crossings"],
            }
            for data in check for row in data["rows"]
        ],
        "singleton-product hypothetical probabilities": {k: p_single ** k for k in (8, 9, 14)},
        "hypothetical failure with twenty independent attempts": {
            "reuse pooled size eight or nine rate": (1 - pooled_sizes["8–9"]["fraction"]) ** 20,
            "extend singleton product to size fourteen": (1 - p_single ** 14) ** 20,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="Check one complete batch and log without writing counts.")
    args = parser.parse_args()
    paths = sorted(OUT.glob("h[234]_*.json"))
    log_paths = sorted(OUT.glob("log_h[234]_*.txt"))
    if args.smoke:
        log = parse_log(OUT / "log_h4_k0.txt")
        batch = audit_batch(OUT / log["output"])
        compare_log(log, batch)
        smoke_pool = count_static_pool(batch["layers"]["3"], 4, "pair")
        assert smoke_pool["unfiltered candidates"] == log["unfiltered pool"]
        print(f"Height 4 smoke passed: {len(log['rows'][0]['units'])} unit records and {smoke_pool['k0 candidates']} k0 candidates.")
        return

    batches = {path.name: audit_batch(path) for path in paths}
    assert len({tuple(data["argv"]) for data in batches.values()}) == len(batches)
    assert len({int(data["argv"][-1]) for data in batches.values()}) == len(batches)
    logs = {path.name: parse_log(path) for path in log_paths}
    logs_by_batch = {log["output"]: log for log in logs.values() if "output" in log}
    assert len(logs_by_batch) == sum("output" in log for log in logs.values())
    for name, log in logs_by_batch.items():
        compare_log(log, batches[name])

    grouped = defaultdict(list)
    pools = {}
    per_batch = {}
    strict_names = set()
    for name, data in batches.items():
        height, source, ancestor, mode, order, check, cap, count, seed = data["argv"]
        grouped["h" + height + "_" + "_".join((mode, order, check, cap))].append(data)
        upper = data["layers"][str(int(height) - 1)]
        key = f"h{height} {source}#{ancestor} {mode}"
        if key not in pools:
            pools[key] = count_static_pool(upper, int(height), mode)
        log = logs_by_batch.get(name)
        if log:
            assert log["unfiltered pool"] == pools[key]["unfiltered candidates"]
        per_batch[name] = {
            "seed": int(seed), "completed log": log is not None,
            "finished": fraction(sum(row["finished"] for row in data["rows"]), int(count)),
            "growth seconds range": bounds(row["seconds"] for row in data["rows"]),
            "setup seconds": log["setup seconds"] if log else None,
            "through output write seconds": log["total seconds"] if log else None,
        }
        if height == "2":
            strict_names.update(f"{name}#{r['run']}" for r in data["rows"] if r.get("thinned", {}).get("strict"))

    class_report = read_json(OUT / "iso_h2.json")
    joint_classes = read_json(OUT / "iso_with_check_above.json")
    earlier_classes = read_json(PREVIOUS / "iso.json")
    assert class_report["layers"] == len(strict_names)
    assert {Path(name).name for group in class_report["classes"] for name in group} == strict_names
    joint_labels = {name for group in joint_classes["classes"] for name in group}
    assert {name.removeprefix("PG:") for name in joint_labels if name.startswith("PG:")} == strict_names
    assert {name.removeprefix("CA:") for name in joint_labels if name.startswith("CA:")} == {
        name.replace("#", ".json#") for group in earlier_classes["classes"] for name in group
    }
    result = {
        "method": "Independent recount of stored JSON and text unit logs, with SAT checks for the static k0 filter. No new growth.",
        "coverage": {
            "batch JSON files": len(batches), "completed batch logs checked": len(logs_by_batch),
            "censored batch logs checked": len(logs) - len(logs_by_batch),
            "batch JSON files without text logs": sorted(set(batches) - set(logs_by_batch)),
            "layer JSON rows": sum(len(data["rows"]) for data in batches.values()),
            "unit JSON rows": sum(len(row["units"]) for data in batches.values() for row in data["rows"]),
            "duplicate nonempty grown endpoint lists": duplicate_records(batches, "knots list"),
            "duplicate positive thinned endpoint lists": duplicate_records(batches, "thinned list"),
        },
        "arms": {name: summarize(data) for name, data in sorted(grouped.items())},
        "batches": per_batch,
        "pools": pools,
        "height 3 matched-parent and size counts": rate_diagnostics([d for d in batches.values() if d["argv"][0] == "3"]),
        "height 4": check_height_four(batches[logs["log_h4_k0.txt"]["output"]], logs),
        "height 2 strict class inventory reconciliation": {
            "strict thinnings": len(strict_names), "class count": len(class_report["classes"]),
            "joint reported layers": joint_classes["layers"], "joint reported classes": len(joint_classes["classes"]),
            "reported class sizes": dict(Counter(map(len, joint_classes["classes"]))),
            "joint class member prefixes": dict(Counter(
                name.split(":")[0] for group in joint_classes["classes"] for name in group
            )),
            "scope": "This recount checks class membership labels and counts. It does not classify up to relabelling.",
        },
        "previous study counts for comparison": previous_counts(),
        "limitations": [
            "Attempt frequencies count only reached units. Whole-stage histories, order and different upper layers vary their conditions.",
            "The height-4 no-check log has no terminal result or timestamps after the second unit completion.",
            "No raw record measures the reported thinning-pass cost at height 4.",
            "The height-4 extrapolations illustrate model assumptions only. No 14-crossing unit was attempted at height 3.",
        ],
    }
    (HERE / "rates.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(f"Checked {len(batches)} JSON batches, {len(logs)} logs, and {len(pools)} pools.")


if __name__ == "__main__":
    main()
