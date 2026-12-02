"""Recount the saved repair runs and check the local readings the files allow."""

import argparse
import itertools
import json
import re
from collections import Counter
from functools import cache
from pathlib import Path


OUT = Path(__file__).resolve().parent.parent / "out"
RESEARCH = OUT.parents[1]
COPY = RESEARCH / "COPY-COVER-20261202-001" / "out"
ONE_HELD = RESEARCH / "ONE-HELD-20261202-001" / "out"
REFUSED_STARTS = {"least8", "spare30"}
GROUPS = {"least8": 8, "spare30": 30, "notower": 5, "strict": 2, "founder": 1}
PERMUTATIONS = tuple(itertools.permutations(range(3)))
U6 = ((0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 7), (2, 5, 6), (2, 5, 7))


def load(path):
    return json.loads(path.read_text())


def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def cover(record):
    return tuple(sorted(map(tuple, record)))


def class_key(pattern):
    return json.dumps(pattern)


def saved_first(run):
    return cover((a, 3 + b, 6 + c) for a, b, c in run["first cover laid (slots)"])


@cache
def canonical(pattern):
    slots = [(a, b - 3, c - 6) for a, b, c in pattern]
    return min(
        cover((p[t[g[0]]], 3 + q[t[g[1]]], 6 + s[t[g[2]]]) for t in slots)
        for g, p, q, s in itertools.product(PERMUTATIONS, repeat=4)
    )


def local_masks():
    # Complementation pairs the assignments of all-one and all-zero majorities.
    full = 0
    masks = dict.fromkeys(itertools.product(range(3), range(3, 6), range(6, 9)), 0)
    for bits in range(512):
        if any(((bits >> start) & 7).bit_count() > 1 for start in (0, 3, 6)):
            continue
        full |= 1 << bits
        for triple in masks:
            if sum((bits >> i) & 1 for i in triple) in (0, 3):
                masks[triple] |= 1 << bits
    return full, masks


EQUAL_MAJORITIES, EXCLUSION = local_masks()


@cache
def local_reading(pattern):
    def binds(laws):
        excluded = 0
        for law in laws:
            excluded |= EXCLUSION[law]
        return excluded == EQUAL_MAJORITIES

    bound = binds(pattern)
    return bound, bound and all(not binds(pattern[:i] + pattern[i + 1:]) for i in range(len(pattern)))


def every_crossing(readings):
    return all(c["bound"] == c["crossings"] for c in readings["crossings"])


def check_stage(readings, rounds):
    assert readings["crossings"]
    assert [c["layer"] for c in readings["crossings"]] == list(range(1, len(rounds)))
    for c in readings["crossings"]:
        assert 0 <= c["bound"] <= c["crossings"] == rounds[-1 - c["layer"]]["knots"]
    top_needed = readings["laws needed at the top"]
    assert (top_needed is not None) == readings["top bound"]
    if top_needed is not None:
        assert 0 <= top_needed <= rounds[-1]["knots"]
    assert readings["strict"] == (top_needed == rounds[-1]["knots"] and every_crossing(readings))


def check_rows(rows, arm):
    parent_knots = 1
    for step, row in enumerate(rows, 1):
        census = row["covers laid"]
        assert row["round"] == step
        assert census["covers"] == parent_knots == census["a part of the first cover"] + census["new laws"]
        assert 0 <= census["copied unchanged"] <= parent_knots
        assert 0 <= census["new and least binding"] <= min(census["new laws"], census["least binding (alone)"])
        assert census["a grown strict class"] <= census["least binding (alone)"]
        assert census["least binding (alone)"] + census["not bound (alone)"] <= census["covers"]
        repeated = census["new least binding, copied unchanged"]
        assert 0 <= repeated <= min(census["copied unchanged"], census["read new least binding"], census["new and least binding"])
        assert 0 <= row["laws kept in repair"] <= row["laws offered in repair"]
        assert row["repairs"] <= parent_knots
        if arm == "A":
            assert row["laws kept in repair"] <= row["repairs"]
        if "births" in row:
            assert row["births"] == row["prefixes read"]
            assert row["prefixes faithful"] + row["refused and skipped"] == row["births"]
            assert row["knots"] == parent_knots + row["prefixes faithful"]
        if "new least binding classes" in census:
            classes = census["new least binding classes"]
            assert sum(classes.values()) == census["new and least binding"]
            for key in classes:
                pattern = cover(json.loads(key))
                assert canonical(pattern) == pattern and local_reading(pattern) == (True, True)
        parent_knots = row["knots"]


def census_round(rows):
    totals = Counter()
    classes = Counter()
    for row in rows:
        totals.update({name: count for name, count in row.items()
                       if isinstance(count, int) and name not in {"round", "first refusal"}})
        for name, count in row["covers laid"].items():
            if isinstance(count, dict):
                classes.update(count)
            else:
                totals[name] += count
    totals["changed from what was read"] = totals["covers"] - totals["copied unchanged"]
    totals["new and least and changed from what was read"] = (
        totals["new and least binding"] - totals["new least binding, copied unchanged"]
    )
    totals["bound alone with spare laws"] = totals["covers"] - totals["not bound (alone)"] - totals["least binding (alone)"]
    result = dict(totals)
    if classes:
        result["new least binding classes"] = dict(classes)
    return result


def census_runs(runs):
    readings = [run["readings"] for run in runs]
    last = len(runs[0]["rounds"]) if runs else 0
    return {
        "runs": len(runs),
        "runs with repair triggered": sum(any(r["repairs"] for r in run["rounds"]) for run in runs),
        "runs with a law kept in repair": sum(any(r["laws kept in repair"] for r in run["rounds"]) for run in runs),
        "runs with a new least binding cover": sum(
            any(r["covers laid"]["new and least binding"] for r in run["rounds"]) for run in runs
        ),
        "runs with a grown strict class laid after round 1": sum(
            any(r["covers laid"]["a grown strict class"] for r in run["rounds"][1:]) for run in runs
        ),
        "top bound": sum(rd["top bound"] for rd in readings),
        "every crossing bound": sum(map(every_crossing, readings)),
        "every crossing bound with spare laws at the top": sum(
            every_crossing(rd) and rd["top bound"] and rd["laws needed at the top"] < run["rounds"][-1]["knots"]
            for run, rd in zip(runs, readings)
        ),
        "strict": sum(rd["strict"] for rd in readings),
        "rounds": {step: census_round(run["rounds"][step - 1] for run in runs) for step in range(1, last + 1)},
    }


def compare_summary(archived, runs, stats):
    names = {
        "runs": "runs",
        "runs that repaired": "runs with repair triggered",
        "runs with a new least binding cover": "runs with a new least binding cover",
        "runs with a grown strict class laid after round 1": "runs with a grown strict class laid after round 1",
        "top bound at the last round": "top bound",
        "strict at the last round": "strict",
        "every crossing bound at the last round": "every crossing bound",
    }
    for old, new in names.items():
        assert archived[old] == stats[new], old
    flat = Counter()
    for run in runs:
        for row in run["rounds"]:
            for key, value in row["covers laid"].items():
                flat[f"round {row['round']}: {key}"] += value
    assert archived["census totals"] == dict(flat)


def read_batch(path, starts, grown):
    data = load(path)
    raw_runs = data["runs"]
    assert {run["start"] for run in raw_runs} == set(starts)
    assert len(raw_runs) == len(starts) * data["seeds"]
    assert all(run["arm"] == data["arm"] and len(run["rounds"]) == data["rounds"] == 2 for run in raw_runs)
    for start in starts:
        assert sorted(r["seed"] for r in raw_runs if r["start"] == start) == list(range(1, data["seeds"] + 1))
    runs = []
    for run in raw_runs:
        readings = {k: run[k] for k in ("top bound", "laws needed at the top", "crossings", "strict")}
        check_rows(run["rounds"], run["arm"])
        check_stage(readings, run["rounds"])
        first = saved_first(run)
        bound, least = local_reading(first)
        first_row = run["rounds"][0]
        census = first_row["covers laid"]
        assert len(first) == first_row["knots"]
        assert census["least binding (alone)"] == least and census["not bound (alone)"] == (not bound)
        assert census["a grown strict class"] == (least and canonical(first) in grown)
        told = starts[run["start"]]
        assert census["new laws"] == bool(set(first) - set(told)), run_key(run)
        assert census["copied unchanged"] == (first == told), run_key(run)
        runs.append({**run, "readings": readings, "group": data["group"]})
    stats = census_runs(runs)
    archived = {**data, "runs": len(runs)}
    compare_summary(archived, runs, stats)
    return runs, stats


def run_key(run):
    return f"{run['start']} {run['arm']} {run['seed']}"


def compare_first_two(batch_run, rows):
    for earlier, later in zip(batch_run["rounds"], rows[:2]):
        for name, count in earlier.items():
            if name == "covers laid":
                assert all(later[name][k] == v for k, v in count.items())
            else:
                assert later[name] == count


def parent_readings(run):
    second, third = (row["covers laid"] for row in run["rounds"][1:])
    laid, copied = (Counter(row["new least binding classes"]) for row in (second, third))
    retained_class_counts = copied & Counter({key: len(json.loads(key)) * n for key, n in laid.items()})
    assert sum(len(json.loads(key)) * n for key, n in laid.items()) == third["read new least binding"]
    # An unchanged copy keeps its class. Equality here fixes each class's unchanged count.
    assert retained_class_counts.total() == third["new least binding, copied unchanged"]
    return [
        {"run": run_key(run), "class": json.loads(key), "parent covers": count, "knots reading": count * len(json.loads(key)),
         "copied unchanged": retained_class_counts[key],
         "births that waited in the whole round": run["rounds"][-1]["births that waited"],
         "refused or skipped in the whole round": run["rounds"][-1]["refused and skipped"]}
        for key, count in laid.items()
    ], copied - retained_class_counts


def copied_novelty_bounds(runs):
    lower = upper = 0
    for run in runs:
        counts = run["rounds"][-1]["covers laid"]
        novel, unchanged = counts["new laws"], counts["copied unchanged"]
        known_novel_unchanged = counts["new least binding, copied unchanged"]
        known_novel_changed = counts["new and least binding"] - known_novel_unchanged
        lower += max(known_novel_changed, novel - unchanged)
        upper += min(novel - known_novel_unchanged, counts["covers"] - unchanged)
    return [lower, upper]


def main(pilot):
    offered = load(COPY / "firstcover_bound_2000.json")
    roster = offered["class table"]
    grown = {
        cover(row["class"])
        for name in ("strict_h3.json", "strict_h3_patterns_5.json")
        for row in load(ONE_HELD / name)["classes"]
        if row["strict at height 3"] and row["one held distinction"]["grown to the whole stage"]
    }
    assert len(grown) == 4 and U6 not in grown
    p6 = cover(((0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)))
    named = {
        "T7": ((0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8)),
        "N7": ((0, 3, 6), (0, 3, 7), (0, 3, 8), (0, 4, 6), (0, 5, 6), (1, 3, 6), (2, 3, 6)),
        "P6-3": cover(set(p6) - {(0, 3, 7)}),
        "K27": tuple(itertools.product(range(3), range(3, 6), range(6, 9))),
        "Q4": cover(((0, 3, 6), (1, 3, 7), (1, 4, 6), (0, 4, 7), (2, 5, 8))),
    }
    groups = {
        group: {f"cls:{row['class index']}": cover(roster[row["class index"]]["class"])
                for row in load(COPY / source)["runs"] if row["first refusal"] and row["first refusal"][0] == 2}
        for group, source in (("least8", "classcopy_strict_r2.json"), ("spare30", "classcopy_control_r2.json"))
    }
    groups.update({"notower": named, "founder": {"founder": ((0, 3, 6),)},
                   "strict": {"P6": p6, "F5": ((0, 3, 6), (0, 4, 7), (0, 5, 8), (1, 3, 7), (2, 4, 6))}})
    assert {g: len(s) for g, s in groups.items()} == GROUPS
    batches = sorted(OUT.glob("batch_*_r2_s10.json"))
    assert len(batches) == 2 * len(groups)
    primary = {}
    stats = {}
    by_start = {}
    comparisons = []
    for path in (batches[-1:] if pilot else batches):
        _, group, arm, _, _ = path.stem.split("_")
        runs, table = read_batch(path, groups[group], grown)
        stats[f"{group} {arm}"] = table
        if group in {"strict", "notower", "founder"}:
            by_start[f"{group} {arm}"] = {start: census_runs([r for r in runs if r["start"] == start]) for start in groups[group]}
        archive_path = OUT / "logs" / f"batch_{group}_{arm}_r2.log"
        compare_summary(load(archive_path), runs, table)
        comparisons.append([path.name, archive_path.name])
        for run in runs:
            key = run_key(run)
            assert key not in primary
            primary[key] = run
    if pilot:
        return {"pilot runs": len(primary), "summary comparisons": comparisons}
    assert len(primary) == 920
    assert all((OUT / "logs" / f"r{step}.done").read_text().strip() == "done" for step in (2, 3))

    smoke, _ = read_batch(OUT / "batch_strict_A_r2_s2.json", groups["strict"], grown)
    assert all(run == primary[run_key(run)] for run in smoke)

    selected = []
    for path in sorted((OUT / "logs").glob("r3_*.log")):
        match = re.fullmatch(r"r3_(.+)_([AB])_s(\d+)\.log", path.name)
        start, arm, seed = match.groups()
        if start.startswith("cls"):
            start = "cls:" + start[3:]
        old = primary[f"{start} {arm} {seed}"]
        first, second, third, tail = lines(path)
        rows = [first, second, third]
        readings = tail["readings of the last round"]
        check_rows(rows, arm)
        check_stage(readings, rows)
        compare_first_two(old, rows)
        selected.append({**old, "rounds": rows, "readings": readings, "file": path.name})
    hits = {key for key, run in primary.items() if run["rounds"][-1]["covers laid"]["new and least binding"]}
    assert {run_key(run) for run in selected} == hits
    refused_runs = [r for r in primary.values() if r["group"] in REFUSED_STARTS]
    assert all(r["rounds"][0]["covers laid"]["copied unchanged"] for r in refused_runs)
    continued = [r for r in selected if r["group"] in REFUSED_STARTS]
    parent_covers = []
    changed = {}
    for run in selected:
        parents, altered_classes = parent_readings(run)
        if run["group"] in REFUSED_STARTS:
            assert all(p["parent covers"] == 1 for p in parents)
            parent_covers.extend(parents)
        if altered_classes:
            last = run["rounds"][-1]
            counts = last["covers laid"]
            changed_covers = counts["covers"] - counts["copied unchanged"]
            changed[run_key(run)] = {
                "altered classes": dict(altered_classes),
                "absent from preceding start-new least list": [
                    key for key in altered_classes if key not in run["rounds"][-2]["covers laid"]["new least binding classes"]
                ],
                "changed covers": changed_covers,
                "repair attempts": last["repairs"],
                "laws kept in repair": last["laws kept in repair"],
                "every changed cover comes from a kept repair by the arm A count": (
                    run["arm"] == "A" and changed_covers == last["laws kept in repair"]
                ),
            }

    first_records = offered["runs"]
    for row in first_records:
        assert local_reading(cover(row["class"])) == (row["bound"], row["strict at height 1"])
    paired = []
    by_seed = {row["seed"]: row for row in first_records}
    for seed in range(1, 11):
        arm_b = primary[f"founder B {seed}"]
        first = saved_first(arm_b)
        w_offer = by_seed[seed]
        w_class = cover(w_offer["class"])
        paired.append({"seed": seed, "arm B laws": len(first), "W_offer laws": w_offer["laws"],
                       "arm B least": local_reading(first)[1], "W_offer least": w_offer["strict at height 1"],
                       "same class": canonical(first) == w_class})

    u6_path = OUT / "logs" / "u6_r3.log"
    *u6_rows, tail = lines(u6_path)
    check_stage(tail["readings"], u6_rows)
    assert local_reading(U6) == (True, True)
    for step, row in enumerate(u6_rows, 1):
        assert row["round"] == step and row["knots"] == len(U6) ** step
        assert row["first refusal"] is None and row["equals R^r under the record"]
        expected_prior = len(U6) ** (step - 1)
        assert row["births"] == row["prefixes read"] == row["prefixes faithful"] == row["knots"] - expected_prior

    r2 = census_runs(refused_runs)
    r3 = census_runs(continued)
    r3_all = census_runs(selected)
    second_round_classes = Counter(class_key(p["class"]) for p in parent_covers)
    for result in changed.values():
        result["absent from pooled round 2 start-new least list"] = [
            key for key in result["altered classes"] if key not in second_round_classes
        ]
    strict_control = primary["P6-3 B 3"]
    altered_first = saved_first(strict_control)
    first_control = {
        "run": run_key(strict_control), "class": canonical(altered_first),
        "first laws added to the told cover": sorted(set(altered_first) - set(named["P6-3"])),
        "told laws absent from the first cover": sorted(set(named["P6-3"]) - set(altered_first)),
        "round 2 stage readings": strict_control["readings"],
    }
    return {
        "round 2 unique runs": len(primary), "round 2 duplicate smoke runs": len(smoke),
        "batch and log summaries matched": comparisons, "round 2 by group and arm": stats,
        "round 2 controls by start": by_start, "round 2 all groups": census_runs(list(primary.values())),
        "round 2 starts refused on round 2 without repair": r2,
        "round 3 all selected continuations": r3_all,
        "round 3 continuations from the starts refused on round 2 without repair": r3,
        "round 3 selected runs": {
            run_key(run): {"source": run["file"], "census": census_runs([run]), "stage readings": run["readings"],
                           "first refusal ranks": [r["first refusal"] for r in run["rounds"]]}
            for run in selected
        },
        "four round 3 altered start-new least covers by run and class": changed,
        "P6 less one law with a strict repaired control": first_control,
        "round 2 start-new least covers in the refusal starts by class": dict(second_round_classes),
        "round 3 parent readings for round 2 start-new least covers in the refusal starts": {
            "parent covers": parent_covers, "unchanged at every reading knot": sum(p["copied unchanged"] == p["knots reading"] for p in parent_covers),
            "reading knots": sum(p["knots reading"] for p in parent_covers),
            "reading knots copying unchanged": sum(p["copied unchanged"] for p in parent_covers),
        },
        "W_offer all trial seeds": {
            "seeds": len(first_records), "bound": sum(r["bound"] for r in first_records),
            "least binding": sum(r["strict at height 1"] for r in first_records), "paired founder seeds 1 through 10": paired,
        },
        "unheld-slot class when told to copying alone": {
            "class": U6, "rounds": u6_rows, "last round readings": tail["readings"],
        },
        "sample rates": {
            "round 2 start-new least among covers with a law absent from the told start": [
                r2["rounds"][2]["new and least binding"], r2["rounds"][2]["new laws"]],
            "round 2 start-new least among covers changed from what was read": [
                r2["rounds"][2]["new and least binding"], r2["rounds"][2]["changed from what was read"]],
            "round 3 changed start-new least among changed covers from the refusal starts (selected)": [
                r3["rounds"][3]["new and least and changed from what was read"], r3["rounds"][3]["changed from what was read"]],
            "round 3 changed start-new least among all changed covers (selected)": [
                r3_all["rounds"][3]["new and least and changed from what was read"], r3_all["rounds"][3]["changed from what was read"]],
            "round 3 bounds on covers both changed and holding a law absent from the told start (selected refusal starts)": (
                copied_novelty_bounds(continued)
            ),
            "round 3 bounds on covers both changed and holding a law absent from the told start (all selected)": (
                copied_novelty_bounds(selected)
            ),
        },
        "limits of the saved fields": [
            "Second-round batch rows contain totals for each run. The individual covers, ordered repairs, exact parent names and separate refusal causes are absent.",
            "Third-round files list classes only for start-new least covers. The census does not name the parent knot or link each repair to an outcome. Arm A can sometimes determine that link by counts because one parent writes each cover and arm A keeps at most one law outside what the parent read.",
            "A changed start-new least cover can in principle inherit its start-new law from a previously altered cover and lose a spare law. The unheld-slot hit needs a replay to identify its path.",
            "The round 3 sample was selected for a round 2 hit. No unconditioned change of rate is available.",
            "Every-crossing counts read the whole stage. Least binding counts read the cover alone. Catalogue membership describes the four recorded classes and leaves out the unheld-slot class.",
            "The told unheld-slot log stores prefix faithfulness and held counts at rounds 1 through 3, with majority readings only at round 3.",
            "A matched numeric batch summary is a recount of its saved fields. The independent local reading tests cover the named first covers, saved third-round class rows and offered first-cover archive.",
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(main(parser.parse_args().pilot), indent=2, sort_keys=True))
