"""Recount the archive, test the unrestricted outside-giver construction, and locate prior work."""

import itertools
import json
import subprocess
import sys
from collections import Counter
from graphlib import CycleError, TopologicalSorter
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
DATA = STUDY / "out"
PREVIOUS = ROOT / "research/LAY-TWO-20261201-001"


def read(path):
    return json.loads(path.read_text())


def key(row):
    return row["stage"], row["law"], row["mode"], row["floor"], row["census"]


def all_outside(laws):
    """Check the residual conditions on the uniform assignment described in the report."""
    holders = Counter(x for law in laws for x in law)
    # Visible births are all in round 1. Each takes its inputs from three
    # different unnamed outside givers. First and second holders are outside.
    rounds = [1] * len(laws)
    assert rounds and len(set(rounds)) == 1
    first_out = second_out = set(holders)
    for law in laws:
        assert len(law) == len(set(law)) == 3
        for x in law:
            assert x in first_out and x in second_out
        first = second = rule_takes = visible_parents = 0
        given_from_outside = len(law)
        inputs = second + given_from_outside + rule_takes
        assert given_from_outside >= 2 and visible_parents == 0
        assert first == max(3 - inputs, 0)
    assert rounds.count(0) == 0
    return {
        "laws": len(laws), "distinctions": len(holders),
        "outside_first_and_second_roles": 2 * len(holders),
        "outside_gifts": 3 * len(laws), "visible_starts": 0,
    }


def get_laws(row):
    # The archived witness gives the incidence of every target law,
    # including occurrences of first, second and subsequent holdings.
    laws = [[] for _ in row["rounds_of"]]
    for incidence in row["roles"]:
        knot, distinction = map(int, incidence.split(":"))
        laws[knot].append(distinction)
    return [sorted(law) for law in laws]


def compare_saved_plans(plans):
    """Compare the four saved starts and gift assignments under cover renamings."""
    covers = ((0, 2, 4), (0, 3, 5), (1, 2, 5), (1, 3, 4))
    pairs = [tuple(i for i, cover in enumerate(covers) if b in cover) for b in range(6)]
    partitions = {kind: {} for kind in ("target", "start_in_target", "givers_in_target")}
    for row in plans:
        laws = get_laws(row)
        start_ids = [i for i, r in enumerate(row["rounds_of"]) if r == 0]
        gifts = [tuple(map(int, entry.split(":"))) for entry in row["given"]]
        images = {kind: set() for kind in partitions}
        for perm in itertools.permutations(range(4)):
            relabel = {}
            for block, pair in enumerate(pairs):
                new_pair = tuple(sorted(perm[i] for i in pair))
                new_block = pairs.index(new_pair)
                relabel[3 * block] = 3 * new_block
                for offset, owner in enumerate(pair, 1):
                    relabel[3 * block + offset] = 3 * new_block + new_pair.index(perm[owner]) + 1
            image = [tuple(sorted(relabel[x] for x in law)) for law in laws]
            target = tuple(sorted(image))
            start = tuple(sorted(image[i] for i in start_ids))
            assignment = tuple(sorted((image[child], relabel[d], image[parent])
                                      for child, d, parent in gifts))
            images["target"].add(target)
            images["start_in_target"].add((target, start))
            images["givers_in_target"].add((target, start, assignment))
        for kind, values in images.items():
            partitions[kind].setdefault(min(values), []).append(row["stage"])
    return {kind: list(classes.values()) for kind, classes in partitions.items()}


def initial_holder_orders(plan):
    """Initial holders coexist. Test whether their auxiliary first/second labels fit the listed order."""
    holders = {}
    for key, role in plan["roles"].items():
        knot, distinction = map(int, key.split(":"))
        if plan["rounds_of"][knot] == 0:
            holders.setdefault(distinction, []).append((role, knot))
    pairs = [[k for _, k in sorted(pair)] for pair in holders.values() if len(pair) == 2]
    precedences = TopologicalSorter()
    for first, second in pairs:
        precedences.add(second, first)
    try:
        tuple(precedences.static_order())
        cycle = []
    except CycleError as problem:
        cycle = problem.args[1]
    return {"doubly_held": len(pairs), "disagree_with_replay_insertion_order": sum(a > b for a, b in pairs),
            "cycle_in_pair_labels": cycle}


def prior(query):
    command = [
        sys.executable, "-B", "scripts/track.py", "objects", query,
        "--until", "2026-12-01", "--exclude", STUDY.name, "--limit", "6", "--json",
    ]
    found = subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True)
    return [row["id"] for row in json.loads(found.stdout)["index"]]


def main():
    archive = read(DATA / "targets2.json")
    log = [json.loads(line) for line in (DATA / "run2.log").read_text().splitlines()]
    predecessor = read(PREVIOUS / "out/targets.json")
    earlier_fixes = Counter()
    for line in (PREVIOUS / "referee-R1/report.md").read_text().splitlines():
        if line.startswith("| "):
            verdict = line.split("|", 2)[1].strip()
            if verdict in {"Block", "Narrowing", "Not a block"}:
                earlier_fixes[verdict] += 1
    start = perf_counter()
    all_outside(get_laws(archive[0]))
    pilot = perf_counter() - start
    plans = [r for r in archive if r["mode"] == "whole" and r["result"] == "sat"]
    start = perf_counter()
    compare_saved_plans(plans[:1])
    plan_pilot = perf_counter() - start
    assert len(archive) == len(log) == len(set(map(key, archive))) == 304
    for row, logged in zip(archive, log, strict=True):
        assert {k: row[k] for k in logged} == logged
    old_results = {(r["stage"], r["mode"], r["floor"], r["census starts"]): r["result"]
                   for r in predecessor}
    one = [r for r in archive if r["law"] == "one"]
    assert len(one) == len(old_results) == 152
    assert all(old_results[r["stage"], r["mode"], r["floor"], r["census"]] == r["result"]
               for r in one)
    short = [r for r in archive if r["law"] == "short"]
    outside = [r for r in short if r["mode"] == "out" and r["result"] == "sat"]
    by_target = {}
    for row in outside:
        construction = all_outside(get_laws(row))
        if row["stage"] in by_target:
            assert construction == by_target[row["stage"]]
        by_target[row["stage"]] = construction
    table = []
    for law, mode, floor, census in itertools.product(
        ("one", "short"), ("out", "whole"), ("FLOOR0", "FLOOR1"), (False, True)
    ):
        rows = [r for r in archive if key(r)[1:] == (law, mode, floor, census)]
        assert len(rows) == len(set(r["stage"] for r in rows)) == 19
        table.append(dict(law=law, mode=mode, floor=floor, census_bounds=census,
                          results=Counter(r["result"] for r in rows)))
    details = []
    for census in (True, False):
        rows = [r for r in outside if r["census"] == census]
        details.append(dict(census_bounds=census,
                            visible_start_counts=Counter(r["start_knots"] for r in rows),
                            min_outside_roles=min(r["outside_roles"] for r in rows),
                            max_outside_roles=max(r["outside_roles"] for r in rows),
                            rows_using_outside_givers=sum(bool(r["given_outside"]) for r in rows)))
    # A contrasting law list: one of the two values occurs at least three
    # times in every word of length five. All ten triples cannot be unequal.
    toy = list(itertools.combinations(range(5), 3))
    allowed = sum(all(len({word[x] for x in law}) == 2 for law in toy)
                  for word in itertools.product(range(2), repeat=5))
    assert allowed == 0
    controls = read(DATA / "controls_true_roles_short.json")
    halves = [r for r in controls if r["mode"] == "whole"]
    assert len(halves) * 2 == len(controls)
    assert all({**a, "mode": "out"} == b for a, b in zip(controls[::2], controls[1::2], strict=True))
    queries = [
        "SHORT-TAKES", "two-layer carrier one take FLOOR0", "two-layer 16 24 27 36 carriers",
        "short member gives shared distinction",
    ]
    start = perf_counter()
    first = prior(queries[0])
    lookup_pilot = perf_counter() - start
    lookup = {queries[0]: first, **{q: prior(q) for q in queries[1:]}}
    out = {
        "log_rows_match": len(log), "predecessor_rows_match": len(one), "settings": table,
        "predecessor_referee_fix_rows": earlier_fixes,
        "witness_totals": Counter(r["result"] for r in archive),
        "stored_outside_witnesses": details, "all_outside_construction": by_target,
        "saved_witness_classes_under_cover_permutations": compare_saved_plans(plans),
        "saved_start_role_orders": {r["stage"]: initial_holder_orders(r) for r in plans},
        "test_on_every_triple_of_five": {**all_outside(toy), "unequal_words_allowed": allowed},
        "control_rows": len(controls), "control_minimum_laws": min(r["laws"] for r in halves),
        "control_maximum_laws": max(r["laws"] for r in halves),
        "controls_large_enough_by_total_knots": {
            floor: {n: sum(r["form"] == floor and r["laws"] >= n for r in halves)
                    for n in (16, 24, 27, 36)} for floor in ("FLOOR0", "FLOOR1")
        },
        "objects_search": lookup,
        "pilot_seconds": {"outside_assignment_one_target": pilot, "one_saved_plan": plan_pilot,
                          "one_objects_query": lookup_pilot},
    }
    (HERE / "record_check.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
