"""Compare the recurrence search with a generic injective incidence matching calculation."""

import argparse
import json
from pathlib import Path
import resource
from time import perf_counter

import networkx as nx

from pattern_search import controls, positive_rows
from replay_growth import replay


# Distinct rows and raw names, with each place labelled solely by incidence.
FIXTURE = [(0, 1, 2), (1, 3, 4), (0, 3, 5), (0, 4, 6), (5, 4, 7), (6, 3, 8)]


def incidence(rows):
    result = nx.Graph()
    for index, law in enumerate(rows):
        if len(law) != 3:
            continue
        knot = ("law", index)
        result.add_node(knot, kind="law")
        for x in law:
            raw = ("distinction", x)
            result.add_node(raw, kind="distinction")
            result.add_edge(knot, raw)
    return result


def occurs(stage, query):
    same_kind = nx.algorithms.isomorphism.categorical_node_match("kind", None)
    matcher = nx.algorithms.isomorphism.GraphMatcher(stage, query, node_match=same_kind)
    return matcher.subgraph_is_monomorphic()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    t0 = perf_counter()
    four, six = incidence(FIXTURE[:4]), incidence(FIXTURE)
    good = controls()["copy"]["a_b_c_then_pairs"]
    a, b, c, u0, v0, u1, v1, u2, v2 = good[:9]
    good_stage = incidence([(u1, v0, u2), (v1, u0, v2), (a, u0, u1),
                            (a, b, c), (a, v0, v1), (b, u0, v0)])
    assert occurs(good_stage, six)
    results = []
    for row in positive_rows()[:args.limit]:
        growth = replay(row)
        stage = growth.stages[max(growth.stages)]
        host = incidence(stage.rows)
        first_pair, next_pair = occurs(host, four), occurs(host, six)
        assert first_pair and not next_pair
        results.append({
            "mode": row["mode"], "census_entry": row["start"], "history": row["history"],
            "stage_hash": stage.stage_hash, "four_laws": first_pair, "six_laws": next_pair,
        })
    out = {"histories": len(results), "four_law_positive": sum(r["four_laws"] for r in results),
           "six_law_positive": sum(r["six_laws"] for r in results), "cases": results,
           "seconds": round(perf_counter() - t0, 5), "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    args.output.write_text(json.dumps(out, indent=2) + "\n")
    print({k: v for k, v in out.items() if k != "cases"})


if __name__ == "__main__":
    main()
