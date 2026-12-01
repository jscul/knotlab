"""Recount the bare-chain and named carrier controls with the referee reader."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
from time import perf_counter

from first_layer import read_stage
from kind_audit import ARCHIVE, CONTROLS, bare_chain


def read(laws, expected_segments=None):
    started = perf_counter()
    result = read_stage(laws, 0)
    groups = defaultdict(list)
    for hit in result["hits"]:
        groups[tuple(hit["needed"])].append(hit)
    alone = {needed for needed, hits in groups.items() if any(hit["alone"] for hit in hits)}
    counts = {
        "strict bound triples": len(result["hits"]),
        "sign blocks": len(result["sign_blocks"]),
        "sign pairs": result["sign_pairs"],
        "carriers": len(groups),
        "carriers bound alone": len(alone),
        "full carriers": sum(any(hit["alone"] and hit["full"] for hit in hits) for hits in groups.values()),
        "rosters whose needed laws do not bind alone": sum(not hit["alone"] for hit in result["hits"]),
        "rosters needing every law": sum(len(hit["needed"]) == len(laws) for hit in result["hits"]),
        "needed laws failing the knot test": result["unfaithful"],
        "search nodes": result["search_nodes"],
        "example": result["hits"][0] if result["hits"] else None,
        "seconds": round(perf_counter() - started, 4),
    }
    if expected_segments is not None:
        counts["contiguous_prefix_carriers"] = len(alone & expected_segments[0])
        counts["carriers_omitting_the_second_law_of_a_segment"] = len(alone & expected_segments[1])
        expected = expected_segments[0] | expected_segments[1]
        counts["expected_but_missing"] = sorted(expected - alone)
        counts["outside_the_two_forms"] = sorted(alone - expected)
    return counts


def read_chain(length):
    # The probe records the first hit and counts. Keep the stronger segment
    # check separate so a numerical coincidence cannot establish it.
    prefixes = {tuple(range(size)) for size in range(10, length + 1)}
    omitted = {(first, *range(first + 2, last)) for first in range(length)
               for last in range(first + 11, length + 1)}
    if length == 7:
        prefixes.add(tuple(range(length)))
    return read(bare_chain(length), (prefixes, omitted))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lengths", type=int, nargs="*", default=list(range(1, 31)))
    parser.add_argument("--named-controls", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    archived = json.loads((ARCHIVE / "chain_probe.json").read_text(encoding="utf-8"))
    chain_results = {}
    for length in args.lengths:
        result = read_chain(length)
        previous = archived.get(str(length))
        if previous and not previous["not read"]:
            keys = ("strict bound triples", "carriers", "full carriers")
            result["archive_differences"] = [key for key in keys if result[key] != previous[key]]
            if result["sign blocks"] != previous["two-layer screen"]["sign"]:
                result["archive_differences"].append("sign blocks")
        chain_results[length] = result
        print(length, *(result[key] for key in ("strict bound triples", "carriers", "sign pairs", "seconds")), flush=True)
    controls = {}
    if args.named_controls:
        for name, laws in CONTROLS.items():
            controls[name] = read(laws)
            print(name, controls[name]["strict bound triples"], controls[name]["carriers"], flush=True)
    if args.output:
        report = {"bare_chain": chain_results, "named_controls": controls}
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
