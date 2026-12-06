"""Run the preregistered physical replay independently on each signed lower."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import asdict
from functools import lru_cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from subprocess import check_output
from time import perf_counter

from paid_top import controls, run
from readout import original_projection_obstruction, parent_raw, top_raw
from role_menu import enrollment, holds, load_case, parent_menu, require, top_menu, without
from verify_top import verify


ROOT = Path(__file__).resolve().parents[3]
FAMILY = Path(__file__).resolve().parent
TICKET = FAMILY.parent.name
PREREG = ROOT / f"research/{TICKET}/preregistration.md"

BOUNDS = {"signed_panels_per_roster": 8, "paid_parent_per_side_and_panel": 16, "paid_top_per_panel": 8,
          "raw_parent_per_side_and_panel": 4096, "raw_top_per_panel": 4096}
ORDER = {"CC": 0, "AC": 1, "AA": 2}


def sha(data):
    return sha256(data).hexdigest()


def seal_file(path, revision):
    real = path.resolve()
    relative = str(real.relative_to(ROOT))
    evidence = check_output(["git", "show", f"{revision}:{relative}"], cwd=ROOT)
    require(evidence == real.read_bytes(), f"The on-disk input does not match its immutable release: {relative}")
    return evidence, {"path": relative, "seal": revision, "sha256": sha(evidence)}


def load_frozen(screen, seal, design):
    doc, source = seal_file(screen, seal)
    _, prereg = seal_file(PREREG, design)
    frozen, budget = seal_file(FAMILY / "budget.json", design)
    documented = json.loads(frozen)
    keys = ("distinct_passing_panels_at_a_time", "expensive_paid_parents_per_side_per_panel", "expensive_paid_tops_per_panel",
            "raw_parent_spellings_per_side_per_panel", "raw_top_spellings_per_panel")
    require(tuple(documented[k] for k in keys) == tuple(BOUNDS.values()) and documented["order"] == ["C/C", "C/A", "A/A"],
            "The code limits and registered investigation budget differ")
    decoded = json.loads(gzip.decompress(doc) if screen.suffix == ".gz" else doc)
    return decoded, {"live_original_screen": source, "top_protocol": prereg, "budgets": budget}


def rank_panels(rows):
    ordered = sorted(rows, key=lambda row: (ORDER[row["family"]], row["rank"]))
    seen = set()
    for row in ordered:
        parents = []
        for p in row["parents"]:
            leaves = tuple(sorted((tuple(sorted(zip(f["public"], f["word"], strict=True))),
                                   tuple(sorted((m["measured"], m["hidden"], m["lower_index"]) for m in f["feeds"])))
                                  for f in p["first_joins"]))
            parents.append((p["family"], p["replaced_original"], tuple(map(tuple, sorted(p["original_pins"]))),
                            tuple(map(tuple, sorted(p["old_original_pins"]))), leaves))
        key = (tuple(map(tuple, sorted(row["signed_original_pins"]))), tuple(sorted(parents, key=repr)))
        if key not in seen:
            seen.add(key)
            yield row


def unavailable_root_payer(base, sources):
    cuts = sources[0].cuts + sources[1].cuts
    originals = {i: holds(without(base, i)) for i in cuts}
    for side, source in enumerate(sources):
        for leaf in source.leaves:
            for feed in leaf.feeds:
                for omit, payers in originals.items():
                    # All later writings on two originals pay their very own pair.
                    # An original donor pair absent before the first birth cannot bootstrap itself.
                    if feed.pair not in payers:
                        return {"lower_index": omit, "lower_knot": base[omit], "parent_side": side, "actual_root_payer": feed.pair,
                                "own_nomination": feed.lower_index, "failure": "root_pair_cannot_be_paid_under_this_cut"}
    return None


def cheap_roles(base, tape, interventions):
    record = run(base, tape)
    if not record["passes"]:
        return {"role": "intact", "first_refusal": record["first_refusal"]}
    for label, cut in interventions.items():
        record = run(base, tape, cut=cut)
        if not record["passes"]:
            return {"role": label, "first_refusal": record["first_refusal"]}
    return None


def summarize_refusal(receipt):
    role, group = receipt.get("failed_role"), receipt.get("stage")
    paid_group = {"literal": "literal", "final_fork": "final_forks", "earlier_reinstallation": "earlier_forks", "nested_final_fork": "nested_forks"}
    relevant = receipt.get(paid_group.get(group), {}).get(role, {})
    return {"stage": group, "role": role, "failure": relevant.get("first_refusal") or relevant.get("failure"),
            "first_private_anchor_refusals": tuple(relevant.get("attempts", ()))[:3]}


def parent_trials(n, base, source, cached_paid):
    candidates = parent_menu(base, source, n)
    counters, opened, near, kept = Counter(), set(), {}, []
    for candidate in candidates:
        counters["generated_with_role_spelling"] += 1
        if candidate in opened:
            counters["reused_exact_parent_spelling"] += 1
            continue
        if counters["opened_raw_spelling"] >= BOUNDS["raw_parent_per_side_and_panel"]:
            counters["raw_cap_before_menu_end"] += 1
            break
        opened.add(candidate)
        counters["opened_raw_spelling"] += 1
        roles = {f"lower_{i}": (i, None) for i in candidate.cuts}
        roles.update((f"birth_{i}", (None, i)) for i in candidate.ancestors)
        cheap = cheap_roles(base, candidate.moves, roles)
        if cheap:
            counters["payer_or_fresh_gate_refused"] += 1
            near.setdefault("payer_or_fresh_gate_refused", {"candidate": asdict(candidate), "detail": cheap})
            continue
        raw = parent_raw(n, base, candidate)
        if not raw["passes"]:
            counters[raw["stage"]] += 1
            near.setdefault(raw["stage"], {"candidate": asdict(candidate), "detail": raw})
            continue
        counters["raw_signed_parent_pass"] += 1
        if counters["used_paid_budget"] >= BOUNDS["paid_parent_per_side_and_panel"]:
            counters["raw_positive_after_paid_cap"] += 1
            continue
        counters["used_paid_budget"] += 1
        paid = cached_paid(candidate, tuple(raw["interventions"].items()), json.dumps(raw["signs"], sort_keys=True))
        if not paid["passes"]:
            counters[paid["stage"]] += 1
            near.setdefault(paid["stage"], {"candidate": asdict(candidate), "detail": summarize_refusal(paid)})
            continue
        counters["fully_controlled_parent"] += 1
        kept.append((candidate, raw, paid))
    return tuple(kept), {"counts": counters, "near": near,
                        "menu_complete": not (counters["raw_cap_before_menu_end"] or counters["raw_positive_after_paid_cap"])}


def ranked_top(n, base, left, right, pins, sign):
    # Traverse increasing sum of the two independent parent ranks before taking
    # the next diagonal, so a cap can cover more than the first parent's variants.
    for d in range(len(left) + len(right) - 1):
        for i in range(max(0, d - len(right) + 1), min(d, len(left) - 1) + 1):
            j = d - i
            pair = (left[i][0], right[j][0])
            physical = tuple(top_menu(n, base, pair, pins, sign))
            for proposal in sorted(physical, key=lambda x: (x["serial_order"], x["tape"][-2:])):
                yield proposal, (i, j)


def top_trials(n, base, parents, pins, shared, sign):
    counters, near, opened = Counter(), {}, set()
    for proposal, parent_ranks in ranked_top(n, base, *parents, pins, sign):
        role_key = tuple((p["mark"], p["axes"], p["losses"], p["ancestors"], p["cuts"]) for p in proposal["parents"])
        key = (proposal["tape"], proposal["axes"], proposal["losses"], role_key)
        if key in opened:
            counters["reused_exact_top_spelling"] += 1
            continue
        if counters["opened_raw_spelling"] >= BOUNDS["raw_top_per_panel"]:
            counters["raw_cap_before_menu_end"] += 1
            break
        opened.add(key)
        counters["opened_raw_spelling"] += 1
        counters["tested_width_" + str(len(proposal["axes"]))] += 1
        signed = top_raw(n, base, proposal, shared)
        if not signed["passes"]:
            counters[signed["stage"]] += 1
            near.setdefault(signed["stage"], {"proposal": proposal, "detail": signed})
            continue
        counters["exact_signed_top"] += 1
        if not signed["width_above_both_parent_readings"]:
            counters["not_wider_than_both_parents"] += 1
            near.setdefault("not_wider_than_both_parents", {"proposal": proposal, "detail": signed})
            continue
        if counters["used_paid_budget"] >= BOUNDS["paid_top_per_panel"]:
            counters["raw_positive_after_paid_cap"] += 1
            continue
        counters["used_paid_budget"] += 1
        paid = controls(n, base, proposal["tape"], proposal["axes"], signed["signs"], signed["interventions"])
        if not paid["passes"]:
            counters[paid["stage"]] += 1
            near.setdefault(paid["stage"], {"proposal": proposal, "detail": summarize_refusal(paid)})
            continue
        kept = tuple({"physical_parent": asdict(parents[side][idx][0]), "signed": parents[side][idx][1], "paid": parents[side][idx][2]}
                     for side, idx in enumerate(parent_ranks))
        independent = verify(n, base, proposal, signed)
        return {"winner": {"proposal": proposal, "raw": signed, "paid": paid, "both_paid_parents": kept, "independent": independent},
                "counts": counters, "near": near, "menu_complete": False, "stop": "first_fully_controlled_top"}
    return {"winner": None, "counts": counters, "near": near,
            "menu_complete": not (counters["raw_cap_before_menu_end"] or counters["raw_positive_after_paid_cap"]), "stop": "attempt_bound"}


def replay_document(document, *, bindings=None):
    started = perf_counter()
    n, base, authorised = enrollment(document)
    ranked = tuple(rank_panels(authorised))
    candidates = ranked[:BOUNDS["signed_panels_per_roster"]]
    results, winner = [], None

    @lru_cache(maxsize=16)
    def cached_paid(branch, interventions, models):
        return controls(n, base, branch.moves, branch.axes, json.loads(models), dict(interventions))

    @lru_cache(maxsize=None)
    def projected_lower(axes):
        return original_projection_obstruction(base, axes)

    for candidate in candidates:
        begin = perf_counter()
        sources, pins, both_sealed_originals = load_case(candidate, n, base)
        row = {"rank": candidate["rank"], "case_id": candidate["case_id"], "family": candidate["family"], "raw_source_pins": candidate["signed_original_pins"],
               "complete_originals_from_screen": tuple(hex(w) for w in both_sealed_originals),
               "signed_actual_parent_outputs": sources[0].held_sign, "shared_public_original_and_value": candidate["shared_public"]}
        obstruction = projected_lower(tuple(sorted(pins)))
        if obstruction:
            results.append(row | {"outcome": "whole_measured_top_family_refused_by_lower_projection", "original_projection_certificate": obstruction,
                                  "applies_to_every_native_upper_with_the_frozen_measured_h": True, "seconds": perf_counter() - begin})
            continue
        parents_obstruction = tuple(projected_lower(tuple(name for name, _ in s.pins)) for s in sources)
        if any(parents_obstruction):
            results.append(row | {"outcome": "parent_measurement_refused_by_lower_projection", "parent_certificates": parents_obstruction,
                                  "seconds": perf_counter() - begin})
            continue
        unpaid = unavailable_root_payer(base, sources)
        if unpaid:
            results.append(row | {"outcome": "physical_root_payer_refusal", "first_refusal": unpaid, "seconds": perf_counter() - begin})
            continue
        left, a = parent_trials(n, base, sources[0], cached_paid)
        right, b = parent_trials(n, base, sources[1], cached_paid)
        row["parent_sides"] = (a, b)
        if not left or not right:
            results.append(row | {"outcome": "no_paid_parent_in_bound", "seconds": perf_counter() - begin})
            continue
        tops = top_trials(n, base, (left, right), pins, candidate["shared_public"], sources[0].held_sign)
        winner = tops["winner"]
        results.append(row | {"outcome": "paid_top" if winner else "no_paid_top_in_bound", "top": tops, "seconds": perf_counter() - begin})
        if winner:
            break
    return {"format": 1, "kind": "paid_depth_three_on_one_enrolled_lower", "roster_id": document["roster_id"], "n": n, "base_sha256": document["base_sha256"],
            "source_receipt": document["source_receipt"], "input_bindings": bindings, "upstream_counts": document["counts"],
            "limits": BOUNDS, "positive_signed_panels_supplied": len(ranked), "panels_in_bound": len(candidates),
            "evaluated_panels": len(results), "unopened_supplied_panels": len(ranked) - len(results),
            "terminal": "first_paid_top" if winner else "paid_upper_cap_or_exhaustion" if results else "no_signed_lower_positive",
            "paid_top": bool(winner), "results": results, "new_growth_draws": 0, "elapsed_seconds": perf_counter() - started,
            "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss, "equivalent_parent_receipts": str(cached_paid.cache_info())}


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--screen", type=Path, required=True)
    p.add_argument("--screen-seal", required=True)
    p.add_argument("--design-seal", required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    doc, bound = load_frozen(args.screen, args.screen_seal, args.design_seal)
    result = replay_document(doc, bindings=bound)
    data = gzip.compress((json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n").encode(), mtime=0)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as fh:
        fh.write(data)
    print(json.dumps({"artifact": str(args.output), "sha256": sha(data), "n": result["n"], "terminal": result["terminal"],
                      "paid_top": result["paid_top"], "evaluated_panels": result["evaluated_panels"],
                      "elapsed_seconds": result["elapsed_seconds"], "peak_rss_kib": result["peak_rss_kib"]}, separators=(",", ":")))


if __name__ == "__main__":
    main()
