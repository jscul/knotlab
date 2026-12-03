"""Assemble and cross-check the short numerical record from the detailed results."""

from collections import Counter
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / name).read_text())


def select(row, fields):
    return {key: row[key] for key in fields}


def main():
    stages = load("layers.json")
    orders = load("orders.json")
    parts = load("parts_counts.json")
    growth = load("growth_counts.json")
    prior = load("precedents.json")
    roster = stages["height2"]["tied"]
    stage = set(map(tuple, roster["stage"]))
    directed = parts["recorded directed unions checked in both directions"]
    census = parts["all joining placements with a nonempty proper union of the six copies"]
    exceptions = census["unrestricted directed parts"]
    counts = census["counts of directed parts"]
    tested = sum(counts.values())
    assert tested == (2 ** 6 - 2) * 2 ** 12
    assert counts["unrestricted"] == len(exceptions)
    assert all(row[key]["restricted"] for row in directed
               for key in ("rest restricts part", "part restricts rest"))
    assert len(directed) == 2 * (2 ** 6 - 2)
    assert stage == {tuple(k) for group in parts["six need groups and all their nonempty proper unions"]["groups"]
                     for k in group}
    assert stage == set(map(tuple, orders["original"]["orders"][0]["order"]))
    assert sorted(roster["bound_readings_of_27"]) == sorted(parts["copy bit order (group names at height one)"])
    assert sum(x["rows"] for x in growth["aggregate"].values()) == growth["sample identities"]["ordered lists"]
    inside_counts = [row for copy in parts["nonempty proper parts inside a single copy"] for row in copy["counts"]]
    unrestricted_sizes = Counter(row["knots"] for row in exceptions)
    extension_checks = parts["written descendants of the nine unrestricted larger parts"]
    assert len(exceptions) == len(parts["Q parts by the index of their B block"]) + len(extension_checks)
    stage_fields = ("knots", "top_needed", "strict", "gate", "crossings_bound", "pair_component_sizes")
    result = {
        "height_2": {key: select(row, (*stage_fields, "joining_knots", "unrestricted_copies"))
                     for key, row in stages["height2"].items()},
        "bound_height_2_readings": roster["bound_readings_of_27"],
        "height_3": {key: select(row, stage_fields) for key, row in stages["height3"].items()},
        "orders": {name: select(orders[name], ("distinct_orders", "saved_rows", "contains_founder",
                                               "log10_chance_of_specified_order"))
                   for name in ("original", "founder_relabelling")},
        "further_eligible_births": orders["next_birth"]["eligible"],
        "further_births_passing": len(orders["next_birth"]["passing"]),
        "actual_cadence_2": orders["cadence_2"],
        "parts": {"directed_reports_restricted_both_ways": len(directed),
                  "distinct_unordered_reported_splits": len(directed) // 2,
                  "whole_copy_unions_with_arbitrary_join_placements": tested,
                  "restricted": tested - len(exceptions),
                  "unrestricted_by_size": dict(sorted(unrestricted_sizes.items())),
                  "proper_subsets_inside_single_copies": {
                      value: sum(row[value] for row in inside_counts) for value in ("restricted", "unrestricted")}},
        "samples": {name: select(row, ("rows", "strict", "gate", "stops"))
                    for name, row in growth["aggregate"].items()},
        "strict_individual_prefixes_in_saved_growth": sum(
            row["prefix checks"]["strict individual prefixes"] for row in growth["aggregate"].values()
            if "prefix checks" in row),
        "seeded_first_histories_regenerated": sum("independent seeded replay" in row
                                                  for row in growth["arms"].values()),
        "cadence_2_top_stop_first_or_second_birth": {
            "first": growth["aggregate"]["cover+join top"]["prefix checks"]["first top binding inside stopping pair"],
            "second": growth["aggregate"]["cover+join top"]["prefix checks"]["first top binding at end of stopping pair"]},
        "earlier_strict_joined_rows_by_shared_pair_component_count":
            prior["number_of_pair_components_among_them"],
        "details": ["layers.json", "orders.json", "parts_counts.json", "growth_counts.json", "precedents.json"],
    }
    (HERE / "counts.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
