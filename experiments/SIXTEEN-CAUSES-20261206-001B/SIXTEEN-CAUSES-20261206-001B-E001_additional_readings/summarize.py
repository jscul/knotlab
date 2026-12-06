"""Reconcile the fixed views, their signed controls, and the priced follow-ups."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from datetime import datetime
import gzip
import json
from pathlib import Path

from followups import CAUSAL, RAW, observe
from job import digest


def role_stats(raw, causal):
    outcomes, roles, distinct = Counter(), Counter(), defaultdict(set)
    history_grades, compound, query_counts = defaultdict(set), [], Counter()
    for case, event in raw.items():
        query_counts.update(event["queries_by_family"])
        if len(event["first_after_missing"]) == 4:
            history_grades["original_absolute_two"].add(case)
        for i, panel in enumerate(event["swaps"]):
            role = panel["added_role"]
            roles[role] += 1
            if "proper_refusal" in panel:
                outcomes[panel["proper_refusal"]["kind"]] += 1
                continue
            if not panel["K1_K2_K3"]:
                outcomes["full"] += 1
                continue
            outcomes["proper_constrained"] += 1
            before = len(panel["before_missing"]) // 2
            after = len(panel["after_missing"]) // 2
            new = len(panel["newly_missing"]) // 2
            distinct[(before, after, new)].add((case, i))
            if new:
                history_grades["new_pair"].add(case)
                if not panel["same_as_first_under_sign_and_renaming"]:
                    history_grades["new_signed_class"].add(case)
                if panel["same_as_first_under_sign_and_renaming"] and not panel[
                    "same_as_first_under_global_sign_only"
                ]:
                    history_grades["global_only_sensitivity"].add(case)
            if after == 2:
                history_grades["alternate_absolute_two"].add(case)
                audit, = [v for v in causal[case]["independent_compound_checks"] if v["swap_index"] == i]
                assert audit["both_exact_tables_reproduced"] and audit["every_proper_projection_full"]
                compound.append({"case": case, "swap_index": i, "added_role": role, "before_pairs": before,
                                 "after_pairs": after, "new_pairs": new, "panel": panel,
                                 "independent": audit})
                if new == 2:
                    history_grades["alternate_two_new"].add(case)
    assert len(compound) == 19 and sum(v["new_pairs"] == 2 for v in compound) == 10
    assert sum(outcomes.values()) == sum(roles.values()) == 188329
    history_grades["including_original_absolute_two"] = (
        history_grades["original_absolute_two"] | history_grades["alternate_absolute_two"]
    )
    history_grades["including_original_two_new"] = history_grades["alternate_two_new"]
    return {
        "swaps_by_outcome": outcomes, "swaps_by_role": roles, "query_counts": query_counts,
        "before_after_new_pairs": [[*size, len(rows)] for size, rows in sorted(distinct.items())],
        "history_counts": {key: len(value) for key, value in history_grades.items()},
        "all_compound_views": compound,
    }


def causes(causal, retests):
    anchor = {(row["case"], row["swap_index"]): row["passes"] for row in retests}
    assert len(anchor) == 5
    methods, sizes = Counter(), Counter()
    panels, histories = defaultdict(set), defaultdict(set)
    compound = []
    for case, data in causal.items():
        for sample in data["spectra"]:
            row_id = (case, sample["swap_index"])
            number_paid = 0
            for pair in sample["literal"]:
                size = len(pair["literal_original_returns"])
                sizes[size] += 1
                if pair["all_archived_eight"] and pair["both_literal_parent_returns"]:
                    panels["literal_both_parents_and_all_eight"].add(row_id)
                    histories["literal_both_parents_and_all_eight"].add(case)
                method = pair["attribution"]["status"]
                methods[method] += 1
                matched = method == "exact_paid_eight_on_alternate_measurement"
                if method == "alternate_measurement_intersects_recorded_anchor":
                    matched = anchor[row_id]
                if matched:
                    number_paid += 1
                    panels["some_pair_matched_paid_eight"].add(row_id)
                    histories["some_pair_matched_paid_eight"].add(case)
                    if pair["matches_archived_eight_exactly"]:
                        panels["matched_paid_and_exactly_eight_literal"].add(row_id)
                    else:
                        panels["matched_paid_eight_with_extra_literal_only"].add(row_id)
                if len(sample["literal"]) > 1:
                    compound.append({"case": case, "index": sample["swap_index"], "words": pair["words"],
                                     "literal": size, "old_eight": pair["all_archived_eight"],
                                     "both_parents": pair["both_literal_parent_returns"], "paid_eight": matched})
            if number_paid == len(sample["literal"]):
                panels["every_new_pair_matched_paid_eight"].add(row_id)
    assert len(compound) == 20
    return {"methods_before_reanchoring": methods, "literal_cause_count": sizes, "two_new_pair_controls": compound,
            "reanchoring_checked": len(anchor), "reanchoring_passed": sum(anchor.values()),
            "panels": {key: len(value) for key, value in panels.items()},
            "histories": {key: len(value) for key, value in histories.items()}}


def report(root):
    _, raw, causal = observe(root)
    price = {}
    for name in ("anchors", "screen", "26-literal", "24-literal"):
        blob = (root / (name + ".json.gz")).read_bytes()
        data = json.loads(gzip.decompress(blob))
        price[name] = data | {"output_sha256": digest(blob)}
        assert data["raw_sweep_sha256"] == RAW and data["causal_sweep_sha256"] == CAUSAL
    timing = {}
    for name, unit_cpu in (("sweep", 1124.585), ("causal", 74.363)):
        home = root / name
        records = [json.loads(row) for row in gzip.open(home / "results.jsonl.gz", "rt")]
        starts = [datetime.fromisoformat(row.split()[0]) for row in (home / "runner.log").read_text().splitlines()
                  if " run pid=" in row]
        first = datetime.fromisoformat(records[19]["finished_at"])
        last = datetime.fromisoformat(records[-1]["finished_at"])
        timing[name] = {"foreground_to_last_result_seconds": (first - starts[0]).total_seconds(),
                        "systemd_to_last_result_wall_seconds": (last - starts[1]).total_seconds(),
                        "systemd_CPU_seconds": unit_cpu,
                        "worker_elapsed_seconds_all_cases": sum(r["seconds"] for r in records)}
    return {"raw_sha256": RAW, "causal_sha256": CAUSAL, "histories": len(raw), "new_draws": 0,
            "readings": role_stats(raw, causal), "causal": causes(causal, price["anchors"]["results"]),
            "high_literal_screen": {"tested": len(price["screen"]["results"]),
                                    "retaining_at_least_16_reinstallation_payers": sum(
                                        len(row["rows_with_another_original_payer"]) >= 16
                                        for row in price["screen"]["results"]
                                    )},
            "priced": {name: {k: data[k] for k in ("elapsed_seconds", "CPU_seconds", "output_sha256")}
                       for name, data in price.items()},
            "runner_timing": timing}


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--root", required=True, type=Path)
    cli.add_argument("--output", required=True, type=Path)
    args = cli.parse_args()
    result = report(args.root)
    data = (json.dumps(result, indent=2) + "\n").encode()
    with args.output.open("xb") as out:
        out.write(data)
    print(digest(data))
