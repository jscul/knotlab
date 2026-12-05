"""Independent exact replay of one raw stream and two fixed original inputs."""

import argparse
from collections import Counter
from pathlib import Path
import sys

from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = ROOT / "research/RELEASE-SHARED-27-20261204-001/independent"
sys.path.insert(0, str(PRIOR))
from endpoint import INPUTS, atomic_record, compare_domains, exact, projected_holder, projected_port, require, signed_twins
from selection_audit import match_trace_row, prefix_gates
from semantic_gate import OfferGate, admitted, clauses, model, names, pins
from stream import HOLDER, Stream, restore_draws
from terminal import FOLLOWUP_SHA, checked_attachment, freedom, load_terminal
sys.path.pop(0)


HISTORY_START = 1476
HORIZON = 600
ORIGINALS = (0x000AFFD, 0x7FF5002)
FULL_INPUT_MASK = (1 << len(INPUTS)) - 1
SEED = 202612040800920
ANCHOR_DRAWS = 2321
SCOPE = HERE.parent.name
TICKET_ARTIFACT = ROOT / "artifacts" / SCOPE


def restore_archived_rng():
    marker, record, base, marked, births = load_terminal()
    require(record["terminal_birth"] == len(births) == HISTORY_START and marker["branch_seed"] == SEED
            and marker["branch_rng_started_after"] == 875 and marker["milestone_birth"] == 876
            and record["determined_at"] is None and record["use"] is None,
            "The resumption does not use the sealed conditioned first-draw branch")
    stream = Stream(base + marked[:-1], SEED)
    first = stream.draw()
    require(first.knot == marked[-1] and not first.repeat and first.omits_27_at_126, "The archived first raw draw differs")
    state = stream.rng.getstate()
    require([state[0], list(state[1]), state[2]] == marker["fallback_selection"]["rng_state_after_first_draw"],
            "The reconstructed selected stream is offset even before the archived milestone")
    stream.accept(first)
    trace = checked_attachment(record["ordered_post_milestone_offers"])
    require((trace["seed"], trace["raw_offset"], trace["last_preceding_accepted_birth"], len(trace["rows"]))
            == (SEED, 1, 876, ANCHOR_DRAWS - 1) and trace["raw_sha256_compact_json"] == exact.stamp(trace["rows"]),
            "The preceding raw trace does not restore the exact seed and archive offset")
    dispositions = Counter()
    suffix = births[len(marked):]
    for i, offer, verdict, matched in restore_draws(stream, suffix, len(trace["rows"])):
        next_birth = len(marked) + matched + (verdict != "accepted")
        match_trace_row(i + 1, next_birth, offer, verdict, trace["rows"][i - 1])
        dispositions[verdict] += 1
    require(tuple(stream.roster) == base + births and exact.stamp(stream.roster) == record["stage_sha256"]
            and len(names(stream.roster)) == 577 and (126, 324, 514) not in stream.written,
            "The replay does not end at the actual untouched endpoint")
    info = {"raw_offers_consumed_from_875": ANCHOR_DRAWS, "saved_raw_trace_rows_replayed_after_876": len(trace["rows"]),
            "after_876_decisions": dict(dispositions), "stage_sha256": record["stage_sha256"], "source_sha256": FOLLOWUP_SHA,
            "current_rng_state_sha256": exact.stamp(stream.rng.getstate())}
    return stream, base, births, info


def fixed_input_mask(solver, original):
    fixed = pins(INPUTS, exact.as_word(original, INPUTS))
    states = {}
    for sign in (0, 1):
        if solver.solve(assumptions=fixed + pins((HOLDER,), str(sign))):
            states[sign] = model(solver)
    return sum(1 << bit for bit in states), states


def compare_two_words(solver, stage, validate_models=True):
    statuses = [fixed_input_mask(solver, word) for word in ORIGINALS]
    masks = [row[0] for row in statuses]
    require(masks[1] == (masks[0] & 1) * 2 + (masks[0] >> 1), "Complementary original inputs have incompatible holder masks")
    if validate_models:
        for word, (_, states) in zip(ORIGINALS, statuses, strict=True):
            for sign, state in states.items():
                require((state & FULL_INPUT_MASK) == word and (state >> HOLDER) & 1 == sign
                        and all(admitted(state, law) for law in stage), "An independent completion violates its entire signed prefix")
    return masks, [{str(sign): hex(state) for sign, state in row[1].items()} for row in statuses]


def scan_prefix_masks(anchor, suffix):
    """Check all four independent signed pins at each recorded accepted prefix."""
    require(len(suffix) <= HORIZON, "The observed suffix exceeds the registered 600 accepted births")
    stage = list(anchor)
    compact, target = [], None
    identities = [f"0x{word:07x}" for word in ORIGINALS]
    previous_snapshot = None
    with Cadical195(bootstrap_with=list(clauses(anchor))) as solver:
        for offset in range(len(suffix) + 1):
            birth = HISTORY_START + offset
            if offset:
                law = suffix[offset - 1]
                introduced = set(law) - set(names(stage))
                for clause in clauses((law,)):
                    solver.add_clause(clause)
                stage.append(law)
            masks, evidence = compare_two_words(solver, stage)
            current = {"birth": birth, "holder_sign_masks": masks, "complete_signed_states": evidence}
            if not offset:
                require(masks == [3, 3], "The fixed original pair is not both open at the sealed start")
                initial = current
            else:
                require(not any(new & ~old for old, new in zip(compact[-1][1:], masks, strict=True)),
                        "A later law restored an earlier unavailable target sign")
                if masks != [3, 3]:
                    require(target is None and not introduced, "An event occurred after a previous stop, or a one-fresh-third birth lost an older assignment")
                    label = "erased" if masks == [0, 0] else "fixed"
                    target = {"birth": birth, "type": label, "knot": law, "contains_holder": HOLDER in law,
                              "includes_original_distinction": bool(set(law) & set(INPUTS)), "holder_masks_before": compact[-1][1:],
                              "holder_masks_after": masks, "previous_signed_states": previous_snapshot["complete_signed_states"]}
            compact.append([birth, *masks])
            previous_snapshot = current
    return {"target_original_hex": identities, "initial_signed_states": initial, "event": target, "endpoint": current,
            "signed_prefix_ledger": compact, "signed_queries": 4 * len(compact), "signed_ledger_sha256": exact.stamp(compact)}


def verify_stop(trace, suffix, declared, label):
    seen = trace["event"]
    require(0 < len(suffix) <= HORIZON, "The continuation must account for at least one accepted birth")
    if seen is None:
        require(declared is None and label == "cap" and len(suffix) == HORIZON, "The job stopped without an observed event or the registered 600 births")
    else:
        require((seen["birth"], seen["type"]) == (declared, label) and seen["birth"] == HISTORY_START + len(suffix),
                "The reported stop is not the first accepted fixing or erasure")


def signed_triple_words(laws, law):
    out = []
    with Cadical195(bootstrap_with=list(clauses(laws))) as solver:
        for word in ORIGINALS:
            given = pins(INPUTS, exact.as_word(word, INPUTS))
            for sign in (0, 1):
                options = {}
                for port in exact.ALL3:
                    if solver.solve(assumptions=given + pins((HOLDER,), str(sign)) + pins(law, port)):
                        state = model(solver)
                        require(state & FULL_INPUT_MASK == word and (state >> HOLDER) & 1 == sign
                                and exact.as_word(state, law) == port and all(admitted(state, k) for k in laws),
                                "A conditional trigger table has an invalid full state")
                        options[port] = hex(state)
                out.append({"original_hex": f"0x{word:07x}", "holder_sign": sign, "conditional_words": options})
    return out


def trigger_mechanism(previous, law):
    after = previous + (law,)
    old, new = signed_triple_words(previous, law), signed_triple_words(after, law)
    for pre, done in zip(old, new, strict=True):
        require(set(done["conditional_words"]) == set(pre["conditional_words"]) & set(exact.NAE3),
                "The claimed causal change is not exactly the projection through this NAE law")
    raw_before, raw_after = projected_port(previous, law), projected_port(after, law)
    require(tuple(raw_before) == exact.ALL3 and tuple(raw_after) == exact.NAE3, "The trigger lacks the registered raw table transition")
    return {"trigger": law, "contains_holder": HOLDER in law, "earlier_signed_tables": old, "resulting_signed_tables": new,
            "raw_before": raw_before, "raw_after": raw_after, "canonical_knot": exact.canonical(law, exact.NAE3)}


def calibrate():
    _, base, births, archive = restore_archived_rng()
    initial = scan_prefix_masks(base + births, ())
    require(initial["event"] is None and initial["endpoint"]["holder_sign_masks"] == [3, 3], "Archive calibration failed")
    atomic_record(HERE / "baseline.json", {"archive_rng_replay": archive, "independent_baseline": initial})
    print(HERE / "baseline.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("calibrate",))
    parser.parse_args()
    calibrate()
