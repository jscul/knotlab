"""Test the actual birth-58 payer's possible thirds on its fixed predecessor."""

from collections import Counter
from copy import deepcopy
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
FAMILY = Path(TICKET) / f"{TICKET}-E001_free"
CODE = Path("experiments") / FAMILY
ARCHIVE = Path("artifacts") / FAMILY / "streams/stream-6"
CODE_SEAL = "17c282c92c951e26be6905d76462f1bc7c4ad46f"
RUN_SEAL = "c35ee4534c1badeaa9ecb8d5e8bd1fcae1f826d7"
GATE_SEAL = "ee2fc34449ec51180e75f15ff77536f7277bbc32"
GATE_CODE = Path("research/FROM-UNSELECTED-LAYERS-20261205-001/repeat_offers/check.py")
AGE = 58
PAYER = (6, 15)
ACTUAL_THIRD = 44


def need(value, message):
    if not value:
        raise ValueError(message)


def compact(value):
    return json.dumps(value, separators=(",", ":")).encode("ascii")


def digest(value):
    return sha256(compact(value)).hexdigest()


def sealed(seal, path):
    raw = check_output(["git", "show", f"{seal}:{path.as_posix()}"], cwd=ROOT)
    return raw, {"path": path.as_posix(), "seal": seal, "sha256": sha256(raw).hexdigest()}


def module(name, seal, path):
    raw, reference = sealed(seal, path)
    working = ROOT / path
    need(working.read_bytes() == raw, f"The inherited {path} differs from its seal")
    spec = spec_from_file_location(name, working)
    item = module_from_spec(spec)
    spec.loader.exec_module(item)
    return item, reference


def prefix(physical, reading, gate):
    fixed = physical.fixed()
    k_raw, k_ref = sealed(RUN_SEAL, ARCHIVE / "K.json")
    n_raw, n_ref = sealed(RUN_SEAL, ARCHIVE / "N.json")
    k = json.loads(k_raw)
    offset = fixed["reference"]["birth"]
    count = AGE - offset
    laws = [tuple(law) for law in gate.prefix_array(n_raw, "births", count)]
    events = gate.prefix_array(n_raw, "accepted_events", count)
    reached = k["terminal_local_birth"]
    need(k["group"] == 6 and k["terminal_absolute_birth"] == 46 and k["origin"] == fixed["reference"]
         and k["births"] == list(map(list, laws[:reached])) and k["accepted_events"] == events[:reached],
         "The two sealed parts identify different actual prefixes or repeats")

    # The stopped N tape contains later births. Decode only through the actual
    # 58 offer, and replay the source only to the fixed predecessor at 57.
    actual_event = events[-1]
    draw = actual_event["raw_draw"]
    last_raw = gate.prefix_array(n_raw, "raw", draw)[-1]
    need(last_raw == [draw, count, list(PAYER), ACTUAL_THIRD, list(laws[-1]), "accepted", actual_event["gate_reason"]]
         and actual_event["birth"] == AGE and actual_event["absolute_birth"] == AGE,
         "The nominated actual b58 payer or third differs from its raw tape")

    state = reading.start(fixed["base"], fixed["births"], fixed["events"])
    stage = fixed["stage"]
    for age, (law, event) in enumerate(zip(laws[:-1], events[:-1], strict=True), offset + 1):
        stage += (law,)
        state.observe(age, law, stage, offer=event)
    need(state.stage == stage and state.N is None and len(state.births) == AGE - 1 and state.K["birth"] == 46
         and digest(stage + (laws[-1],)) == actual_event["stage_sha256"], "The source does not replay to the sealed birth-57 state")
    need(state.request_seen is not None and state.request_seen["birth"] == 26
         and tuple(state.request_seen["payer"]) == (13, 21), "The frozen lower comparison follows another request")
    refs = {"fixed_formation": fixed["reference"], "repeat_tape": k_ref, "tape_through_actual_offer": n_ref}
    return state, actual_event, refs


def syntax(stage, third):
    knot = tuple(sorted((*PAYER, third)))
    if third in PAYER:
        return knot, "third_repeats_payer_name"
    if knot in stage:
        return knot, "already_written"
    return knot, "unwritten"


def candidate(state, gate, actual_event, third):
    began = perf_counter()
    before = state.stage
    next_fresh = 1 + max(map(max, before))
    knot, disposition = syntax(before, third)
    is_actual = third == ACTUAL_THIRD
    row = {"third": third, "knot": knot, "syntax": disposition,
           "fresh_third": third == next_fresh, "actual_control": is_actual}
    if disposition != "unwritten":
        return row, None, perf_counter() - began

    stage = before + (knot,)
    gate_names = list(range(1 + max(map(max, stage))))
    verdict, gate_models = gate.native_gate(stage, gate_names)
    row["physical_gate"] = verdict
    if not verdict["passes"]:
        need(not is_actual, "The physically accepted actual control failed the complete 6/8 gate")
        return row, None, perf_counter() - began

    payers = [i for i, held in enumerate(before) if set(PAYER) < set(held)]
    offer = actual_event if is_actual else {
        "birth": AGE, "absolute_birth": AGE, "local_birth": AGE - state.M["birth"], "birth_offset": state.M["birth"],
        "raw_draw": None, "held_pair": list(PAYER), "third": third, "knot": list(knot), "verdict": "accepted",
        "gate_reason": "static_6_8_check", "payer_roster_indices": payers, "stage_sha256": digest(stage),
    }
    need(payers and payers == offer["payer_roster_indices"], "The same fixed pair does not have its actual donors")
    # Make each comparison at the same saved prefix. Never run a proposer or
    # pass any later birth to the reader. The copied reader owns this append.
    fork = deepcopy(state)
    old_counts = fork.counts.copy()
    start_rows = len(fork.intermediate_attempts)
    mark = fork.observe(AGE, knot, stage, offer=offer)
    payments, _ = fork._at_N_payments(AGE)
    attempts = fork.intermediate_attempts[start_rows:]
    gained = {key: fork.counts[key] - old_counts[key] for key in fork.counts if key.startswith("N_")}
    row.update(payer_roster_indices=payers, appended_stage_sha256=digest(stage), payment_route=payments["route"],
               paid_arms_using_payer=payments["actual_pair_at_endpoint"], all_ancestral_payments=payments["passes"],
               panels_tested=gained.get("N_direct_panels", 0), exact_attempts=attempts, marked=mark)
    if mark or is_actual:
        gate.cover_check(stage, gate_names, gate_models)
        certificate = {"physical_cover_hex": list(map(hex, gate_models)), "ancestral_payments": payments}
        if mark:
            certificate["signed_and_paid_origin"] = fork.origin()
    else:
        certificate = None
    need(state.stage == before and len(state.births) == AGE - 1 and state.N is None,
         "Scoring one candidate mutated the shared actual prefix")
    return row, certificate, perf_counter() - began


def compact_attempt(row):
    return {"holder": row["holder"], "slot": row["slot"], "axes": row["axes"],
            "words": row["words"], "canonical": row["canonical"],
            "all_survive": row["all_survive"], "raw_ancestral": row["raw_ancestral"], "raw_full": row["raw_full"],
            "original_supports": [[x["before_lost"], x["after_sibling_on_same_original"]] for x in row["original_supports"]],
            "literal_cuts": {k: [value["restores"], value["only_Q"]] for k, value in row["cuts"].items()},
            "all_ancestral_payments": row["payments"]["passes"], "first_failure": row["first_failure"],
            "matched_fresh_pair": row.get("matched_local", {}).get("passes"), "fully_qualified": row["passes"]}


def run(*, first=None):
    began = perf_counter()
    physical, physical_ref = module("_b58_frozen_physical", CODE_SEAL, CODE / "physical.py")
    reading, reader_ref = module("_b58_frozen_reader", CODE_SEAL, CODE / "reading.py")
    gate, gate_ref = module("_b58_exact_physical_gate", GATE_SEAL, GATE_CODE)
    state, actual, refs = prefix(physical, reading, gate)
    before = state.stage
    width = 1 + max(map(max, before))
    need(set().union(*before) == set(range(width)) and any(set(PAYER) < set(knot) for knot in before),
         "The actual proposer has a different existing-name clock or payer support")
    thirds = list(range(width + 1))
    if first is not None:
        thirds = thirds[:first]
    replay_seconds = perf_counter() - began
    all_rows, certificates, timings = [], {}, []
    for third in thirds:
        row, proof, seconds = candidate(state, gate, actual, third)
        all_rows.append(row)
        timings.append({"third": third, "seconds": seconds})
        if proof:
            certificates[third] = proof

    all_attempts = [compact_attempt(attempt) | {"third": row["third"]} for row in all_rows for attempt in row.get("exact_attempts", ())]
    counts = {"available_third_names": len(thirds), "syntax_repeats": dict(Counter(row["syntax"] for row in all_rows if row["syntax"] != "unwritten")),
              "unwritten_triples_tested": sum("physical_gate" in row for row in all_rows),
              "physical_legal_thirds": sum(row.get("physical_gate", {}).get("passes", False) for row in all_rows),
              "legal_thirds_with_all_ancestral_payments": sum(row.get("all_ancestral_payments", False) for row in all_rows),
              "panels_tested": sum(row.get("panels_tested", 0) for row in all_rows), "exact_loss_panels": len(all_attempts),
              "full_sibling_panels": sum(row["all_survive"] for row in all_attempts),
              "raw_ancestral_panels": sum(row["raw_ancestral"] for row in all_attempts),
              "raw_full_panels": sum(row["raw_full"] for row in all_attempts),
              "raw_full_and_ancestral_paid_panels": sum(row["raw_full"] and row["all_ancestral_payments"] for row in all_attempts),
              "matched_fresh_pair_panels_reached": sum(row["matched_fresh_pair"] is not None for row in all_attempts),
              "qualified_panels": sum(row["fully_qualified"] for row in all_attempts)}
    if first is None:
        control = all_rows[ACTUAL_THIRD]
        reading_controls = [attempt for attempt in all_attempts if attempt["third"] == ACTUAL_THIRD and tuple(attempt["axes"]) == (3, 4, 44, 25)]
        need(len(reading_controls) == 1 and reading_controls[0]["all_survive"]
             and reading_controls[0]["original_supports"] == [[12, 12], [12, 12]]
             and reading_controls[0]["all_ancestral_payments"] and not reading_controls[0]["raw_ancestral"]
             and reading_controls[0]["first_failure"] == "raw_ancestral_restore_or_reimpose_failed",
             "The actual third does not reproduce the recorded signed near miss")
    else:
        control = None
    summary = {"scope": "post-run static check at one actual held pair", "proposal_rng_draws": 0, "later_births": 0,
               "absolute_predecessor": AGE - 1, "stage_sha256": digest(before), "N_slot": AGE, "held_pair": PAYER,
               "actual_third": ACTUAL_THIRD, "fresh_third": width, "references": refs,
               "code": {"physical": physical_ref, "registered_reader": reader_ref, "whole_stage_check": gate_ref},
               "counts": counts, "legal_thirds": [row["third"] for row in all_rows if row.get("physical_gate", {}).get("passes")],
               "qualified_thirds": [row["third"] for row in all_rows if row.get("marked")],
               "actual_third_control": None if control is None else {"physical_gate": control["physical_gate"],
                   "all_ancestral_payments": control["all_ancestral_payments"], "marked": control["marked"]},
               "exact_panels": all_attempts}
    evidence = {"rows": all_rows, "certificates": certificates}
    measured = {"prefix_replay_s": replay_seconds, "thirds": timings, "elapsed_s": perf_counter() - began}
    return summary, evidence, measured


def main():
    summary, evidence, measured = run()
    data = compact(evidence) + b"\n"
    summary["detailed_evidence_sha256"] = sha256(data).hexdigest()
    output, ledger = HERE / "result.json", HERE / "evidence.json.gz"
    if output.exists() or ledger.exists():
        need(json.loads(output.read_bytes())["evidence"] == json.loads(compact(summary))
             and gzip.decompress(ledger.read_bytes()) == data, "The saved static result differs on replay")
    else:
        ledger.write_bytes(gzip.compress(data, mtime=0))
        output.write_bytes(compact({"evidence": summary, "timing": measured}) + b"\n")
    print(json.dumps({"counts": summary["counts"], "legal_thirds": summary["legal_thirds"],
                      "qualified_thirds": summary["qualified_thirds"], "exact_panels": summary["exact_panels"],
                      "prefix_replay_s": measured["prefix_replay_s"], "elapsed_s": measured["elapsed_s"]}, indent=2))


if __name__ == "__main__":
    main()
