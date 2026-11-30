"""Cross-check complete lists, fixed controls, and the two signed-component catalogues."""

import argparse
from itertools import product
import json
from pathlib import Path
import resource
from time import perf_counter

import local_unread as first
import local_unread_verify as second


HERE = Path(__file__).resolve().parent
STOCK = ((0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6))


def get(name):
    return json.loads((HERE / name).read_text())


def same_hits(pilot):
    a = get("local_catalogue.json")["stages"]
    b = get("census_results.json")["stages"]
    if pilot:
        a, b = a[:8], b[:8]
    structural = {(s["start"], s["round"], tuple(map(tuple, h["blocks"])), tuple(f["laws_needed"]))
                  for s in a for f in s["families"] for h in f["hits"]}
    numerical = {(s["start"], s["round"], tuple(map(tuple, h["blocks"])), tuple(h["laws_needed"]))
                 for s in b for h in s["readings"]["majority"]["bound_triples"]}
    assert [(s["start"], s["round"]) for s in a] == [(s["start"], s["round"]) for s in b]
    assert structural == numerical
    return {"stages": len(a), "identical_triples_including_each_needed_law": len(structural)}


def symmetry():
    rounds = json.loads((HERE.parent / "post" / "first_hit.json").read_text())
    exchange = [(0, 1), (3, 5), (4, 6), (7, 8), (11, 13), (12, 14), (15, 17),
                (16, 18), (23, 25), (24, 26)]
    first_blocks = ((0, 5, 6), (1, 9, 10), (2, 3, 4))
    second_blocks = ((0, 9, 10), (1, 3, 4), (2, 5, 6))
    perm = {x: y for a, b in exchange for x, y in ((a, b), (b, a))}

    def swap(s):
        return sorted(perm.get(x, x) for x in s)

    assert sorted(swap(b) for b in first_blocks) == list(map(list, second_blocks))
    table = rounds["round 2"]["knots"]
    for lo, hi in ((0, 3), (3, 7), (7, 13)):
        assert sorted(swap(s) for s in table[lo:hi]) == sorted(map(sorted, table[lo:hi]))
    assert table[:7] == rounds["round 1"]["knots"]
    return {"swapped_distinctions_other_names_fixed": exchange, "first_blocks": first_blocks,
            "image_is_second_blocks": second_blocks, "preserves_laws_from_each_birth_round": [0, 1, 2]}


def reduce_examples(parts):
    examples = {
        "two_knots_sharing_one_unread_place": (((0, 3, 9), (1, 4, 9)), ((0, 3), (1, 4))),
        "one_read_place_repeated_on_same_side": (((0, 3, 9), (6, 9, 10), (0, 4, 10)), ((0, 3, 4), (6,))),
        "repeated_read_place_on_opposite_sides": (((0, 3, 9), (0, 4, 9)), None),
        "unread_loose_place": (((0, 3, 9),), None),
        "three_knots_with_an_unread_cycle": (((0, 9, 10), (3, 10, 11), (6, 11, 9)), None),
    }
    report = {}
    for name, (laws, expected) in examples.items():
        masks = [sum(1 << x for x in law) for law in laws]
        free = sorted({x for law in laws for x in law if x >= 9})
        variable = lambda names: sum(1 << x for x in names)
        hidden = [variable(x for x, value in zip(free, row) if value) for row in product((0, 1), repeat=len(free))]
        missing = [i for i in range(512) if not any(
            all((mask & (i | ext)) not in (0, mask) for mask in masks) for ext in hidden)]
        if expected:
            pos, neg = map(variable, expected)
            assert missing == [i for i in range(512) if i & (pos | neg) in (pos, neg)]
            twice = variable(x for x in range(9) if sum(x in law for law in laws) == 2)
            assert any(support == (pos | neg) and marked == min(pos, neg) and not repeats & ~twice
                       for support, repeats, marked, forbidden in parts)
        else:
            assert not missing
        report[name] = {"laws": laws, "number_of_raw_words_without_extension_out_of_512": len(missing),
                        "two_sign_classes_if_constrained": expected}
    stock = []
    for law in STOCK:
        mask = sum(1 << x for x in law)
        value = next(forbidden for support, twice, marked, forbidden in parts
                     if support == mask and not twice and not marked)
        stock.append(value)
    assert all(any(blocked & (1 << i) for blocked in stock) for i in range(64))
    assert all(any(sum(bool(blocked & (1 << i)) for blocked in stock) == 1 and stock[j] & (1 << i)
                   for i in range(64)) for j in range(len(stock)))
    report["closed_positive_control"] = {"essential_parts": len(stock), "upper_000_candidates_excluded": 64}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    hits = same_hits(args.pilot)
    p1 = {(p.used, p.twice, min(p.positive, p.used ^ p.positive), p.forbidden) for p in first.catalogue()}
    p2 = {(p.names, p.repeat, min(p.marked, p.names ^ p.marked), p.blocked) for p in second.proposals()}
    assert first.WORDS == second.FIXES and p1 == p2
    result = {"complete_census_comparison": hits, "identical_component_records": len(p1),
              "controls": reduce_examples(p1), "first_grown_example_symmetry": symmetry(),
              "seconds": round(perf_counter() - start, 6),
              "maximum_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    path = HERE / ("local_crosscheck_pilot.json" if args.pilot else "local_crosscheck.json")
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(path.name, result["seconds"], hits, len(p1))


if __name__ == "__main__":
    main()
