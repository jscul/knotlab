"""Read the complete ordered branch receipts and aggregate the conditional census."""

from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations
import json

from job import HERE, ONE, ONE_DATA, OUT, PREDICTION, ROOT, check_missing, previous, save, source
from older_words import earlier_mixed


def relative_digest(paths):
    return {p.relative_to(ROOT).as_posix(): previous.file_digest(p) for p in paths}


def main():
    context = source()
    inherited_seconds = set(context["inherited"])
    total = Counter()
    branch_shape = Counter()
    raw_histogram = Counter()
    extra_by_second = defaultdict(list)
    old_gate = {}
    earlier_details = []
    winning_branches = []
    with_extra = []
    branch_hashes = {}
    latest = {}
    for line in (OUT / "runner/results.jsonl").read_text().splitlines():
        event = json.loads(line)
        latest[event["case"]] = event
    if len(latest) != len(context["firsts"]) or any(row["status"] != "ok" for row in latest.values()):
        raise ValueError("the complete frozen runner census has not finished successfully")
    all_witness_pairs = set()
    for i, first in enumerate(context["firsts"]):
        case = f"{i:03d}"
        path = OUT / "branches" / (case + ".json")
        row = json.loads(path.read_bytes())
        branch_hashes[case] = previous.file_digest(path)
        if row["index"] != i or tuple(row["first"]) != first or not row["first_gate"]["passes"]:
            raise ValueError(f"wrong first stage in {case}")
        if set(row["reference_outputs_after"]) not in ({"0"}, {"1"}):
            raise ValueError("first does not fix the specified word")
        cat = row["catalogue"]
        old, fresh = cat["old"]["count"], cat["fresh"]["count"]
        raw = row["determinations"]
        baseline = {tuple(x["offer"]) for x in raw if x["inherited_from_one_offer"]}
        new = [x for x in raw if not x["inherited_from_one_offer"]]
        winners = [x for x in raw if x["gate"]["passes"]]
        if (old - len(raw) != row["certified_ambiguous_old_offers"]
                or fresh != row["certified_ambiguous_fresh_offers"]
                or sum(row["newly_covered_old_offers_per_pair"]) + len(raw) != old
                or baseline != inherited_seconds or len(row["witness_pairs"]) != len(row["newly_covered_old_offers_per_pair"])
                or [x["offer"] for x in winners] != row["joint_winners"]):
            raise ValueError(f"incomplete branch coverage in {case}")
        observed = latest[case]["result"]
        if (observed["old"], observed["fresh"], observed["raw"], observed["legal"]) != (old, fresh, len(raw), row["joint_winners"]):
            raise ValueError("runner and explicit branch record disagree")
        all_witness_pairs.update(tuple(x) for x in row["witness_pairs"])
        total.update({"firsts": 1, "old_seconds": old, "fresh_seconds": fresh,
                      "newly_eligible_old_seconds": cat["new_old_second_offers"],
                      "newly_eligible_fresh_seconds": cat["new_fresh_second_offers"],
                      "ambiguous_old_seconds": old - len(raw), "raw_determining": len(raw),
                      "raw_inherited": len(baseline), "raw_new": len(new),
                      "raw_gate_failures": len(raw) - len(winners), "legal_determining": len(winners),
                      "witness_pair_uses": len(row["witness_pairs"]), "two_copy_offer_queries": row["old_offer_twin_sat_queries"]})
        branch_shape[len(row["held_pairs_for_first"])] += 1
        raw_histogram[len(raw)] += 1
        if new:
            with_extra.append(i)
        for x in new:
            originally_eligible = bool(x["held_pairs_before_first"])
            originally_determined = x["without_first"]["determines"]
            second = tuple(x["offer"])
            if second not in old_gate:
                gate_without_first = previous.gate((*context["original"], second))
                if "missing_triple" in gate_without_first:
                    check_missing(context["original"], second, gate_without_first)
                old_gate[second] = {"gate_without_first": gate_without_first,
                                    "held_pairs_without_first": [p for p in combinations(second, 2) if p in context["held_before"]],
                                    "determines_without_first": originally_determined}
            total["new_raw_second_originally_eligible"] += int(originally_eligible)
            total["new_raw_second_originally_eligible_and_legal"] += int(originally_eligible and old_gate[second]["gate_without_first"]["passes"])
            total["new_raw_second_already_determined_without_first"] += int(originally_determined)
            gate = x["gate"]
            kind = ("pass" if gate["passes"] else
                    "mixed required word lost" if len(set(gate.get("missing_word", ""))) == 2 else
                    "uniform required word lost" if gate.get("missing_word") else "no allowed state")
            total["new_raw_" + kind] += 1
            early = earlier_mixed((*context["original"], first), second, context["width"]) if not gate["passes"] else None
            entry = {"first_index": i, "first": first, "support_without_first": originally_eligible,
                     "determines_without_first": originally_determined, "gate": gate}
            if early is not None:
                total["new_raw_rejected_with_earlier_mixed_loss"] += int(early["earlier_mixed_word_lost"])
                entry["earlier_mixed_word_lost"] = early["earlier_mixed_word_lost"]
                entry["earlier_mixed_loss_triple"] = early.get("triple")
                entry["earlier_mixed_lost_word"] = early.get("word")
                earlier_details.append({"first_index": i, "first": first, "second": second, **early})
            extra_by_second[second].append(entry)
        for x in winners:
            winning_branches.append({"first_index": i, "first": first, "second": x["offer"],
                                     "held_pairs_before_first": x["held_pairs_before_first"],
                                     "held_pairs_after_first": x["held_pairs_after_first"],
                                     "without_first": x["without_first"]})
    total["ordered_offer_sequences"] = total["old_seconds"] + total["fresh_seconds"]
    total["distinct_witness_pairs"] = len(all_witness_pairs)
    total["distinct_new_raw_seconds"] = len(extra_by_second)
    for name in ("new_raw_second_originally_eligible", "new_raw_second_originally_eligible_and_legal",
                 "new_raw_rejected_with_earlier_mixed_loss", "new_raw_second_already_determined_without_first",
                 "new_raw_mixed required word lost", "new_raw_uniform required word lost", "new_raw_no allowed state", "new_raw_pass"):
        total.setdefault(name, 0)
    original = ROOT / "experiments" / previous.OLD
    ancestor = ROOT / "experiments" / previous.PREVIOUS
    inputs = (*context["source_paths"], ONE_DATA, PREDICTION, ROOT / "experiments" / ONE / "census.py",
              original / "growth.py", original / "gate_words.cpp", ancestor / "referee.py",
              HERE / "contract.json", ROOT / "research" / HERE.parent.name / "preregistration.md",
              HERE / "job.py", HERE / "collect.py", HERE / "older_words.py")
    save(OUT / "earlier_word_checks.json", {"case": "case-007",
                                            "note": "All mixed words occur in the lawful first stage. A missing mixed word on an entirely earlier triple removes every full earlier input with that pattern. Coverage of all mixed three-name projections alone would leave wider possible input loss unresolved.",
                                            "rows": earlier_details})
    stops = [datetime.fromisoformat(x["finished_at"]) for x in latest.values()]
    result = {"sources": relative_digest(inputs), "frozen_at_git": "db70393313", "case": "case-007",
              "stage_sha256": previous.digest(context["original"]), "first_list_sha256": previous.digest(context["firsts"]),
              "weightings": [0.6, 0.9], "ordered_result_counts": dict(total),
              "first_offer_counts_by_supporting_pairs": dict(sorted(branch_shape.items())),
              "branch_count_by_number_of_raw_determinations": dict(sorted(raw_histogram.items())),
              "branches_with_additional_raw_determinations": with_extra,
              "additional_second_triples": [{"second": k, **old_gate[k], "branches": rows} for k, rows in sorted(extra_by_second.items())],
              "earlier_mixed_details_sha256": previous.file_digest(OUT / "earlier_word_checks.json"),
              "inherited_obstructions": [{"second": k, "gate": context["inherited"][k],
                                          "ordered_branches": len(context["firsts"])} for k in sorted(inherited_seconds)],
              "legal_determining_sequences": winning_branches, "branch_sha256": branch_hashes,
              "minimum_branch_seconds": round(min(x["seconds"] for x in latest.values()), 5),
              "maximum_branch_seconds": round(max(x["seconds"] for x in latest.values()), 5),
              "sum_of_worker_seconds": round(sum(x["seconds"] for x in latest.values()), 5),
              "seconds_between_first_and_last_receipts": round((max(stops) - min(stops)).total_seconds(), 3),
              "scope": "Every supported next offer after each of the 124 legal first offers fixing one frozen input on one archived stage."}
    save(OUT / "census.json", result)
    print(json.dumps({"ordered_result_counts": result["ordered_result_counts"],
                      "raw_histogram": result["branch_count_by_number_of_raw_determinations"],
                      "winning_branches": len(winning_branches)}, indent=2))


if __name__ == "__main__":
    main()
