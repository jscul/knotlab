"""Recount saved search and census rows without importing study code."""

import argparse
from collections import Counter
import json
from math import comb
from pathlib import Path
from random import Random
import re
import subprocess


STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[1]
OUT = STUDY / "out"
CENSUS = (
    ROOT / "artifacts/GROW-COUNT-20261111-001A"
    / "GROW-COUNT-20261111-001A-E001_count_from_growth/census.json"
)


def load(path):
    return json.loads(path.read_bytes())


def load_jsonl(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def limits(values):
    data = list(values)
    return [min(data), max(data)] if data else None


def integer_count(value):
    return len(value) if isinstance(value, list) else value


def stage_record(row, label):
    order = row.get("order")
    stored_size = next(
        (row[key] for key in ("laws grown", "laws after", "kept") if key in row),
        None,
    )
    size = integer_count(stored_size)
    if order:
        assert len(set(order)) == len(order) == size
        assert all(0 <= law < 343 for law in order)
        if isinstance(row.get("kept"), list):
            assert sorted(order) == row["kept"]
    selected_count = row.get("smallest self-forcing set")
    return {
        "source": label,
        "seed": row["seed"],
        "laws": size,
        "has order": bool(order),
        "founder law index": order[0] if order else None,
        "top bound": row.get("top bound", True if order and "mode" in row else None),
        "individually needed at the top": row.get("laws needed at the top"),
        "first crossings": row.get("layer 1 crossings bound", row.get("first crossings bound")),
        "second crossings": row.get("layer 2 crossings bound", row.get("second crossings bound")),
        "held distinctions": row.get("distinctions held"),
        "reported registered prefix checks": row.get("registered gate on sampled prefixes"),
        "reported illegal births": row.get("illegal steps"),
        "stuck": row.get("stuck"),
        "selected self-forcing set size": selected_count,
        "pairs and triples enumerated at the stop within the selected set": {
            size: min(2_000, comb(selected_count, size)) for size in (2, 3)
        } if selected_count is not None else None,
        "largest self-forcing set size": integer_count(row.get("core")),
        "group removal moves": row.get("removal steps"),
    }


def stage_summary(rows):
    return {
        "run count": len(rows),
        "orders found": sum(row["has order"] for row in rows),
        "stuck before backward search": sum(row["stuck"] is True for row in rows),
        "stuck after group removal": sum(
            row["stuck"] is False and not row["has order"] for row in rows
        ),
        "rows": rows,
    }


def search(pilot):
    plain = {}
    endpoint_orders = []
    for mode in ("crossings", "joint"):
        paths = sorted(OUT.glob(f"third3_{mode}_*.json"))
        rows = [(path, load(path)) for path in (paths[:1] if pilot else paths)]
        if not pilot:
            assert [row["seed"] for _, row in rows] == list(range(4))
        plain[mode] = stage_summary([stage_record(row, path.name) for path, row in rows])
        endpoint_orders.extend(row["order"] for _, row in rows if row.get("order"))

    lean = {}
    for count in (35, 40):
        path = OUT / f"lean_{count}.json"
        pools = load(path)
        assert {pool["pool"] for pool in pools} == {"upper", "lower", "both"}
        for pool in pools:
            record = {key: value for key, value in pool.items() if key not in ("seconds", "removal runs")}
            modes = {mode: [] for mode in ("joint", "top")}
            for row in pool["removal runs"]:
                modes[row["mode"]].append(stage_record(row, path.name))
                if row.get("order"):
                    endpoint_orders.append(row["order"])
            eligible = pool["distinctions held"] == 81 and pool["top bound"]
            assert all(len(rows) == (4 if eligible else 0) for rows in modes.values())
            record.update({mode: stage_summary(rows) for mode, rows in modes.items()})
            lean[f"{count} {pool['pool']}"] = record

    preserving = {}
    for suffix, pool_count, pool in (("35", 35, "upper"), ("40", 40, "upper"), ("40_lower", 40, "lower")):
        path = OUT / f"lean_layered_{suffix}.json"
        recorded = load(path)
        rows = recorded["runs"]
        assert [row["seed"] for row in rows] == list(range(8))
        assert recorded["pool laws"] == lean[f"{pool_count} {pool}"]["pool laws"]
        preserving[f"{pool_count} {pool}"] = {
            "crossings preserved": recorded["crossings kept bound"],
            **stage_summary([stage_record(row, path.name) for row in rows]),
        }
        endpoint_orders.extend(row["order"] for row in rows if row.get("order"))

    forward = []
    for path in sorted(OUT.glob("forward_*.json")):
        row = load(path)
        ref = stage_record(row, path.name)
        ref["ordering"] = row["key"]
        assert ref["founder law index"] == Random(row["seed"]).randrange(343)
        forward.append(ref)
        endpoint_orders.append(row["order"])
    forward_summary = {
        "run count": len(forward),
        "runs per ordering": dict(Counter(row["ordering"] for row in forward)),
        "distinct founders": len({row["founder law index"] for row in forward}),
        "laws": limits(row["laws"] for row in forward),
        "held distinctions": limits(row["held distinctions"] for row in forward),
        "first crossings": limits(row["first crossings"] for row in forward),
        "second crossings": limits(row["second crossings"] for row in forward),
        "tops bound": sum(row["top bound"] for row in forward),
        "rows": forward,
    }

    spare_notes = {
        Path(report["file"]).name: report
        for report in load_jsonl(OUT / "why_spare.jsonl")
    }
    keep_notes = {
        Path(report["file"]).name: report
        for report in load_jsonl(OUT / "why_keep.jsonl")
    }
    joint_pruning, crossing_pruning, group_retries = [], [], []
    for path in sorted(OUT.glob("min_*.json")):
        row = load(path)
        record = stage_record(row, path.name)
        record["input"] = row["input"]
        before_name, _, row_number = row["input"].partition(":")
        before = load(STUDY / before_name)
        if row_number:
            before = before["runs"][int(row_number)]
        initial = before.get("kept")
        if not isinstance(initial, list):
            initial = before["order"]
        assert set(row["kept"]) <= set(initial)
        assert len(initial) == row["laws before"]
        record["spare at the top"] = row["laws after"] - row["laws needed at the top"]
        record["distinct laws deleted"] = row["laws before"] - row["laws after"]
        if path.name in spare_notes:
            note = spare_notes[path.name]
            assert record["spare at the top"] == note["spare at the top"] == sum(note["why it stays"].values())
            record["reported reasons"] = note["why it stays"]
        if "laws needed for no kept crossing nor the top" in row:
            record["individually spare for every measured relation"] = row["laws needed for no kept crossing nor the top"]
            if path.name in keep_notes:
                note = keep_notes[path.name]
                assert record["individually spare for every measured relation"] == note["needed for nothing"]
                assert sum(note["why it stays"].values()) == note["needed for nothing"]
                record["reported reasons"] = note["why it stays"]
            if path.name.startswith("min_min_"):
                group_retries.append(record)
            else:
                crossing_pruning.append(record)
        else:
            joint_pruning.append(record)
        if row.get("order"):
            endpoint_orders.append(row["order"])

    verified = {}
    for path in sorted(OUT.glob("verify3_*.json")):
        row = load(path)
        target = load(STUDY / row["file"])
        assert len(target["order"]) == row["laws"]
        assert target["laws needed at the top"] == row["laws needed at the top"]
        verified[Path(row["file"]).name] = {
            key: value for key, value in row.items() if key not in ("file", "seconds")
        }

    return {
        "plain 343-law pool": plain,
        "lean pools by number of laws in the two-layer start and pool role": lean,
        "preserving all crossings of a lean pool": preserving,
        "forward search within the 343-law pool": forward_summary,
        "pruning the successful relaxed joint searches": {
            "run count": len(joint_pruning),
            "laws after pruning": limits(row["laws"] for row in joint_pruning),
            "individually needed at the top": limits(row["individually needed at the top"] for row in joint_pruning),
            "spare at the top": limits(row["spare at the top"] for row in joint_pruning),
            "first crossings preserved across all pruning seeds": limits(int(row["first crossings"].split()[0]) for row in joint_pruning),
            "first crossings preserved at pruning seed zero": limits(
                int(row["first crossings"].split()[0]) for row in joint_pruning if row["seed"] == 0
            ),
            "second crossings preserved": limits(int(row["second crossings"].split()[0]) for row in joint_pruning),
            "rows": joint_pruning,
        },
        "pruning the 40-law upper pool witnesses": {
            "run count": len(crossing_pruning),
            "laws after pruning": limits(row["laws"] for row in crossing_pruning),
            "individually spare for every measured relation": limits(
                row["individually spare for every measured relation"] for row in crossing_pruning
            ),
            "rows": crossing_pruning,
            "separate group retries": group_retries,
        },
        "saved whole-prefix registered gate validations": verified,
        "endpoints with a saved order": len(endpoint_orders),
        "distinct labelled kept sets, including pruning and retries": len({frozenset(order) for order in endpoint_orders}),
    }


def census_paths(ref):
    if ref:
        relative_path = OUT.relative_to(ROOT).as_posix()
        cmd = ["git", "ls-tree", "-r", "--name-only", ref, relative_path]
        return [
            ROOT / path for path in subprocess.check_output(cmd, cwd=ROOT, text=True).splitlines()
            if Path(path).name.startswith("census_rates_") and path.endswith(".json")
        ]
    return sorted(OUT.glob("census_rates_*.json"))


def census(ref, pilot):
    registered = {
        (row["bias"], row["seed"]): row
        for row in load(CENSUS)["runs"]
        if row["rule"] == "free" and row["law"] == "NAE"
    }
    assert len(registered) == 30
    paths = census_paths(ref)
    if pilot:
        paths = paths[:1]
    rows_by_bias = {bias: {} for bias in (0.3, 0.6, 0.9)}
    shards = {}
    incomplete_reads = []
    for path in paths:
        try:
            if ref:
                relative = path.relative_to(ROOT).as_posix()
                rows = json.loads(subprocess.check_output(["git", "show", f"{ref}:{relative}"], cwd=ROOT))
            else:
                rows = load(path)
        except json.JSONDecodeError:
            if ref:
                raise
            incomplete_reads.append(path.name)
            continue
        match = re.fullmatch(r"census_rates_b(0\.[369])_(\d+)\.json", path.name)
        assert match
        bias, first_seed = float(match[1]), int(match[2])
        assert len(rows) <= 6
        assert [row["seed"] for row in rows] == list(range(first_seed, first_seed + len(rows)))
        shards[path.name] = [row["seed"] for row in rows]
        for row in rows:
            seed = row["seed"]
            assert row["bias"] == bias and seed not in rows_by_bias[bias]
            size = row["knots"]
            final = row["final stage"]
            assert len(final) == size == len({tuple(knot) for knot in final})
            assert row["stalled"] == (size < 80)
            saved = registered.get((bias, seed))
            same = sorted(final) == sorted(saved["T"]) if saved else None
            assert same == row["matches census.json"]
            checkpoints = row["rows"]
            assert [check["knots"] for check in checkpoints] == sorted({*range(10, size + 1, 10), size})
            assert checkpoints[-1]["distinctions"] == len({x for knot in final for x in knot})
            for check in checkpoints:
                assert ("screen finished" in check) == (
                    check["distinctions"] >= 27 and check["sign pairs"] > 0
                )
            assert row["one layer"] == any(check["strict bound triples"] for check in checkpoints)
            assert row["free-reading binding on 27+ distinctions"] == any(
                check.get("free-reading binding sets", 0) for check in checkpoints
            )
            rows_by_bias[bias][seed] = {
                "seed": seed,
                "stalled": size < 80,
                "matches archived census endpoint": same,
                "checkpoints": checkpoints,
                "between-checkpoint accepted stages": size - len(checkpoints),
            }

    result = {}
    for bias, records in rows_by_bias.items():
        history = list(records.values())
        checkpoints = [row for run in history for row in run["checkpoints"]]
        first_eligible = [row for row in checkpoints if row["distinctions"] >= 9]
        eligible = [row for row in checkpoints if row["distinctions"] >= 27]
        screened = [row for row in eligible if row["sign pairs"]]
        hits = [row for row in screened if row["free-reading binding sets"] > 0]
        result[str(bias)] = {
            "completed seeds": sorted(records),
            "planned seeds absent from these saved rows": sorted(set(range(30)) - records.keys()),
            "stalled before 80": sum(run["stalled"] for run in history),
            "registered endpoint matches independently compared": sorted(
                run["seed"] for run in history if run["matches archived census endpoint"] is True
            ),
            "registered endpoint mismatches independently compared": sorted(
                run["seed"] for run in history if run["matches archived census endpoint"] is False
            ),
            "runs with a strict triple at any checkpoint": sorted(
                run["seed"] for run in history if any(row["strict bound triples"] for row in run["checkpoints"])
            ),
            "runs reaching 9 held distinctions": sum(
                run["checkpoints"][-1]["distinctions"] >= 9 for run in history
            ),
            "runs reaching 27 held distinctions": sum(
                run["checkpoints"][-1]["distinctions"] >= 27 for run in history
            ),
            "maximum held distinctions": max((row["distinctions"] for row in checkpoints), default=None),
            "checkpoints": len(checkpoints),
            "checkpoints with at least 9 held distinctions": len(first_eligible),
            "accepted stages between checkpoints, including unrecorded founders": sum(
                run["between-checkpoint accepted stages"] for run in history
            ),
            "eligible checkpoints": len(eligible),
            "eligible checkpoints with a sign pair": len(screened),
            "eligible screens with an exhausted budget": sum(not row["screen finished"] for row in screened),
            "eligible checkpoints with at least four compatible triples": sum(
                row["most compatible"] >= 4 for row in screened
            ),
            "eligible checkpoints with at least five compatible triples": sum(
                row["most compatible"] >= 5 for row in screened
            ),
            "runs with an eligible checkpoint with at least four compatible triples": sum(
                any(row.get("most compatible", 0) >= 4 for row in run["checkpoints"])
                for run in history
            ),
            "runs with an eligible checkpoint with at least five compatible triples": sum(
                any(row.get("most compatible", 0) >= 5 for row in run["checkpoints"])
                for run in history
            ),
            "eligible checkpoints where the free-reading screen reports a binding": len(hits),
            "recorded binding sets": sum(row["free-reading binding sets"] for row in hits),
            "saved shards": {name: seeds for name, seeds in shards.items() if name.startswith(f"census_rates_b{bias}_")},
        }
    return {
        "snapshot": ref or "working files",
        "sources that could not be parsed while running": incomplete_reads,
        "biases": result,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="read one plain-pool and one census shard as a timed pilot")
    parser.add_argument("--census-ref", help="read census shards from a fixed Git revision")
    parser.add_argument("--census-only", action="store_true")
    args = parser.parse_args()
    result = {"census": census(args.census_ref, args.pilot)}
    if not args.census_only:
        result["searches"] = search(args.pilot)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
