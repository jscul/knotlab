"""Join the exact refusal, bounded native replay, and zero-step receipts."""

from argparse import ArgumentParser
from collections import Counter, defaultdict, deque
from functools import lru_cache
import gzip
from itertools import combinations
import json
from pathlib import Path

from paid_batch import output_name
from paid_native import D, search, write_output
from paid_prefilter import load_index
from hidden_returns import inspect


ZERO_SEAL = "44fec9b6e7b3e1b5d30709675b69181f7bf180af"


def decode(path):
    blob = path.read_bytes()
    return json.loads(gzip.decompress(blob)), search.sha(blob)


@lru_cache(maxsize=8)
def neighbors(base):
    found = defaultdict(set)
    for knot in base:
        for a, b in combinations(knot, 2):
            found[a].add(b)
            found[b].add(a)
    return found


def shortest(neighbor, left, right, forgotten=None):
    seen = {x: (x,) for x in sorted(left) if x != forgotten}
    pending = deque(seen)
    while pending:
        name = pending.popleft()
        if name in right:
            return seen[name]
        for nxt in sorted(neighbor.get(name, ())):
            if nxt != forgotten and nxt not in seen:
                seen[nxt] = seen[name] + (nxt,)
                pending.append(nxt)
    return None


def witness_grade(native, case, raw_names, base):
    criterion = native["top"]["winner"]
    proposal, raw, paid = (criterion[label] for label in ("proposal", "raw", "paid"))
    holder_for_cut = {feed["lower_index"]: feed["hidden"] for parent in case["parents"]
                      for leaf in parent["first_joins"] for feed in leaf["feeds"]}
    hidden_names = set(holder_for_cut.values())
    mask = sum(1 << name for name in hidden_names)
    checks = []
    for state in raw["signs"]:
        original, four = state["original"], state["distinct_fixed_original_four_to_three"]
        watched = []
        for label, row in state["cuts"].items():
            if not label.startswith("lower_"):
                continue
            cut = int(label.split("_")[1])
            designated = holder_for_cut[cut]
            actual = (int(row["crossed"], 16) ^ int(state["before"], 16)) & mask
            switched = tuple(raw_names[name] for name in sorted(hidden_names) if actual >> name & 1)
            identity_shared = sum(v == designated for v in holder_for_cut.values()) > 1
            watched.append({"lower_index": cut, "designated": raw_names[designated], "changed_hidden_names": switched,
                            "strict_crossed": actual == 1 << designated and not identity_shared})
        checks.append({"word": state["word"], "sibling": state["sibling_word"], "sibling_original_hex": original,
                       "four_to_three_passes": four["passes"], "four_to_three_original_hex": four.get("complete_original"),
                       "same_original_for_both_diagnostics": original == four.get("complete_original"),
                       "crossed_hidden_values_in_literal_witnesses": watched})
    n = len(raw_names)
    stored_strict = all(cut["strict_crossed"] for state in checks
                        for cut in state["crossed_hidden_values_in_literal_witnesses"])
    followup = None if stored_strict else inspect(n, base, criterion, holder_for_cut)

    def physical(v):
        return raw_names[v] if v < n else max(raw_names) + 1 + v - n

    tape = tuple((tuple(map(physical, pair)), physical(third), fresh) for pair, third, fresh in proposal["tape"])
    return {"paying_offer_tape_sha256": search.sha(json.dumps(tape, separators=(",", ":")).encode()),
            "written_knot_tape_sha256": search.sha(json.dumps(tuple(tuple(sorted((*pair, third))) for pair, third, _ in tape),
                                                              separators=(",", ":")).encode()),
            "physical_axes": tuple(map(physical, proposal["axes"])), "table_width": raw["table"]["width"],
            "before_count": raw["table"]["before_count"], "after_count": raw["table"]["after_count"],
            "before_missing": raw["table"]["before_missing"], "after_missing": raw["table"]["after_missing"],
            "newly_excluded_exactly_signed_pair": raw["table"]["newly_excluded_exactly_signed_pair"],
            "losses": proposal["losses"], "upper_length": len(proposal["tape"]),
            "physical_final_offers": tape[-2:],
            "canonical": criterion["independent"]["canonical"], "signed": checks,
            "strict_as_saved": stored_strict, "strict_followup": followup,
            "strict_crossed_lowers_verified": stored_strict or followup["passes"],
            "paid_forks": {key: len(paid[key]) for key in ("final_forks", "earlier_forks", "nested_forks")},
            "paid_table_comparisons": paid["decoded_table_comparisons"]}


def scope(result):
    if result["outcome"] == "paid_top":
        return "existence_witness"
    if "parent_sides" not in result:
        return "whole_family_refusal"
    parents = result["parent_sides"]
    if any(row["menu_complete"] and not row["counts"].get("fully_controlled_parent", 0) for row in parents):
        return "whole_family_refusal_by_exhausted_parent"
    if all(row["menu_complete"] for row in parents) and result.get("top", {}).get("menu_complete", True):
        return "whole_family_refusal_by_exhausted_menu"
    return "bounded_negative_unopened_spellings_remain"


def closed_zero_step(zero_home):
    summary_raw, summary_binding = search.seal_file(zero_home / "zero_step_summary.json", ZERO_SEAL)
    summary = json.loads(summary_raw)
    docket_raw, docket_binding = search.seal_file(D / "zero_step_plan.json", ZERO_SEAL)
    assert docket_binding["sha256"] == summary["docket_sha256"]
    docket = {case["ordinal"]: case for case in json.loads(docket_raw)["cases"]}
    results = {}
    fields = ("primary", "exact_tail_receipt", "joint_pins_proof", "necessary_proof", "bound_free_necessary_proof")
    for case in summary["cases"]:
        nominated = docket[case["ordinal"]]
        assert (case["case_id"], case["draw"], case["family"]) == (
            nominated["case_id"], nominated["source_rank"], nominated["family"]
        )
        assert case["disposition"] == "exact_family_refusal"
        assert case["unreversed_seven_impossible_on_shared_original"] == nominated["repeated_hidden"]
        evidence = {}
        for field in fields:
            if field in case:
                declared = case[field]
                path = zero_home / (declared["receipt"] if "receipt" in declared else declared["name"])
                _, binding = search.seal_file(path, ZERO_SEAL)
                assert binding["sha256"] == declared["sha256"]
                evidence[field] = binding
        assert evidence
        results[nominated["sha256"]] = {
            "case_id": case["case_id"], "source_path": nominated["path"], "ordinal": case["ordinal"],
            "disposition": "exact_whole_family_refusal", "outcome": case["exact_refusal_method"],
            "closed_zero_step_evidence": evidence, "first_strict_identity_refusal": nominated["repeated_hidden"],
        }
    assert len(results) == len(docket) == summary["counts"]["exact_family_refusal"] == 42
    return results, {"final": summary_binding, "docket": docket_binding, "exact_proof_modes": summary["exact_proof_modes"]}


def collect(index_path, index_hash, paid_home, zero_home):
    index = load_index(index_path, index_hash)
    native_home = paid_home.parent
    zero, zero_authority = closed_zero_step(zero_home)
    counts, outcome_counts, wins, rows = defaultdict(Counter), defaultdict(Counter), [], {}
    for file, pref in sorted(index["by_file"].items()):
        document, source_sha = decode(native_home / file)
        assert source_sha == pref["sha256"]
        case, = document["passing_candidates"]
        level = pref["stage"]
        base = tuple(map(tuple, document["base"]))
        cell, raw_names = document["roster_id"], tuple(document["base_source"]["physical_name_for_original_index"])
        parents = [tuple(feed["hidden"] for leaf in p["first_joins"] for feed in leaf["feeds"]) for p in case["parents"]]
        common = case["shared_public"][0]
        minimum = {}
        for mode, forgotten in (("all", None), ("shared_original_removed", common)):
            found = shortest(neighbors(base), *parents, forgotten)
            minimum[mode] = {"steps": None if found is None else len(found) - 1,
                             "physical_names": None if found is None else tuple(raw_names[v] for v in found)}
        entry = {"input_sha256": source_sha, "case_id": case["case_id"], "rank": case["rank"], "roster": cell,
                 "family": case["family"], "minimum_cross_parent": minimum, "prefilter_stage": level}
        native = None
        if level == "separate_zero_step_paid_lane":
            resolved = zero[source_sha]
            assert resolved["case_id"] == case["case_id"] and Path(resolved["source_path"]).name == file
            entry.update(resolved)
        elif level != "ready_for_upper_spelling":
            entry.update(disposition="exact_whole_family_refusal", outcome=level)
        else:
            output = paid_home / output_name(file)
            if output.exists():
                packet, digest = decode(output)
                assert packet["input_bindings"]["live_original_screen"]["sha256"] == source_sha
                native, = packet["results"]
                entry.update(receipt=str(output), receipt_sha256=digest,
                             reported_replay_seconds=packet["elapsed_seconds"],
                             cpu_seconds=packet.get("cpu_seconds"))
            else:
                entry.update(disposition="unreplayed_ready_case")
        if native is not None:
            assert native["case_id"] == case["case_id"]
            entry.update(disposition=scope(native), outcome=native["outcome"])
            if native["outcome"] == "paid_top":
                entry["witness"] = witness_grade(native, case, raw_names, base)
                wins.append(entry)
        counts[cell][entry["disposition"]] += 1
        outcome_counts[cell][entry.get("outcome", "unreplayed")] += 1
        rows[file] = entry
    assert len({r["case_id"] for r in rows.values()}) == len(rows)
    awaiting = sum(count for cell in counts.values() for label, count in cell.items() if label.startswith("unreplayed"))
    assert set(zero) == {row["input_sha256"] for row in rows.values() if row["prefilter_stage"] == "separate_zero_step_paid_lane"}
    return {"input_index_sha256": index_hash, "zero_step_authority": zero_authority,
            "unique_case_count": len(rows), "unreplayed": awaiting,
            "counts_by_disposition": counts, "counts_by_outcome": outcome_counts,
            "distinct_winning_upper_knot_tapes_by_roster": {
                roster: len({r["witness"]["written_knot_tape_sha256"] for r in wins if r["roster"] == roster})
                for roster in counts
            },
            "wins": sorted(wins, key=lambda r: (r["roster"], r["rank"])), "by_file": rows,
            "new_draws": 0, "limits": search.BOUNDS}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--index-sha256", required=True)
    parser.add_argument("--paid-home", type=Path, required=True)
    parser.add_argument("--zero-home", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    rolled = collect(args.index, args.index_sha256, args.paid_home, args.zero_home)
    digest = write_output(args.output, rolled) if args.output else None
    print(json.dumps({"unique_case_count": rolled["unique_case_count"], "unreplayed": rolled["unreplayed"],
                      "counts": rolled["counts_by_disposition"], "paid_witnesses": len(rolled["wins"]),
                      "sha256": digest}))
