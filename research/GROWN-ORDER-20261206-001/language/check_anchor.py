"""Check geometric phases against the archived label-reading physical oracle."""

import argparse
from collections import Counter
import gzip
from itertools import combinations
import json
from pathlib import Path
import sys

import enumerate_active as generated


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "READ-PAIRS-20261206-001A" / "results" / "sources.json.gz"
sys.path.insert(0, str(HERE.parents[1] / "WEAVE-MEMORY-20261206-001" / "nine_labels"))
import replay as physical
from bootstrap import Incidences

sys.path.insert(0, str(HERE.parents[1] / "READ-PAIRS-20261206-001" / "referee"))
from history import tape


def check(limit):
    with gzip.open(SOURCE, "rt") as f:
        data = json.load(f)
    archive = data["frames"]["uniform"]
    assert 1 <= limit <= len(archive)
    coordinates = {physical.ORIGIN: 0, physical.EAST: 1, physical.DIAGONAL: 2}
    written_pairs = set(map(frozenset, combinations(coordinates, 2)))
    rows = [(0, 1, 2)]
    counts = Counter()
    exported = {"launch": 0, "finish": 0}
    phases_by_mask = {}
    for target in physical.reference_cells(9):
        corners = [physical.add(target, shift) for shift in physical.OFFSETS]
        halves = [tuple(corners[k] for k in half) for half in physical.HALVES]
        if target == physical.ORIGIN:
            first = 0
            launches = []
        else:
            first, payer, case = physical.reference_launch(halves, written_pairs)
            launches = [("launch", halves[first], payer)]
            counts[case] += 1
        births = [*launches, ("finish", halves[1 - first], frozenset((corners[0], corners[3])))]
        x, y = target
        priority = generated.rank(x, y)
        mask = bytes(generated.rank(x+i,y+j) < priority for i,j in generated.OFFSETS)
        if mask not in phases_by_mask:
            phases_by_mask[mask] = dict(generated.phases(mask))
        for phase, names, geo_payer in births:
            written = len(rows)
            original = archive[written - 1]
            assert (original["written"], original["names"]) == (written, len(coordinates))
            paid = tuple(sorted(coordinates[v] for v in geo_payer))
            third, = set(names) - geo_payer
            old = coordinates.get(third, generated.FRESH)
            residue = list(physical.mod3(third)) if old == generated.FRESH else None
            oracle_phase = {1: "bootstrap_d", 2: "bootstrap_f"}.get(written, phase)
            recorded = [list(paid), old, oracle_phase, residue]
            assert recorded in original["labelled_offers"]
            if written > 2:
                assert original["labelled_offers"] == [recorded]
            expected = phases_by_mask[mask][phase]
            view = generated.observe(tuple(sorted(rows)), paid, old)
            assert (view.key, view.images) == (expected.key, expected.images)
            exported[phase] += 1
            if written == limit:
                return {
                    "checked_consecutive_physical_oracle_stages": limit,
                    "same_payer_third_phase_fresh_label_and_canonical_action": True,
                    "geometry_phases": exported,
                    "launch_configurations": dict(counts),
                    "source": str(SOURCE.relative_to(HERE.parents[2])),
                }
            if old == generated.FRESH:
                coordinates[third] = len(coordinates)
            row = tuple(sorted(coordinates[v] for v in names))
            assert original["next_reference_write"] == [list(paid), list(row), oracle_phase, residue]
            rows.append(row)
            written_pairs.update(map(frozenset, combinations(names, 2)))
    raise ValueError("requested archive range was not covered")


def check_donors(count):
    with gzip.open(HERE / "donors.json.gz", "rt") as f:
        receipt = json.load(f)
    selected = receipt["donors_in_first_occurrence_order"][:count]
    assert 0 < count == len(selected)
    locations = {}
    rows, _ = tape((0, 1, 2), selected[-1]["written_stage"], locations)
    assert rows == [tuple(row) for row in receipt["reference_written_rows"][:len(rows)]]
    by_location = {position: name for name, position in locations.items()}
    cells = list(physical.reference_cells(12))
    preceding = dict(zip(cells[1:], cells))
    table = physical.head_table()
    for item in selected:
        written = item["written_stage"]
        present = {frozenset(row) for row in rows[:written]}
        stored = {v: physical.mod3(locations[v]) for row in present for v in row}
        stored.update(dict.fromkeys((0, 1, 2), physical.ORIGIN))
        incidences = Incidences(stored, present)
        board = physical.Roster({v: incidences.effective(v) for v in stored}, present)
        target = tuple(item["cell"])
        if item["phase"] == "finish":
            ends = (target, physical.add(target, physical.DIAGONAL))
            (kind, names), = board.halves[frozenset(by_location[p] for p in ends)].items()
            birth = board.finish(kind, names)
        else:
            head = preceding[target]
            ends = (head, physical.add(head, physical.DIAGONAL))
            nearby = board.view(frozenset(by_location[p] for p in ends))
            direction = table[board.labels[by_location[head]], frozenset(nearby)]
            assert physical.add(head, direction) == target
            birth = board.launch(nearby, direction)
        assert birth is not None and birth.phase == item["phase"]
        assert birth.payer == frozenset(item["payer"])
        third, = set(birth.names) - birth.payer
        assert (generated.FRESH if third is None else third) == item["third"]
        row = tuple(sorted(len(stored) if v is None else v for v in birth.names))
        assert list(row) == item["write"] and row == rows[written]
        if third is None:
            assert birth.fresh_label == physical.mod3(locations[len(stored)])
    return {"uniform_rule_donors_checked": count, "first_stage": selected[0]["written_stage"],
            "last_stage": selected[-1]["written_stage"], "same_payer_third_phase_label_and_write": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=578)
    parser.add_argument("--donors", type=int)
    args = parser.parse_args()
    print(json.dumps(check_donors(args.donors) if args.donors else check(args.limit), indent=2))
