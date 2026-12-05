"""Replay the Git-sealed first-target event, offered words, and exact input census."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195

from referee import (ANCHOR_DRAWS, FOLLOWUP_SHA, FULL_INPUT_MASK, HERE, HISTORY_START, HOLDER, HORIZON, INPUTS, ORIGINALS, ROOT,
                     SEED, TICKET_ARTIFACT, admitted, atomic_record, compare_domains, exact, freedom, names, pins, prefix_gates,
                     projected_holder, require, restore_archived_rng, scan_prefix_masks, signed_twins, trigger_mechanism, verify_stop)
from rejections import raw_independent


FROZEN = "ef9f2d1bfa4373545b715f811c86c0a5a7cde7fb"
ARTIFACT = TICKET_ARTIFACT / (HERE.parent.name + "-E001_first_resolution")
RECORD = ARTIFACT / "stream/history.json"
RELEASE_ID = "RELEASE-SHARED-27-20261204-001"
BASELINE = ROOT / "artifacts" / RELEASE_ID / (RELEASE_ID + "-E001_endpoint_and_continuation") / "inputs/words.json.gz"
BASELINE_SHA = "104afd8f821a2d6c3e8190ebfcf5d1d74f99fa67e9bdd7014749ecb1862ddec9"


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True).stdout


def at_revision(path, revision, checksum=None, check_current=True):
    blob = git("show", f"{revision}:{path.relative_to(ROOT)}")
    require((checksum is None or sha256(blob).hexdigest() == checksum) and (not check_current or path.read_bytes() == blob),
            f"Sealed file differs from its supplied source: {path}")
    return blob


def linked(reference, revision):
    path = ROOT / reference["file"]
    raw = at_revision(path, revision, reference["sha256"])
    return json.loads(gzip.decompress(raw) if path.name.endswith(".gz") else raw)


def archive_result(revision, checksum):
    git("merge-base", "--is-ancestor", FROZEN, revision)
    record = json.loads(at_revision(RECORD, revision, checksum))
    for name, sha in record["source_hashes"].items():
        path = ROOT / name
        blob = at_revision(path, revision, sha, check_current=False)
        if path.name in ("contract.json", "preregistration.md"):
            require(blob == at_revision(path, FROZEN, check_current=False), "The experiment was changed after the contract freeze")
    _, base, births, origin = restore_archived_rng()
    full = exact.raw_knots(record["births"])
    require(record["starting_stage_sha256"] == origin["stage_sha256"] and exact.raw_knots(record["base"]) == base
            and full[:HISTORY_START] == births and (exact.stamp(base), exact.stamp(full), exact.stamp(base + full))
            == tuple(record[k] for k in ("base_sha256", "births_sha256", "stage_sha256")), "The ordered scored roster changes its sealed ancestor")
    ancestry = record["replayed_before_new_offers"]
    linked(ancestry["sealed_history"], revision)
    require((record["seed"], record["holder"], record["start_birth"], record["registered_cap"], tuple(record["targets"]), tuple(record["originals"]),
             ancestry["rng_origin_after_birth"], ancestry["raw_draws"], ancestry["accepted_births"], ancestry["sealed_history"]["sha256"])
            == (SEED, HOLDER, HISTORY_START, HISTORY_START + HORIZON, ORIGINALS, INPUTS, 875, ANCHOR_DRAWS, HISTORY_START - 875, FOLLOWUP_SHA),
            "The scored record uses the wrong seed, holder, word, cutoff or inherited raw clock")
    require(record["terminal_birth"] == len(full) and record["additional_accepted_births"] == len(full) - HISTORY_START,
            "The registered accepted-birth clock is inconsistent")
    return record, base, full


def check_timeline(record, base, full, revision):
    anchor = base + full[:HISTORY_START]
    extra = full[HISTORY_START:]
    actual = scan_prefix_masks(anchor, extra)
    labels = {"resolved": "fixed", "erased": "erased", "cap_open": "cap"}
    verify_stop(actual, extra, record["first_resolution"] or record["first_erasure"], labels[record["outcome"]])
    claim = linked(record["target_evidence"], revision)
    require((tuple(claim["targets"]), claim["holder"]) == (ORIGINALS, HOLDER)
            and len(claim["rows"]) == len(actual["signed_prefix_ledger"]), "The issued signed prefix ledger changes the registered inputs or coverage")
    for row, masks in zip(claim["rows"], actual["signed_prefix_ledger"], strict=True):
        index, width, panels = row
        stage = base + full[:index]
        require(index == masks[0] and width == max(names(stage)) + 1, "A signed prefix points to a different roster or width")
        for raw, expected, panel in zip(ORIGINALS, masks[1:], panels, strict=True):
            require(len(panel) == 2 and sum(1 << j for j, x in enumerate(panel) if x is not None) == expected,
                    "A saved signed model is missing or claims an impossible sign")
            for sign, h in enumerate(panel):
                if h is None:
                    continue
                state = int(h, 16)
                require(state >= 0 and state.bit_length() <= width and state & FULL_INPUT_MASK == raw
                        and (state >> HOLDER) & 1 == sign and all(admitted(state, k) for k in stage), "A supplied signed witness violates an actual law")
    missing = {(raw, sign) for raw, mask in zip(ORIGINALS, actual["endpoint"]["holder_sign_masks"], strict=True)
               for sign in (0, 1) if not mask & (1 << sign)}
    require(missing == {(r["original_input"], r["holder_value"]) for r in record["terminal_exclusions"]},
            "The filed list of terminal signed exclusions differs from independently solved false signs")
    target = actual["event"]
    require(record["event_knot"] == (list(target["knot"]) if target else None) and record["stopping_knot"] == list(full[-1])
            and record["target_masks_at_start"] == actual["signed_prefix_ledger"][0][1:]
            and record["target_masks_before"] == actual["signed_prefix_ledger"][-2][1:]
            and record["target_masks_after"] == actual["signed_prefix_ledger"][-1][1:], "The first accepted outcome is described incorrectly")
    gates = prefix_gates(anchor, extra, HISTORY_START)
    return {"independent_clock": actual, "whole_gate_and_accepted_prefixes": gates,
            "trigger_port_mechanism": trigger_mechanism(base + full[:-1], full[-1]) if target else None}


def finite_minimum(stage, initial_signed, minimum_baseline=13):
    """Find an exact lower and upper count for raw opposite copies at each still-open input."""
    # This uses a separate two-copy implementation from the earlier independent threshold study.
    anchor = ROOT / "research" / RELEASE_ID / "independent"
    import sys
    sys.path.insert(0, str(anchor))
    from companion_minimum import paired_formula
    sys.path.pop(0)
    cnf, selectors, right = paired_formula(stage)
    variables = tuple(selectors.values())
    top = max(variables)

    def at_most(raw, k):
        cardinal = CardEnc.atmost(lits=list(variables), bound=k, top_id=top, encoding=EncType.seqcounter)
        with Cadical195(bootstrap_with=cnf + cardinal.clauses) as solver:
            if not solver.solve(assumptions=pins(INPUTS, exact.as_word(raw, INPUTS))):
                return None
            positive = {lit for lit in solver.get_model() if lit > 0}
        left = sum(1 << x for x in range(len(right)) if x + 1 in positive)
        other = sum(1 << x for x, var in enumerate(right) if var in positive)
        changed = signed_twins((left, other), stage, HOLDER)
        require(left & FULL_INPUT_MASK == raw and changed.bit_count() <= k + 1, "The minimum's literal witness fails the two-copy bound")
        return [hex(left), hex(other)]

    result = []
    first_min = None
    for raw, signed in zip(ORIGINALS, initial_signed, strict=True):
        saved = [int(signed[str(bit)], 16) for bit in (0, 1)]
        upper = (saved[0] ^ saved[1]).bit_count() - 1
        lower = minimum_baseline
        require(upper >= lower, "A terminal raw pair would violate the archived 13-name lower bound")
        queries = []
        end = min(lower, upper)
        stable = None
        if first_min is not None:
            lower = end = first_min
        while stable is None:
            stable = at_most(raw, end)
            queries.append([end, stable is not None])
            if stable is None:
                lower = end + 1
                require(lower <= upper, "All bounds failed despite the explicit terminal witness")
                end = min(upper, lower + (lower - minimum_baseline))
        while lower < end:
            mid = (lower + end) // 2
            state = at_most(raw, mid)
            queries.append([mid, state is not None])
            if state is None:
                lower = mid + 1
            else:
                end, stable = mid, state
        require(not at_most(raw, end - 1), "A lower cardinality bound is satisfiable")
        first_min = end
        difference = int(stable[0], 16) ^ int(stable[1], 16)
        changed = [x for x in names(stage) if x != HOLDER and difference >> x & 1]
        require(len(changed) == end, "The purported optimal pair has a different literal Hamming count")
        fixed = pins(INPUTS, exact.as_word(raw, INPUTS))
        with Cadical195(bootstrap_with=cnf) as unrestricted:
            necessary = [x for x in changed if not unrestricted.solve(assumptions=fixed + (-selectors[x],))]
        result.append({"original_hex": f"0x{raw:07x}", "minimum_other_names_to_change": end,
                       "minimum_total_names_including_holder": end + 1, "proved_unsat_one_fewer": end - 1,
                       "witnesses": stable, "bound_queries": queries, "example_changed_other_names": changed,
                       "necessarily_changed_other_names": necessary})
    return result


def census(record, base, full):
    raw = BASELINE.read_bytes()
    require(sha256(raw).hexdigest() == BASELINE_SHA, "The archived 826 original identities differ")
    saved = json.loads(gzip.decompress(raw))
    initial = {row[0]: row[3][-1][0] for row in saved}
    old, before, end = (projected_holder(roster, HOLDER) for roster in (base + full[:HISTORY_START], base + full[:-1], base + full))
    require({w: mask for w, mask in initial.items() if mask} == old and before.keys() <= old.keys() and end.keys() <= before.keys(),
            "The endpoint census resurrects an original input or starts from a different fixed roster")
    rows = [[w, old.get(w, 0), before.get(w, 0), end.get(w, 0)] for w in sorted(initial)]
    cells = dict(sorted(Counter((str(a), str(b), str(c)) for _, a, b, c in rows).items()))
    matrices = {"actual_1476_to_endpoint": compare_domains(old, end), "immediate_last_law": compare_domains(before, end)}
    decisions = freedom(base + full, end)
    minima = None
    if record["outcome"] == "cap_open":
        ledger = scan_prefix_masks(base + full[:HISTORY_START], full[HISTORY_START:])
        minima = finite_minimum(base + full, ledger["endpoint"]["complete_signed_states"])
    return {"starting_original_identities": len(initial), "all_original_rows": rows,
            "complete_four_columns": ["original_word", "at_1476_mask", "before_last_accepted_birth", "at_endpoint"],
            "joint_transition_counts": [[*key, n] for key, n in cells.items()], "summaries": matrices,
            "terminal_solo": {"open_words": decisions["open_inputs"], "all_other_names_held_fixed": decisions["solo_inputs"],
                              "remaining_joint_original_words": [x["raw_input"] for x in decisions["companion_inputs"]]},
            "still_open_target_minimum_change_diagnostic": minima}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("clock", "offers", "words"))
    parser.add_argument("seal")
    parser.add_argument("sha256")
    parser.add_argument("--refusals", type=Path)
    parser.add_argument("--strict-offer-gates", action="store_true")
    args = parser.parse_args()
    record, base, full = archive_result(args.seal, args.sha256)
    if args.phase == "clock":
        result = check_timeline(record, base, full, args.seal)
    elif args.phase == "words":
        result = census(record, base, full)
    else:
        if args.refusals is None:
            archived = linked(record["refusal_witnesses"], args.seal)
            require(archived["source_raw_trace"] == record["raw_offers"], "The refusal file refers to a different raw trace")
        else:
            archived = json.loads(args.refusals.read_bytes())
        refs = {r["raw_draw"]: r for r in archived["refusals"]}
        require(len(refs) == len(archived["refusals"]), "A supplied refusal certificate repeats its raw draw")
        result = raw_independent(full[HISTORY_START:], linked(record["raw_offers"], args.seal), refs, args.strict_offer_gates)
        require(result["current_draw_counts"] == record["new_counts"], "The primary history declares different draw counts")
        if args.refusals is None:
            require(result["all_refusal_checks_by_independent_route"].get("recorded_projection_checked", 0) == record["new_counts"]["rejected_offers"],
                    "The sealed refusal certificate file does not cover every rejected offer")
    receipt = HERE / (args.phase + ".json")
    atomic_record(receipt, {"terminal_seal": args.seal, "terminal_sha256": args.sha256, "independent": result})
    print(receipt)


if __name__ == "__main__":
    main()
