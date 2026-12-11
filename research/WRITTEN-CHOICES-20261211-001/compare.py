"""Cross-check the two calculations and the lengths on actual unordered records."""
from collections import Counter
from itertools import permutations
from pathlib import Path
from runpy import run_path
import argparse
import json

ROOT = Path(__file__).resolve().parent
replay = run_path(str(ROOT / "replay/check.py"))
review = run_path(str(ROOT / "referee/check.py"))
evidence = json.loads((ROOT / "replay/results.json").read_text())
independent = json.loads((ROOT / "referee/results.json").read_text())


def uses(makers, h, x):
    # Look at all makers of the current names together. None if h is absent.
    frontier = {x}
    visited = set()
    d = 0
    while frontier:
        if h in frontier:
            return d
        visited.update(frontier)
        frontier = set().union(*(makers.get(v, ()) for v in frontier)) - visited
        d += 1
    return None


def check_history(hist, pilot):
    core, order = hist["start"], hist["order"]
    trace = review["Trace"](cyclic=core == 5).line(7)
    delayed = order == "delayed"
    rows = review["planned_history"](trace, 32, delayed)
    assert rows == replay["plan_through_32"](trace, delayed)
    # The chronological trace scores the sample and checks offers only.
    # Neither this chronology nor the role labels enter decode().
    available = set(rows[0][:2])
    for i, (u, v, new) in enumerate(rows):
        assert {u, v} <= available and new not in available
        if i:
            scored = review["read_knots"](rows[:i], seed_count=core)
            assert frozenset((u, v)) in scored.pairs
        available.add(new)
        if pilot and i == 150:
            return i, 0

    # X1 and its starting input are already legible at the first marked claim.
    k = rows.index(trace.birth[("H", 3, 0)].knots[0])
    pattern = review["decode"](rows[:k+1])
    first = review["local_uses"](pattern)
    assert len(first) == 1 and first == review["ancestry_uses"](pattern)
    names, origin = review["requirements"](pattern, first)
    assert origin == (trace.name(("H", 2, 0)), trace.name(("B", 1, 5)), trace.name(("A", 1, 5)))
    assert names == {origin[1], origin[2], trace.name(("A", 2, 14))}

    comparisons = 0
    for case in hist["saved_cases"]:
        t, stage = case["T"], case["stage"]
        current = rows[:case["knots"]]
        pattern = review["decode"](current)
        found = review["local_uses"](pattern)
        assert found == review["ancestry_uses"](pattern)
        roots, _ = review["requirements"](pattern, found)
        assert sorted(roots) == case["S"]
        assert sorted(map(list, found)) == case["selected_pairs"]
        if t in (8, 16) and stage in ("before", "pending"):
            check = independent[f"{core}_{order}"][str(t)][stage]
            assert check["knots"] == len(current)
            assert check["recovered_S"] == check["writer_S"] == case["S"]
            assert check["local_uses"] == check["ancestry_uses"] == check["writer_uses"] == case["selected_pairs"]
            assert check["intended_pair"] == case["H_and_X"]
            assert check["writer_doubling_offers"] == ([case["offer"]] if case["offer"] else [])
            assert check["unique_simultaneous_assignment"] and check["renamed_and_shuffled"]
            assert check["missed_uses_when_pending_ignored"] == ([case["H_and_X"]] if stage == "pending" else [])
            comparisons += 1

    lengths = {}
    makers = pattern.makers
    for t, length in [(2, 9), (4, 12), (8, 30), (16, 42), (32, 114)]:
        h = trace.name(("H", t, 0))
        x = trace.name(review["selected"](t)[2])
        assert (h, x) in found
        lengths[t] = uses(makers, h, x)
        assert lengths[t] == length
    loose = set()
    for claim in pattern.claims.values():
        for h, x in permutations(claim.inputs):
            size = uses(makers, h, x)
            if size is not None and size >= 3:
                loose.add((h, x))
    startup = (trace.name(("A", 1, 5)), trace.name(("V", 1, 5)))
    assert uses(makers, *startup) == (3 if core == 5 else None)
    assert (startup in loose) == (core == 5)
    gq = (trace.name(("G0", 4, 20)), trace.name(("Q0", 4, 20)))
    assert uses(makers, *gq) == 2
    assert frozenset(gq) in {c.inputs for c in pattern.claims.values()}
    print(core, order, "shortest making uses", lengths,
          "extras admitting seeds", sorted(loose - found))
    return len(rows) - 1, comparisons


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    pilot = parser.parse_args().pilot
    histories = evidence["histories"][:1] if pilot else evidence["histories"]
    totals = Counter()
    checked = cases = 0
    for history in histories:
        n, m = check_history(history, pilot)
        checked += n
        cases += m
        totals.update(history["counts"])
    print("writes including repetitions", checked, "common cases", cases)
    if not pilot:
        assert cases == 16 and totals["prefixes"] == 1888
        print(totals)
