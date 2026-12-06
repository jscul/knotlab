"""Check the cubic balance witnesses directly on the registered written knots."""

import argparse
from collections import Counter
import json
from math import comb
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[3]
STUDY = "SPLITTING-COUNTS-20261206-001"
BANK, = (ROOT / "experiments" / (STUDY + "C")).glob("*-E001_radial_splitting")
OBSERVED, = (ROOT / "artifacts" / (STUDY + "D")).glob("*/observed/results.jsonl")
sys.path.insert(0, str(BANK))
import patterns


def holder_labels(pattern, depth):
    """Recover the certificate labels from physical sharing in the given order."""
    holders = [[] for _ in pattern.names]
    labels = []
    directions = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    first_children = []
    for holder, row in enumerate(pattern.knots):
        assert all(len(holders[name]) < 2 for name in row)
        parents = [holders[name][0] for name in row if holders[name]]
        assert len(set(parents)) == len(parents) == len(row) - 3
        if holder == 0:
            assert not parents
            label = (0, 0, 0)
        elif parents == [0]:
            label = directions[len(first_children)]
            first_children.append(holder)
        elif len(parents) == 1:
            parent = labels[parents[0]]
            axis, = [i for i, value in enumerate(parent) if value]
            label = tuple(value + (i == axis) for i, value in enumerate(parent))
        else:
            assert 2 <= len(parents) <= 3
            label = tuple(max(column) for column in zip(*(labels[p] for p in parents)))
        labels.append(label)
        for name in row:
            holders[name].append(holder)

    sites = set(labels)
    assert len(first_children) == 3
    assert len(sites) == len(labels) == comb(depth + 3, 3)
    assert all(min(p) >= 0 and sum(p) <= depth for p in sites)
    actual = Counter(tuple(sorted(labels[h] for h in owners)) for owners in holders)
    expected = Counter()
    for label in sites:
        for axis in directions:
            other = tuple(a + b for a, b in zip(label, axis))
            if other in sites:
                expected[tuple(sorted((label, other)))] += 1
            else:
                expected[(label,)] += 1
    assert actual == expected, "every shared and loose name must match individually"
    return labels, holders


def remaining_sizes(pattern, removed):
    """Walk the surviving name-to-written-knot incidences, charging each name once."""
    owners = [[] for _ in pattern.names]
    surviving = []
    for h, row in enumerate(pattern.knots):
        live = [name for name in row if name not in removed]
        surviving.append(live)
        for name in live:
            owners[name].append(h)
    unseen = set(range(pattern.n)) - removed
    unused_rows = set(range(pattern.m))
    sizes = []
    while unseen:
        pending = [unseen.pop()]
        for current in pending:
            for h in owners[current]:
                if h in unused_rows:
                    unused_rows.remove(h)
                    for neighbor in surviving[h]:
                        if neighbor in unseen:
                            unseen.remove(neighbor)
                            pending.append(neighbor)
        sizes.append(len(pending))
    return sorted(sizes, reverse=True)


def certificate(depth, observed):
    pattern, = patterns.load_patterns([f"cubic_{depth}"])
    assert pattern.incidence_sha256 == observed["source_incidence_sha256"]
    assert pattern.incidence_sha256 == observed["observed"]["incidence_sha256"]
    labels, holders = holder_labels(pattern, depth)
    cut_at = {12: 4, 28: 9}[depth]
    selected = {i for i, p in enumerate(labels) if p[0] >= cut_at}
    removed = {name for name, owners in enumerate(holders)
               if len({h in selected for h in owners}) == 2}
    side = 3 * comb(depth - cut_at + 3, 3)
    assert len(removed) == comb(depth - cut_at + 2, 2)
    sizes = remaining_sizes(pattern, removed)
    assert sizes == sorted((side, pattern.n - side - len(removed)), reverse=True)
    assert max(sizes) <= 2 * pattern.n // 3
    return {
        "rounds": depth,
        "incidence_sha256": pattern.incidence_sha256,
        "written_knots_by_arity": dict(sorted(Counter(map(len, pattern.knots)).items())),
        "names": pattern.n,
        "cap": 2 * pattern.n // 3,
        "first_label_at_least": cut_at,
        "upper": len(removed),
        "remaining_component_sizes": sizes,
        "deleted_physical_names": sorted(pattern.names[name] for name in removed),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rounds", type=int, nargs="*", metavar="ROUNDS",
                        help="12, 28 or both (the default)")
    args = parser.parse_args()
    depths = args.rounds or [12, 28]
    if any(depth not in (12, 28) for depth in depths):
        parser.error("the registered rounds are 12 and 28")
    observed = {}
    for line in OBSERVED.read_text().splitlines():
        row = json.loads(line)
        if row["case"] in {"cubic_12", "cubic_28"}:
            assert row["status"] == "ok"
            observed[row["case"]] = row["result"]
    print(json.dumps([certificate(t, observed[f"cubic_{t}"]) for t in depths], indent=2))
