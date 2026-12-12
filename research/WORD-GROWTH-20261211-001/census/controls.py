#!/usr/bin/env python3
"""Chronological inheritance and literal controls for the missing-word census."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

from census import (VARIANTS, Record, choices, complete_readings, elements,
                    hidden_component_readings, literal_history, literal_readings)


@lru_cache(maxsize=100_000)
def stage(variant, size, links):
    arity, every, deletion = VARIANTS[variant]
    record = Record(size, links, arity)
    readings = complete_readings(record) if deletion else hidden_component_readings(record)
    meetings, unary = choices(record, readings, every)
    moves = sorted(meetings | {(owner,) for owner in unary})
    return record, moves


def inherited_extensions(colors, move, new_owner):
    incoming = [(colors >> owner) & 1 for owner in move]
    if len(move) == 1:
        return (colors | ((1 - incoming[0]) << new_owner),)
    if incoming[0] == incoming[1]:
        return ()
    return colors, colors | (1 << new_owner)


def inheritance(variant, max_size):
    """Enumerate chronological owner sequences without collapsing isomorphic records."""
    arity = VARIANTS[variant][0]
    histories = [((), (), (0,))]
    levels = []
    examples = {}
    for size in range(1, max_size + 1):
        stats = Counter()
        later = []
        for path, links, inherited in histories:
            record, moves = stage(variant, size, links)
            current = complete_readings(record)
            stats["chronological_histories"] += 1
            stats["without_inherited_binding"] += not inherited
            stats["with_direct_binding"] += bool(current)
            if inherited and not any(all(inherited_extensions(colors, move, size) for move in moves)
                                     for colors in inherited):
                stats["no_current_reading_supports_every_offered_move"] += 1
                if "no_current_reading_supports_every_offered_move" not in examples:
                    example = literal_history(path, arity)
                    example["legal_owner_moves"] = moves
                    example["inherited_owner_words"] = [owner_word(colors, size) for colors in inherited]
                    examples["no_current_reading_supports_every_offered_move"] = example
            if not inherited and "without_inherited_binding" not in examples:
                examples["without_inherited_binding"] = literal_history(path, arity)
            if size == max_size:
                continue
            for move in moves:
                extensions = tuple(sorted({extension for colors in inherited
                                           for extension in inherited_extensions(colors, move, size)}))
                child_links = links + tuple((owner, size) for owner in move)
                later.append((path + (move,), child_links, extensions))
        levels.append({"knots": size, **dict(sorted(stats.items()))})
        histories = later
    return {"levels": levels, "first_examples": examples}


def owner_word(colors, size):
    return "".join(str((colors >> owner) & 1) for owner in range(size))


def named_record(knots):
    by_name = defaultdict(list)
    for owner, names in enumerate(knots):
        for name in names:
            by_name[name].append(owner)
    shared_names = sorted(name for name, owners in by_name.items() if len(owners) == 2)
    links = tuple(tuple(by_name[name]) for name in shared_names)
    record = Record(len(knots), links, len(knots[0]))
    names = shared_names + [name for knot in knots for name in sorted(knot) if len(by_name[name]) == 1]
    return record, names


def literal_summary(knots):
    record, literal_names = named_record(knots)
    complete, all_readings = literal_readings(record)
    assert complete == complete_readings(record)
    assert all_readings == hidden_component_readings(record)
    summaries = {}
    for label, readings in [("with_deletion", complete), ("without_deletion", all_readings)]:
        entries = []
        for measured, words in sorted(readings.items()):
            order = sorted(elements(measured), key=literal_names.__getitem__)
            entries.append({"names": [literal_names[name] for name in order],
                            "missing_words": sorted("".join(str((word >> name) & 1) for name in order)
                                                    for word in words)})
        each, _ = choices(record, readings, True)
        some, _ = choices(record, readings, False)
        summaries[label] = {"readings": entries, "every_pairs": sorted(each), "some_pairs": sorted(some)}
    return {"physical_knots": knots,
            "available_by_owner": [[literal_names[name] for name in names] for names in record.available],
            **summaries}


def reading_key(reading):
    return tuple(reading["names"]), tuple(reading["missing_words"])


def compose_reading(reading, knot, forgotten):
    before, forbidden = reading
    after = tuple(sorted((set(before) | set(knot)) - {forgotten}))
    missing = []
    for word in product("01", repeat=len(after)):
        values = dict(zip(after, word))
        for bit in "01":
            values[forgotten] = bit
            old_word = "".join(values[name] for name in before)
            if old_word not in forbidden and len({values[name] for name in knot}) > 1:
                break
        else:
            missing.append("".join(word))
    return after, tuple(missing)


def literal_composition(prefixes):
    inherited = {reading_key(reading) for reading in prefixes[0]["with_deletion"]["readings"]}
    transcripts = [{"knots": 1, "inherited_readings": len(inherited)}]
    for before, after in zip(prefixes, prefixes[1:]):
        new_knot = after["physical_knots"][-1]
        previous_names = {name for knot in before["physical_knots"] for name in knot}
        inputs = sorted(set(new_knot) & previous_names)
        by_name = {name: owner for owner, names in enumerate(before["available_by_owner"]) for name in names}
        owners = sorted(by_name[name] for name in inputs)
        offered = before["with_deletion"]["some_pairs"]
        if len(owners) == 1:
            assert not any(owners[0] in pair for pair in offered)
        else:
            assert owners in [list(pair) for pair in offered]
        eligible = set()
        for reading in inherited:
            names, missing = reading
            if len(inputs) == 2:
                first, second = (names.index(name) for name in inputs)
                if any(word[first] == word[second] for word in missing):
                    continue
            eligible.add(reading)
        physical = {reading_key(reading) for reading in after["with_deletion"]["readings"]}
        continued = {compose_reading(reading, new_knot, forgotten)
                     for reading in eligible for forgotten in inputs}
        inherited = continued & physical
        transcripts.append({"knots": len(after["physical_knots"]), "actual_inputs": inputs,
                            "physical_readings": len(physical), "previous_supporting_readings": len(eligible),
                            "inherited_readings": len(inherited)})
    return transcripts


def physical_controls():
    cyclic = literal_history(((0,), (0, 1), (0, 2), (1, 2), (0, 3)), 4)["physical_knots"]
    refusal = literal_history(((0,), (0, 1), (0, 1), (0, 2)), 4)["physical_knots"]
    triple = literal_history(((0,), (0, 1), (0, 1), (2, 3), (4,), (5,), (5, 6), (6, 7)), 3)["physical_knots"]
    four = literal_history(((0,), (0, 1), (0,)), 4)["physical_knots"]
    chain = literal_history(((0,), (1,), (2,)), 4)["physical_knots"]
    parallel = [[0, 1, 6, 7], [0, 2, 8, 9], [1, 3, 4, 5], [2, 3, 4, 5]]
    simple = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 4, 8, 9],
              [1, 5, 8, 10], [2, 6, 10, 11], [3, 7, 9, 12]]
    cyclic_prefixes = [literal_summary(cyclic[:size]) for size in range(1, len(cyclic) + 1)]
    triple_prefixes = [literal_summary(triple[:size]) for size in range(1, len(triple) + 1)]
    cyclic_composition = literal_composition(cyclic_prefixes)
    return {
        "cyclic_some_four_prefixes": cyclic_prefixes[:-1],
        "cyclic_some_four_literal_composition": cyclic_composition[:-1],
        "cyclic_some_four_one_larger": {"record": cyclic_prefixes[-1], "composition": cyclic_composition[-1]},
        "some_four_counterexample_to_different_makers": literal_summary(refusal),
        "some_three_prefixes": triple_prefixes,
        "some_three_literal_composition": literal_composition(triple_prefixes),
        "every_four_physical_omission": {
            "tested_literal_name_pairs": {"offered_before": [3, 9], "refused_before": [3, 7]},
            "before": literal_summary(four),
            "deleted_knots": [four[1]],
            "after": literal_summary(four[:1] + four[2:]),
        },
        "arbitrary_four_counterexample_to_local_decision": literal_summary(chain),
        "arbitrary_four_omission_adds_offer": literal_summary(parallel),
        "arbitrary_four_omission_removes_offer": literal_summary(simple),
    }


def knotlab_projection(knots, names, omitted=None):
    clauses = []
    for index, knot in enumerate(knots):
        if index != omitted:
            clauses.append(" ".join(f"v{name}" for name in knot))
            clauses.append(" ".join(f"~v{name}" for name in knot))
    visible = [f"v{name}" for name in names]
    hidden = sorted({name for knot in knots for name in knot} - set(names))
    command = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "; ".join(clauses),
               "--loops", *visible[:-1], "--contact", visible[-1], "--witnesses",
               *(f"v{name}" for name in hidden), "--json"]
    checked = subprocess.run(command, capture_output=True, text=True, check=True)
    return json.loads(checked.stdout)


def canonical_checks(controls):
    settings = [("first_cyclic_some_four", control)
                for control in controls["cyclic_some_four_prefixes"]]
    settings += [("some_three_larger_control", controls["some_three_prefixes"][-1])]
    settings += [("first_cyclic_some_four_one_larger", controls["cyclic_some_four_one_larger"]["record"])]
    settings += [(f"physical_omission_{name}", controls["every_four_physical_omission"][name])
                 for name in ("before", "after")]
    settings += [(name, controls[name]) for name in ("arbitrary_four_counterexample_to_local_decision",
                                                    "arbitrary_four_omission_adds_offer",
                                                    "arbitrary_four_omission_removes_offer")]
    results = []
    for label, control in settings:
        knots = control["physical_knots"]
        full = {reading_key(reading) for reading in control["with_deletion"]["readings"]}
        all_readings = {reading_key(reading) for reading in control["without_deletion"]["readings"]}
        selected = [min(full)] if full else []
        if all_readings - full:
            selected.append(min(all_readings - full))
        for names, missing in selected:
            physical = knotlab_projection(knots, names)
            directly_missing = {"".join(word) for word in product("01", repeat=len(names))}
            directly_missing.difference_update(physical["allowed"])
            assert physical["is_knot"] and tuple(sorted(directly_missing)) == missing
            free_after_omission = []
            for omitted in range(len(knots)):
                dropped = knotlab_projection(knots, names, omitted)
                free_after_omission.append(len(dropped["allowed"]) == 1 << len(names))
            assert all(free_after_omission) == ((names, missing) in full)
            results.append({"case": label, "knots": len(knots), "names": names, "missing_words": missing,
                            "passes_K1_K2_K3": True, "free_after_each_physical_omission": free_after_omission})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-size", type=int, default=8)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--counts", type=Path, help="Cross-check chronological counts against the quotient census")
    parser.add_argument("--knotlab", action="store_true", help="Also run the canonical CLI on key controls")
    arguments = parser.parse_args()
    controls = physical_controls()
    result = {"inheritance": {variant: inheritance(variant, arguments.max_size) for variant in VARIANTS},
              "literal_controls": controls}
    if arguments.counts:
        quotient = json.loads(arguments.counts.read_text(encoding="utf-8"))
        for variant in VARIANTS:
            for physical, chronological in zip(quotient[variant]["levels"],
                                                result["inheritance"][variant]["levels"], strict=True):
                assert physical["knots"] == chronological["knots"]
                assert physical["chronological_histories"] == chronological["chronological_histories"]
    if arguments.knotlab:
        result["knotlab"] = canonical_checks(controls)
    arguments.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
