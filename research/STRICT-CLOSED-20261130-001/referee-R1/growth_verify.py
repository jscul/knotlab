"""Check selected growth counts using scalar assignments and whole-knot projections."""

import argparse
from itertools import combinations
import json
from pathlib import Path
import resource
from time import perf_counter

from growth_recount import BUILT_START, CENSUS, CLOSING_BIRTH, HERE, next_round, supports_of


def recount(supports):
    names = sorted({distinction for support in supports for distinction in support})
    name_mask = {name: 1 << pos for pos, name in enumerate(names)}
    knot_masks = [sum(name_mask[distinction] for distinction in support) for support in supports]
    classes = [[] for _ in range(len(knot_masks) + 1)]
    for assignment in range(1 << len(names)):
        failed = [i for i, mask in enumerate(knot_masks) if assignment & mask in (0, mask)]
        if not failed:
            classes[0].append(assignment)
        elif len(failed) == 1:
            classes[1 + failed[0]].append(assignment)
    allowed, *deleted = classes
    strict = [
        sum(name_mask[distinction] for distinction in block)
        for block in combinations(names, 3) if all(len(set(block).intersection(support)) <= 1 for support in supports)
    ]
    mat = [[(assignment & block).bit_count() >= 2 for assignment in allowed] for block in strict]
    keep = []
    with_ones_early = []
    for block, readings in zip(strict, mat, strict=True):
        if not all(fixed_knot_can_disagree(allowed, readings, knot) for knot in knot_masks):
            continue
        keep.append(block)
        with_ones_early.append(readings)
    indices = range(len(keep))
    opportunities, neither_equal = 0, 0
    hits = []
    for i in indices:
        bi = keep[i]
        for j in range(i + 1, len(keep)):
            bj = keep[j]
            if bi & bj:
                continue
            together = [r for r, (a, b) in enumerate(zip(with_ones_early[i], with_ones_early[j], strict=True)) if a and b]
            for k in range(j + 1, len(keep)):
                bk = keep[k]
                if (bi | bj) & bk:
                    continue
                opportunities += 1
                if any(with_ones_early[k][r] for r in together):
                    continue
                image = {4 * a + 2 * b + c for a, b, c in zip(with_ones_early[i], with_ones_early[j], with_ones_early[k], strict=True)}
                assert 0 not in image
                neither_equal += 1
                if image != set(range(1, 7)):
                    continue
                blocks = (bi, bj, bk)
                needs = []
                for fixed_laws, words in enumerate(deleted):
                    if any(len({(word & block).bit_count() >= 2 for block in blocks}) == 1 for word in words):
                        needs.append(fixed_laws)
                hits.append({
                    "blocks": [[name for name in names if block & name_mask[name]] for block in blocks],
                    "laws needed": needs,
                })
    return {
        "allowed assignments": len(allowed), "strict blocks": len(strict),
        "nonconstant and single-knot-unread blocks": len(keep), "eligible disjoint triples": opportunities,
        "without 000 or 111": neither_equal, "strict bound triples": len(hits),
        "with every law needed": sum(len(hit["laws needed"]) == len(supports) for hit in hits), "examples": hits,
    }


def fixed_knot_can_disagree(allowed, readings, knot):
    seen = {}
    for state, output in zip(allowed, readings, strict=True):
        projection = state & knot
        if seen.setdefault(projection, output) != output:
            return True
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--results", type=Path, default=HERE / "growth_recount.json")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    started = perf_counter()
    expected = json.loads(args.results.read_text())
    comparisons = [("supplied six-law closure", BUILT_START + (CLOSING_BIRTH,), expected["built start and supplied closure"]["supplied closure"])]
    archive = json.loads(CENSUS.read_text())
    rows = {row["start"]: row for row in expected["census replay"]["closure rows per law"]["one_fewer"]}
    for index in ((81, 4594) if args.pilot else (61, 81, 1348, 1384, 2043, 2618, 4594)):
        name = f"census {index}"
        row = rows[name]
        supports = supports_of(archive[index])
        for _ in range(row["closed after round"]):
            supports = next_round(supports, "one_fewer").supports
        comparisons.append((name, supports, row))
    results = {}
    for name, supports, row in comparisons:
        counts = recount(supports)
        compare = {key: row[key] for key in counts if key != "examples"}
        compare["examples"] = [{key: example[key] for key in ("blocks", "laws needed")} for example in row["examples"]]
        assert counts == compare, (name, counts, compare)
        results[name] = {"supports": supports, **counts}
    report = {"results": results, "wall seconds": round(perf_counter() - started, 3),
              "peak resident KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    if args.output:
        args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"cases that matched": list(results), "wall seconds": report["wall seconds"],
                      "peak resident KiB": report["peak resident KiB"]}))


if __name__ == "__main__":
    main()
