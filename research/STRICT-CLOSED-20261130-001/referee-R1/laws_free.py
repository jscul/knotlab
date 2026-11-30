"""Test the recorded co-knotted-pair proposal and its not-all-equal acceptance rule."""

import argparse
from collections import Counter
from itertools import combinations, permutations
import json
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
ROOT = RESEARCH.parent
ARCHIVE = RESEARCH / "FORBID-EDITS-20261126-001/starts.json"
FREE_RUNS = next(ROOT.glob("artifacts/GROW-COUNT-20261111-001A/*/census.json"))
TARGETS = {
    "stock-take class, three pairs of knots sharing two distinctions": (
        (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)
    ),
    "one pair of knots sharing two distinctions": (
        (0, 1, 2), (0, 1, 3), (2, 4, 5), (3, 6, 7), (4, 6, 8), (5, 7, 8)
    )
}


def mask(places):
    return sum(1 << x for x in places)


def model_table(knots):
    names = sorted(set().union(*map(set, knots)))
    assert names == list(range(9))
    masks = list(map(mask, knots))
    broken = [[] for _ in range(len(knots) + 1)]
    for state in range(1 << len(names)):
        bad = [q for q, group in enumerate(masks) if state & group in (0, group)]
        if len(bad) <= 1:
            broken[bad[0] + 1 if bad else 0].append(state)
    return names, broken


def faithfulness(knots):
    names, (allowed, *_) = model_table(knots)
    restricted = {}
    for arity in range(1, 4):
        restricted[arity] = {}
        for places in combinations(names, arity):
            selector = mask(places)
            seen = {s & selector for s in allowed}
            if len(seen) < 2**arity:
                restricted[arity][places] = len(seen)
    extra = sorted(set(restricted[3]) - set(knots))
    return {
        "allowed": len(allowed), "free singletons": len(names) - len(restricted[1]),
        "free pairs": len(list(combinations(names, 2))) - len(restricted[2]),
        "extra constrained triples": extra,
        "words on imposed triples": [restricted[3].get(k, 8) for k in knots],
        "faithful": (bool(allowed) and not restricted[1] and not restricted[2]
                     and not extra and set(knots) == set(restricted[3]))
    }


def majority(state, block_mask):
    return int((state & block_mask).bit_count() >= 2)


def majority_test(knots, birth_index):
    names, (allowed, *broken) = model_table(knots)
    blocks = [b for b in combinations(names, 3)
              if all(len(set(b) & set(k)) <= 1 for k in knots)]
    hits = []
    for three in combinations(blocks, 3):
        if len(set().union(*(set(b) for b in three))) != 9:
            continue
        block_masks = list(map(mask, three))

        def word(state):
            return sum(majority(state, bm) << (2 - i) for i, bm in enumerate(block_masks))

        words = Counter(word(state) for state in allowed)
        if set(words) != set(range(1, 7)):
            continue
        # For each comparison exhibit ambiguity on at least one fixed local assignment.
        ambiguous = []
        for bm in block_masks:
            for km in map(mask, knots):
                projections = [{s & km for s in allowed if majority(s, bm) == v} for v in (0, 1)]
                ambiguous.append(bool(projections[0] & projections[1]))
        if not all(ambiguous):
            continue
        restored = [{v: sum(word(s) == v for s in states) for v in (0, 7)} for states in broken]
        assert all(all(count > 0 for count in row.values()) for row in restored)
        hits.append({
            "blocks": three, "word histogram": sorted(words.items()),
            "comparisons with one knot passed": sum(ambiguous),
            "equal words restored on dropping each law [000,111]": [list(v.values()) for v in restored],
            "closing proposal essential": all(restored[birth_index].values())
        })
    return hits


def membership(knots, lookup):
    loose = [0] * len(knots)
    holders = {}
    for i, places in enumerate(knots):
        for x in places:
            holders.setdefault(x, []).append(i)
    shared = Counter()
    for h in holders.values():
        if len(h) == 1:
            loose[h[0]] += 1
        else:
            assert len(h) == 2
            shared[tuple(h)] += 1
    # Enumerate renamings of this preparation only. Compare with the actual archive.
    for image in permutations(range(len(knots))):
        counts = tuple(sorted((*sorted((image[u], image[v])), n) for (u, v), n in shared.items()))
        ls = [0] * len(knots)
        for old, new in enumerate(image):
            ls[new] = loose[old]
        key = (len(knots), counts, tuple(ls))
        if key in lookup:
            return {"census entry": lookup[key], "knot renaming to census": image,
                    "loose distinctions": sorted(x for x, h in holders.items() if len(h) == 1)}
    raise AssertionError("Preparation missing from census")


def admitted(knots, birth, lookup):
    before = tuple(k for k in knots if k != birth)
    pair_counts = Counter(pair for k in before for pair in combinations(k, 2))
    selectors = [p for p in combinations(birth, 2) if p in pair_counts]
    before_ok, after_ok = faithfulness(before), faithfulness(knots)
    return {
        "prepared start": before, "added knot": birth, **membership(before, lookup),
        "available old pairs for proposal": selectors, "available old pairs in start": len(pair_counts),
        "faithfulness before": before_ok, "faithfulness after": after_ok,
        "legal free proposal": bool(selectors) and after_ok["faithful"],
        "strict bound triples after proposal": majority_test(knots, knots.index(birth))
    }


def main(pilot):
    rows = json.loads(ARCHIVE.read_text())
    lookup = {(n, tuple(map(tuple, shared)), tuple(loose)): i for i, (n, shared, loose) in enumerate(rows)}
    assert len(lookup) == len(rows) == 7075
    results = {"scope": "The free-growth publication starts with one knot. Census preparations here are a change of its initial condition.", "targets": {}}
    for label, knots in list(TARGETS.items())[:1 if pilot else 2]:
        results["targets"][label] = [admitted(knots, birth, lookup) for birth in knots[:1 if pilot else 6]]

    first_two = [(0, 1, 2), (0, 1, 3)]
    counts = Counter(x for k in first_two for x in k)
    pairs = set(pair for k in first_two for pair in combinations(k, 2))
    pair_thirds = {tuple(sorted((*pair, z))) for pair in pairs for z in range(5) if z not in pair}
    pair_thirds -= set(first_two)
    results["single-founder obstruction"] = {
        "first two knots up to renaming": first_two,
        "co-knotted pairs after two": len(pairs),
        "co-knotted pairs with both distinctions loose": sum(all(counts[x] == 1 for x in p) for p in pairs),
        "possible distinct third proposals including one fresh name": len(pair_thirds),
        "proposals with at most two holders per distinction": sum(all(counts[x] <= 1 for x in k) for k in pair_thirds)
    }
    endpoint_counts = {}
    for row in json.loads(FREE_RUNS.read_text())["runs"]:
        if row["law"] == "NAE":
            endpoint = endpoint_counts.setdefault(row["rule"], Counter())
            holders = Counter(x for k in row["T"] for x in k)
            endpoint["stored endings"] += 1
            if max(holders.values()) > 2:
                endpoint["has a distinction with three or more holders"] += 1
            if all(n == 2 for n in holders.values()):
                endpoint["all used distinctions held twice"] += 1
    results["actual stored not-all-equal endings by proposal rule"] = endpoint_counts
    closed_starts = Counter(n for n, _, loose in rows if sum(loose) == 0)
    results["already closed census starts by knot count"] = dict(sorted(closed_starts.items()))
    results["already closed census starts with 18 read holdings available at three per knot"] = sum(count for n, count in closed_starts.items() if 3 * n >= 18)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    t = perf_counter()
    result = main(args.pilot)
    name = "laws_free_pilot.json" if args.pilot else "laws_free.json"
    result["seconds"] = round(perf_counter() - t, 6)
    (HERE / name).write_text(json.dumps(result, indent=2) + "\n")
    print(name, result["seconds"], [(k, sum(r["legal free proposal"] for r in v)) for k, v in result["targets"].items()])
