"""Read the signed count at every closed name directly from the two sets of birth tapes."""

import argparse
from collections import Counter
from gzip import open as open_gzip
from itertools import combinations
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCES = {
    "one_slot_per_write": HERE.parent / "ROUGH-WEAVE-20261206-001A" / "samples",
    "one_slot_per_payer": HERE.parent / (HERE.name + "B") / "samples",
}


def count(rows):
    pairs = Counter()
    knots_at = Counter()
    for row in rows:
        knots_at.update(row)
        pairs.update(combinations(sorted(row), 2))
    assert set(pairs.values()) <= {1, 2}
    open_names = {v for pair, multiplicity in pairs.items() if multiplicity == 1 for v in pair}
    closed = Counter(q for v, q in knots_at.items() if v not in open_names)
    closed_sum = sum((6 - q) * frequency for q, frequency in closed.items())
    open_sum = sum(3 - knots_at[v] for v in open_names)
    assert len(knots_at) - len(pairs) + len(rows) == 1
    assert closed_sum + open_sum == 6
    assert not any(q % 2 for q in closed)
    return {
        "written": len(rows), "names": len(knots_at), "closed": sum(closed.values()),
        "positive_defect": sum(n for q, n in closed.items() if q < 6),
        "zero_defect": closed[6],
        "negative_defect": sum(n for q, n in closed.items() if q > 6),
        "interior_signed_count": closed_sum, "selvage_signed_count": open_sum,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    pilot = parser.parse_args().pilot
    result = {}
    for law, directory in SOURCES.items():
        files = sorted(directory.glob("seed_*.json.gz"))
        assert len(files) == 16
        data = {}
        for tape in files[:1] if pilot else files:
            with open_gzip(tape, "rt") as source:
                rows = json.load(source)["knots"]
            data[tape.name] = count(rows[:4096] if pilot else rows)
        result[law] = data
    if pilot:
        print(json.dumps(result))
    else:
        (HERE / "closed_counts.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
