"""Replay only the sealed terminal prefix of the remaining birth-25 offers."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from subprocess import run
import sys
from time import perf_counter

from survival import (HERE, OLD_DESIGN, ORIGINAL_MASK, PREVIOUS, ROOT, fixed_parent_obstruction,
                      historic_fixture, old_archive, planted_fixture, word_qualification)

sys.path.insert(0, str(PREVIOUS))
from gate_census import ExactGate, require
from paid import PaidAudit
from readings import Project, WORDS, axes_catalogue, canonical, static_omissions
from replay import digest, git_bytes, offered, physical_donors, read_at, sibling_witnesses, strict_proofs
sys.path.pop(0)


SCOPE = "SURVIVING-INPUT-25-20261205-001"
FAMILY = f"{SCOPE}/{SCOPE}-E001_fixed_input"
RESULT = f"artifacts/{FAMILY}/result.json"
FIRST = 835


def gated_inputs(freeze, implementation, issued):
    for first, second in ((freeze, implementation), (implementation, issued)):
        run(["git", "merge-base", "--is-ancestor", first, second], cwd=ROOT, check=True)
    git_bytes(freeze, f"research/{SCOPE}/preregistration.md")
    contract = read_at(freeze, f"experiments/{FAMILY}/contract.json")
    files = contract["input_sha256"]
    for path, digest in files.items():
        received = git_bytes(contract["input_revision"], path)
        require(sha256(received).hexdigest() == digest, f"A frozen source digest does not match: {path}")
    return files


def decorate_raw_restorations(outcomes):
    for signed in outcomes["signed"].values():
        for row in signed.values():
            for key in ("restore_state_hex", "bypass_state_hex"):
                if key in row:
                    row[key.replace("state_hex", "starting_input_hex")] = hex(int(row[key], 16) & ORIGINAL_MASK)


def replay(freeze, implementation, issued, end_rank, result_sha=None):
    tick = perf_counter()
    require(FIRST <= end_rank <= 2508, "The supplied stop exceeds the authorized suffix")
    primary = read_at(issued, RESULT, result_sha)
    inputs = gated_inputs(freeze, implementation, issued)
    base, births, real, private, old_inputs = old_archive(OLD_DESIGN)
    before = real["A"]
    menu, inventory = offered(base, births)
    baseline_axes = axes_catalogue()
    with Project(before) as check:
        initial_words = {axis: list(check.table(axis)) for axis in baseline_axes}
    parent_gate = ExactGate(before)
    cases = []
    losses = []
    paid = None
    winner = None
    counts = Counter()
    for proposal in menu[FIRST - 1:end_rank]:
        law = proposal["knot"]
        gate = parent_gate.probe(law)
        row = {**proposal, "gate": gate}
        cases.append(row)
        counts["scanned_offers"] += 1
        counts["total_funding_aliases"] += len(proposal["payers"])
        if not gate["passes"]:
            counts["refused_offers"] += 1
            continue
        counts["lawful_offers"] += 1
        counts["lawful_funding_aliases"] += len(proposal["payers"])
        after = before + (law,)
        masks = []
        with Project(before) as prior, Project(after) as latest:
            for i, axes in enumerate(baseline_axes):
                allowed = latest.table(axes)
                masks.append(sum(1 << int(value, 2) for value in allowed))
                counts["quartet_reads"] += 1
                tag = ("not_free_before" if tuple(initial_words[axes]) != WORDS else "still_free" if len(allowed) == len(WORDS)
                       else "new_canonical_knot" if canonical(allowed) else "constrained_proper_projection")
                counts[tag] += 1
                if tag != "new_canonical_knot":
                    continue
                for lost in (word for word in WORDS if word.startswith("0") and word not in allowed):
                    counts["canonical_complementary_losses"] += 1
                    slot = i % 4
                    current = {"rank": row["rank"], "knot": law, "reading_index": i, "axes": axes, "holder": axes[slot],
                               "replaced_slot": slot, "post": list(allowed), "smaller_lost": lost,
                               "witnesses": sibling_witnesses(prior, latest, axes, lost, slot, law),
                               "static_donor_effects": physical_donors(row)}
                    losses.append(current)
                    causal = static_omissions(before, base, births, law, axes, lost)
                    decorate_raw_restorations(causal)
                    current["causal"] = causal
                    counts[f"restoring_cuts_{causal['restoring_static_cuts']}"] += 1
                    counts[f"exclusive_old_quartet_restoring_cuts_{causal['all_restorations_use_old_q_on_cuts']}"] += 1
                    resolution = word_qualification(before, after, axes, slot, lost)
                    current["same_input"] = resolution
                    counts["same_input_resolution_for_canonical_loss"] += resolution["both_signs_match_at_fixed_input"]
                    if not causal["qualifies_for_paid_check"]:
                        continue
                    counts["strict_raw_candidates"] += 1
                    current["strict_actual_proofs"] = strict_proofs(real, law, axes, lost)
                    counts["strict_raw_candidates_failing_survival"] += not resolution["both_signs_match_at_fixed_input"]
                    counts["candidates_reaching_paid_check"] += 1
                    if paid is None:
                        paid = PaidAudit(base, births)
                        require(paid.controls == private, "The inherited comparison changed its five paid stages")
                    current["paid"] = paid.compare(row, axes, lost)
                    if current["paid"]["passes"] and resolution["both_signs_match_at_fixed_input"]:
                        winner = current
                        break
                if winner is not None:
                    break
        row["exact_reading_masks"] = masks
        if winner is not None:
            break
    return {
        "register_revision": freeze, "implementation_revision": implementation, "science_revision": issued,
        "scientific_inputs_sha256": inputs, "historical_inputs_sha256": old_inputs,
        "selected_result_canonical_sha256": digest(primary), "requested_last_original_rank": end_rank,
        "parent_stage_sha256": digest(before), "syntax_bound": inventory, "actual_first_rank": FIRST,
        "actual_last_rank": cases[-1]["rank"], "checked_offer_prefix": cases, "counts": dict(counts),
        "baseline_axes": [{"axes": axis, "allowed": words} for axis, words in initial_words.items()],
        "canonical_losses": losses, "winner": winner, "known_failure_rank834": historic_fixture(), "planted_positive": planted_fixture(),
        "fixed_parent_twin_check_at_two_necessary_retained_words": fixed_parent_obstruction(before),
        "gate_complete_state_bank": [hex(s) for s in parent_gate.states], "runtime_s": round(perf_counter() - tick, 3),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze", required=True)
    parser.add_argument("--implementation", required=True)
    parser.add_argument("--seal", required=True)
    parser.add_argument("--rank", type=int, required=True)
    parser.add_argument("--sha256")
    args = parser.parse_args()
    result = replay(args.freeze, args.implementation, args.seal, args.rank, args.sha256)
    (HERE/"suffix_replay.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(json.dumps({k: result[k] for k in ("actual_first_rank", "actual_last_rank", "counts", "runtime_s")}, indent=2))
