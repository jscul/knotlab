"""Count degree-one distinctions whose entire incident roster is visible in each ten-step source."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import gzip
import json
import struct

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "GROWN-ORDER-20261206-001/language/active_language.json.gz"


def summary():
    with gzip.open(SOURCE, "rt") as f:
        views = json.load(f)["allowed_third_images"]
    distribution = defaultdict(Counter)
    for code in views:
        raw = bytes.fromhex(code)
        n = int.from_bytes(raw[:2], "big")
        rows = list(struct.iter_unpack(">HHH", raw[2:]))
        graph = {v: set() for v in range(n)}
        counts = Counter(v for row in rows for v in row)
        for row in rows:
            for left, right in combinations(row, 2):
                graph[left].add(right)
                graph[right].add(left)
        reached = {0, 1}
        front = {0, 1}
        for _ in range(9):
            front = set().union(*(graph[v] for v in front)) - reached
            reached |= front
        interior_tips = sum(counts[v] == 1 for v in reached)
        endpoints = tuple(sorted((counts[0], counts[1])))
        distribution[endpoints][interior_tips] += 1
    return {"complete_sources": len(views), "roots_and_visible_tip_counts": [
        {"ends": list(ends), "max_fully_visible_tips": max(counts), "distribution": dict(sorted(counts.items()))}
        for ends, counts in sorted(distribution.items())]}


if __name__ == "__main__":
    print(json.dumps(summary(), indent=2))
