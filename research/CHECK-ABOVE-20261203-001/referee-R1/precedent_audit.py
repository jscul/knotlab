"""Read the earlier strict 48-knot layer under the present check and stop."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import time

from pysat.solvers import Solver
from control_audit import HERE, OUT, POOL, clause_pair, upper_words, bound


def read_bounds(knots, words):
    """Each selector permits one block to have unequal members."""
    clauses = [c for t in knots for c in clause_pair(t)]
    selectors = range(28, 37)
    for block, sel in enumerate(selectors):
        v = 3 * block + 1
        for w in [v + 1, v + 2]:
            clauses.extend([[-v, w, sel], [v, -w, sel]])
    result = {}
    for k in range(10):
        limit = [[-v for v in selected] for selected in combinations(selectors, k + 1)]
        for word in words:
            if word in result:
                continue
            majority = []
            for block, bit in enumerate(word):
                literals = [(i + 1) * (1 if bit else -1) for i in range(3 * block, 3 * block + 3)]
                majority.extend(combinations(literals, 2))
            with Solver(bootstrap_with=[*clauses, *limit, *majority]) as sat:
                if sat.solve():
                    result[word] = k
        if len(result) == len(words):
            break
    return Counter(result.values())


def read_prefixes(target, pilot):
    held = [(0, 9, 18)]
    assert held[0] in target
    while len(held) < len(target):
        eligible = [t for t in target if t not in held and
                    any(len(set(t) & set(s)) >= 2 for s in held)]
        assert eligible
        held.append(min(eligible))
    rows = []
    for size in (range(1, 3) if pilot else range(1, len(held) + 1)):
        stage = held[:size]
        with Solver(bootstrap_with=[c for t in stage for c in clause_pair(t)]) as sat:
            # All words other than monochromatic triples across the three groups
            # have direct extensions by group constants (see control_audit.py).
            passing = all(sat.solve(assumptions=[-x - 1 for x in t]) for t in POOL if t not in stage)
        rows.append({"size": size, "gate": passing, "bound": bound(stage)})
    assert all(r["gate"] for r in rows)
    return held, rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    pilot = parser.parse_args().pilot
    start = time.perf_counter()
    source = json.loads((OUT / "k2_supplied.json").read_text())["rows"][1]["thinned list"]
    # Within-block renaming puts a held knot at the registered founder.
    exchange = {0: 2, 2: 0, 9: 11, 11: 9}
    target = [tuple(exchange.get(v, v) for v in t) for t in source]
    trace, prefixes = read_prefixes(target, pilot)
    words = upper_words()
    histogram = read_bounds(target, words[:6] if pilot else words)
    result = {"target": "previous strict layer with 48 knots", "least k per upper state": histogram,
              "founder and held-pair order": trace, "prefixes": prefixes,
              "first size binding every crossing": next((r["size"] for r in prefixes if r["bound"] == 6), None)}
    if not pilot:
        assert sum(histogram.values()) == 126 and result["first size binding every crossing"] == 48
        (HERE / "precedent_counts.json").write_text(json.dumps(result, indent=2) + "\n")
    print({"seconds": round(time.perf_counter() - start, 3), "k": histogram,
           "first finish": result["first size binding every crossing"]})


if __name__ == "__main__":
    main()
