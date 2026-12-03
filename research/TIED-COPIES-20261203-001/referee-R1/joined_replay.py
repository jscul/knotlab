"""Replay the saved joining samples and their two height-3 continuations."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

from readings import PATTERNS, Stage, block_triple, gate, grow, split, tensor_stage


OUT = Path(__file__).resolve().parents[1] / "out"
COVER = tuple(PATTERNS["P6"])
PAIRS = tuple((first, second) for first, second in combinations(COVER, 2) if first[:2] == second[:2])
TRIPLES = tuple(product(range(3), range(3, 6), range(6, 9)))
PLAIN_KNOTS = frozenset(tensor_stage(COVER, 2))


def load(path):
    return json.loads(path.read_text())


def joining(knot):
    first, second, _ = block_triple(knot)
    return not any((first, second) == law[:2] for law in COVER)


def differences(replayed, saved, prefix):
    return [
        {"field": f"{prefix}.{name}", "replayed": replayed.get(name), "saved": saved[name]}
        for name in saved
        if name not in replayed or replayed[name] != saved[name]
    ]


def read_parts(knots):
    """Read each first-cover copy and each pair sharing their first two blocks."""
    groups = {}
    for law in COVER:
        indices = [i for i, knot in enumerate(knots) if block_triple(knot) == law]
        groups[f"copy {list(law)}"] = indices
    for first, second in PAIRS:
        groups[f"pair {list(first)} {list(second)}"] = sorted(
            groups[f"copy {list(first)}"] + groups[f"copy {list(second)}"]
        )
    result = {}
    for name, indices in groups.items():
        part = {"knot indices": indices, "projection": split(knots, indices)}
        if name.startswith("copy "):
            part["whole copy"] = len(indices) == len(COVER) and all(knots[i] in PLAIN_KNOTS for i in indices)
        result[name] = part
    return result


def read_stage(knots, height, crossings, *, scan_reading_triples=False):
    start = perf_counter()
    with Stage(knots, height, crossings) as stage:
        reading = stage.read(need_sets=True)
        reading["top allowed words"] = sorted(map(list, stage.triple_relation(0, (0, 1, 2))))
        if scan_reading_triples:
            reading["bound reading triples at layer 1"] = [
                list(triple) for triple in TRIPLES if stage.bound(1, triple)
            ]
    reading["need sets"] = [
        {"layer": layer, "crossing": list(triple), "knot indices": indices}
        for (layer, triple), indices in reading["need sets"].items()
    ]
    reading["groups"] = list(reading["groups"])
    read_seconds = perf_counter() - start
    start = perf_counter()
    reading["faithful"] = gate(knots)
    return reading, {"read": read_seconds, "gate": perf_counter() - start}


def read_height3(knots, how):
    grown = tuple(grow(COVER, knots, how))
    reading, times = read_stage(grown, 3, {1: COVER, 2: knots})
    comparison = {
        "knots": len(grown),
        "strict": reading["strict"],
        "top bound": reading["top bound"],
        "knots needed": reading["knots needed at the top"],
        "faithful": reading["faithful"],
    }
    if reading["top bound"]:
        comparison["groups"] = reading["groups"]
    reading["knot list"] = grown
    return reading, comparison, times


def groups_from_needs(number_of_knots, needs):
    labels = list(range(number_of_knots))
    for indices in needs:
        if indices:
            joined = {labels[i] for i in indices}
            representative = min(joined)
            labels = [representative if label in joined else label for label in labels]
    return sorted(Counter(labels).values())


def need_set_nesting(height2, written):
    parents = {knot: index for index, knot in enumerate(height2["knot list"])}
    child_parents = [parents[block_triple(knot)] for knot in written["knot list"]]
    child_counts = Counter(child_parents)
    old_needs = {tuple(row["crossing"]): row["knot indices"] for row in height2["need sets"]}
    new_needs = written["need sets"]
    groups = {
        name: groups_from_needs(written["knots"], (row["knot indices"] for row in new_needs if row["layer"] in levels))
        for name, levels in (("layer 1 only", {1}), ("layer 2 only", {2}), ("both layers", {1, 2}))
    }
    lower = []
    upper = []
    for row in new_needs:
        crossing = tuple(row["crossing"])
        if row["layer"] == 2:
            parent = parents[crossing]
            expected = tuple(i for i, child_parent in enumerate(child_parents) if child_parent == parent)
            lower.append({
                "parent index": parent,
                "is within its own cover": row["knot indices"] is not None and set(row["knot indices"]) <= set(expected),
                "is its entire cover": tuple(row["knot indices"] or ()) == expected,
            })
        else:
            old = set(old_needs[crossing] or ())
            present = Counter(child_parents[i] for i in (row["knot indices"] or ()))
            outside = sorted(present.keys() - old)
            absent = sorted(old - present.keys())
            partial = sorted(p for p in old & present.keys() if present[p] < child_counts[p])
            upper.append({
                "crossing": crossing,
                "height 2 knot indices needed": sorted(old),
                "height 2 parents represented in height 3 need set": sorted(present),
                "needed children per represented parent": dict(sorted(present.items())),
                "parents absent": absent,
                "parents represented by part of their cover": partial,
                "parents outside height 2 need set": outside,
                "parent membership refines height 2": not outside,
                "is the full expansion of the height 2 need set": not (outside or absent or partial),
            })
    return {
        "height 2 group sizes": height2["groups"],
        "height 3 group sizes by crossing layer": groups,
        "height 3 group count by crossing layer": {name: len(sizes) for name, sizes in groups.items()},
        "both-layer group sizes agree with full reading": groups["both layers"] == written["groups"],
        "upper crossings": upper,
        "lower crossings": lower,
    }


def copying_diagnostics(height2, copied):
    knots = height2["knot list"]
    local_sizes = Counter(map(block_triple, knots))
    retained_plain = Counter(map(block_triple, PLAIN_KNOTS & set(knots)))
    whole_copies = {law for law in COVER if retained_plain[law] == len(COVER)}
    bound = {
        level: {tuple(row["crossing"]) for row in copied["need sets"]
                if row["layer"] == level and row["knot indices"] is not None}
        for level in (1, 2)
    }
    joining_parents = [tuple(knot) for knot in height2["joining knots"]]
    return {
        "joining parents by copied pattern size": dict(sorted(Counter(
            local_sizes[block_triple(knot)] for knot in joining_parents
        ).items())),
        "joining parents with a bound crossing": sorted(set(joining_parents) & bound[2]),
        "bound layer 1 crossings are exactly the whole height 2 copies": bound[1] == whole_copies,
        "bound layer 2 crossings are exactly the knots in those whole copies":
            bound[2] == {knot for knot in knots if block_triple(knot) in whole_copies},
    }


def replay(source, number, record, saved, selected):
    knots = tuple(map(tuple, record["knots list"]))
    if len(set(knots)) != len(knots) or any(triple not in TRIPLES for triple in map(block_triple, knots)):
        raise ValueError(f"Expected distinct knots with one distinction per group in {source} row {number}")
    reading, times2 = read_stage(knots, 2, {1: COVER}, scan_reading_triples=True)
    start = perf_counter()
    parts = read_parts(knots)
    times2["parts"] = perf_counter() - start
    joining_knots = [list(knot) for knot in knots if joining(knot)]
    off_copy = [list(knot) for knot in knots if block_triple(knot) not in COVER]
    reading["joining knots"] = joining_knots
    reading["knots on no copy"] = off_copy
    reading["parts"] = parts
    fields = {
        "knots": len(knots),
        "joining kept": len(joining_knots),
        "strict": reading["strict"],
        "knots needed": reading["knots needed at the top"],
        "faithful": reading["faithful"],
        "groups": reading["groups"],
    }
    mismatches = differences(fields, {name: record[name] for name in fields}, "near")
    matches_selection = bool(joining_knots and reading["strict"] and reading["faithful"] and len(reading["groups"]) == 1)
    if selected != matches_selection:
        mismatches.append({"field": "selection", "replayed": matches_selection, "saved": selected})
    joined_fields = {
        "row": number,
        "knots": len(knots),
        "gate": reading["faithful"],
        "strict": reading["strict"],
        "bound reading triples at layer 1": reading["bound reading triples at layer 1"],
        "knots on no copy": off_copy,
        "splits": {name: result["projection"] for name, result in parts.items()},
    }
    times = {"height 2": times2}
    row = {"source": source, "row": number, "in 16-stage roster": selected, "height 2": reading}
    reading["knot list"] = knots
    for how in ("copy", "write"):
        key = f"height 3, {how}"
        stage, fields, timings = read_height3(knots, how)
        times[key] = timings
        row[key] = stage
        joined_fields[key] = fields
    row["written substitution need-set source"] = need_set_nesting(reading, row["height 3, write"])
    row["copying diagnostics"] = copying_diagnostics(reading, row["height 3, copy"])
    mismatches.extend(differences(
        joined_fields,
        {key: val if not key.startswith("height 3") else {k: v for k, v in val.items() if k != "gate seconds"}
         for key, val in saved.items()},
        "joined",
    ))
    row["disagreements"] = mismatches
    row["seconds"] = times
    return row


def roster():
    near = {}
    selected = set()
    for path in sorted(OUT.glob("near_P6_*.json")):
        record = load(path)
        if record.get("touch", False):
            continue
        near[path.name] = record["rows"]
        for i, row in enumerate(record["rows"]):
            if row["strict"] and row["faithful"] and len(row["groups"]) == 1 and row["joining kept"]:
                selected.add((path.name, i))
    cases = {}
    for path in sorted(OUT.glob("joined_near_P6_*.json")):
        source = path.name.removeprefix("joined_")
        for saved in load(path):
            number = saved["row"]
            key = (source, number)
            if key in cases:
                raise ValueError(f"Duplicate row in joined files: {key}")
            cases[key] = (near[source][number], saved)
    return cases, selected


def summarize(rows):
    samples = [row for row in rows if row["in 16-stage roster"]]
    copies = [part for row in samples for name, part in row["height 2"]["parts"].items() if name.startswith("copy ")]
    pairs = [part for row in samples for name, part in row["height 2"]["parts"].items() if name.startswith("pair ")]

    def counts(field):
        return dict(sorted(Counter(field).items()))

    def unrestricted(part):
        return part["projection"]["T does not reach S"]

    def stage_summary(key):
        observed = [row[key] for row in samples]
        return {
            "strict": sum(s["strict"] for s in observed),
            "faithful": sum(s["faithful"] for s in observed),
            "strict and faithful": sum(s["strict"] and s["faithful"] for s in observed),
            "top bound": sum(s["top bound"] for s in observed),
            "groups of strict faithful stages by group count": counts(
                len(s["groups"]) for s in observed if s["strict"] and s["faithful"]
            ),
        }

    copied_diagnostics = [row["copying diagnostics"] for row in samples]
    joining_sizes = Counter()
    for diagnostic in copied_diagnostics:
        joining_sizes.update(diagnostic["joining parents by copied pattern size"])
    written_diagnostics = [row["written substitution need-set source"] for row in samples]
    upper = [crossing for diagnostic in written_diagnostics for crossing in diagnostic["upper crossings"]]
    lower = [crossing for diagnostic in written_diagnostics for crossing in diagnostic["lower crossings"]]

    return {
        "rows replayed": len(rows),
        "roster rows replayed": len(samples),
        "rows with discrepancies": sum(bool(row["disagreements"]) for row in rows),
        "height 2": {
            **stage_summary("height 2"),
            "binding exactly the first cover at layer 1": sum(
                set(map(tuple, row["height 2"]["bound reading triples at layer 1"])) == set(COVER)
                for row in samples
            ),
            "unrestricted copies per stage": counts(sum(
                unrestricted(part) for name, part in row["height 2"]["parts"].items() if name.startswith("copy ")
            ) for row in samples),
            "whole copies": sum(part["whole copy"] for part in copies),
            "unrestricted copies": sum(map(unrestricted, copies)),
            "unrestricted whole copies": sum(unrestricted(part) and part["whole copy"] for part in copies),
            "unrestricted pairs": sum(map(unrestricted, pairs)),
            "stages with an unrestricted pair": sum(any(
                unrestricted(part) for name, part in row["height 2"]["parts"].items() if name.startswith("pair ")
            ) for row in samples),
            "two-way copy splits": sum(part["projection"]["two-way"] for part in copies),
            "two-way pair splits": sum(part["projection"]["two-way"] for part in pairs),
        },
        "height 3, copy": {
            **stage_summary("height 3, copy"),
            "joining parents by copied pattern size": dict(sorted(joining_sizes.items())),
            "joining parents with a bound crossing": sum(len(d["joining parents with a bound crossing"]) for d in copied_diagnostics),
            "stages where bound layer 1 crossings are exactly the whole height 2 copies": sum(
                d["bound layer 1 crossings are exactly the whole height 2 copies"] for d in copied_diagnostics),
            "stages where bound layer 2 crossings are exactly the knots in those whole copies": sum(
                d["bound layer 2 crossings are exactly the knots in those whole copies"] for d in copied_diagnostics),
        },
        "height 3, write": {
            **stage_summary("height 3, write"),
            "layer 1 crossings": len(upper),
            "layer 1 crossings whose parent membership refines height 2": sum(
                c["parent membership refines height 2"] for c in upper),
            "layer 1 crossings whose need set is the full expansion of height 2": sum(
                c["is the full expansion of the height 2 need set"] for c in upper),
            "layer 1 crossings with a height 2 needed parent absent": sum(bool(c["parents absent"]) for c in upper),
            "layer 1 crossings with a height 2 parent represented by part of its cover": sum(
                bool(c["parents represented by part of their cover"]) for c in upper),
            "layer 2 crossings": len(lower),
            "layer 2 crossings whose need set is their entire cover": sum(c["is its entire cover"] for c in lower),
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, help="replay only this many rows, in saved-file order")
    arguments = parser.parse_args()
    if arguments.limit is not None and arguments.limit < 0:
        parser.error("--limit must be nonnegative")
    start = perf_counter()
    plain_height2 = tensor_stage(COVER, 2)
    plain_height3 = set(tensor_stage(COVER, 3))
    control = {
        how: set(grow(COVER, plain_height2, how)) == plain_height3
        for how in ("copy", "write")
    }
    plain_reading, _ = read_stage(plain_height2, 2, {1: COVER})
    plain_reading["knot list"] = plain_height2
    plain_grown, _, _ = read_height3(plain_height2, "write")
    cases, selected = roster()
    keys = list(cases)[:arguments.limit]
    rows = [replay(source, number, *cases[(source, number)], (source, number) in selected) for source, number in keys]
    output = {
        "selection": {
            "description": "Saved P6 W_near samples with a joining knot, strictness, gate acceptance and one work group",
            "row number origin": 0,
            "selected in source samples": len(selected),
            "saved rows": len(cases),
            "additional saved rows": sorted(set(cases) - selected),
            "source rows missing from joined files": sorted(selected - set(cases)),
            "not run": list(cases)[len(keys):],
        },
        "plain height-3 construction agrees with tensor stage": control,
        "plain height-3 need-set source": need_set_nesting(plain_reading, plain_grown),
        "summary": summarize(rows),
        "seconds": perf_counter() - start,
        "rows": rows,
    }
    print(json.dumps(output, separators=(",", ":")))
    return int(bool(not all(control.values()) or selected - set(cases) or output["summary"]["rows with discrepancies"]))


if __name__ == "__main__":
    raise SystemExit(main())
