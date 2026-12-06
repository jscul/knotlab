"""Audit only those fresh proposals recorded in the released B389 tapes."""

from hashlib import sha256
from subprocess import run

from origin389 import ACTUAL_END, BEFORE_SHA, CAP, GROUPS, INCUMBENT_GROUP, MARK, PARENT_SEAL, ROOT, SLOTS
from origin389 import STAGE_SHA, TICKET, TIP_RECEIPT, b387_path, digest, git_bytes, read_at, require, scheduled
from chronology370 import replay
from replay385 import equal
from source_parent import array_prefix


FAMILY = f"{TICKET}/{TICKET}-E001_free"
ARTIFACTS = f"artifacts/{FAMILY}"


def path(group, piece):
    return f"{ARTIFACTS}/streams/stream-{group}/{piece}.json" + (".gz" if piece == "readings" else "")


def frozen_inputs(design, code, science):
    for left, right in ((design, code), (code, science)):
        run(["git", "merge-base", "--is-ancestor", left, right], cwd=ROOT, check=True)
    contract = read_at(design, f"experiments/{FAMILY}/contract.json")
    require(contract["status"] == "Frozen" and contract["input_revision"] == PARENT_SEAL,
            "The release changes the source of the independently tested licensed tip")
    equal(contract["schedule"], {"fixed_through": MARK, "first_new": MARK + 1, "last_new": MARK + CAP,
                                 "proposal_seeds": [scheduled(i) for i in GROUPS], "primary_replacement_slots": SLOTS,
                                 "old_third_probability": 0.9}, "frozen slots, seeds and age limits")
    for locator, expected in contract["input_sha256"].items():
        revision = design if locator == contract["preregistration"] else PARENT_SEAL
        require(sha256(git_bytes(revision, locator)).hexdigest() == expected, "A declared immutable source file changes its digest")
    return contract["input_sha256"]


def inherited(case, body):
    issued, proof = body["origin"], case["source_evidence"]
    raw = git_bytes(PARENT_SEAL, proof["physical_reference"])
    mother = read_at(PARENT_SEAL, b387_path(INCUMBENT_GROUP, "physical"))["origin"]
    require(issued["seal"] == issued["history_tape"]["seal"] == PARENT_SEAL
            and issued["history_tape"]["path"] == proof["physical_reference"]
            and sha256(raw).hexdigest() == issued["history_tape"]["sha256"]
            and issued["stream"] == INCUMBENT_GROUP and issued["history_seed"] == proof["independent_clock_59_through_64"]["seed"]
            and issued["recorded_births"] == issued["last_recorded_birth"] == ACTUAL_END
            and issued["licensed_births"] == 1 and issued["birth"] == MARK
            and issued["parent"] == mother and issued["history_raw_draws"] == 14 and issued["shared_upper_offers"] == 198
            and issued["history_raw_sha256"] == proof["actual_prefix_draws_sha256"]
            and issued["history_raw_counts"] == proof["actual_prefix_draws_counts"]
            and issued["actual_prefix_stage_sha256"] == BEFORE_SHA == digest(case["stage"][:-1])
            and body["whole_source_stage"] == issued["stage_sha256"] == STAGE_SHA == digest(case["stage"]),
            "The fresh tape mixes inherited RNG, 64 observed births, or the single licensed source")
    exp = issued["licensed_receipt"]
    require(exp["seal"] == PARENT_SEAL and exp["path"] == TIP_RECEIPT and exp["sha256"] == proof["sealed_summary_sha256"],
            "The licensed tip points to a different documented lawful comparison")
    origin = mother["parent"]
    formation = read_at(origin["seal"], origin["formation"]["path"])["accepted_events"]
    previous = mother["history_tape"]
    previous_blob = git_bytes(previous["seal"], previous["path"])
    kept = array_prefix(previous_blob.decode("ascii"), "accepted_events", 58 - len(formation))
    final_actual = array_prefix(raw.decode("ascii"), "accepted_events", ACTUAL_END - 58)
    tip = read_at(PARENT_SEAL, TIP_RECEIPT)["evidence"]["hypothetical_tip"]
    licensed = {**tip, "origin": "licensed_alternate", "drawn": False, "raw_draw": None, "local_birth": None,
                "birth_offset": None, "gate_reason": "licensed_whole_stage"}
    require(digest(formation + kept + final_actual + [licensed]) == issued["events_sha256"]
            and digest(final_actual) == proof["actual_prefix_events_sha256"],
            "The received event ledger treats a supplied law as a proposal or changes a prior birth")


def checked_trace(case, group, tape, stop):
    seed = scheduled(group)
    laws = tuple(map(tuple, tape["births"]))
    n = len(laws)
    require(tape["seed"] == stop["seed"] == seed and tape["group"] == stop["stream"] == group
            and stop["start"] == tape["birth_offset"] == MARK and tape["starting_accepted_position"] == 0
            and tape["resumed_from_sha256"] is None and tape["requested_local_cap"] == CAP and tape["requested_absolute_cap"] == MARK + CAP
            and 0 < n <= CAP and tape["terminal_birth"] == tape["terminal_local_birth"] == stop["new_births"] == n
            and stop["end"] == tape["terminal_absolute_birth"] == MARK + n,
            "The independent seed, local clock, or authorized physical stop differs")
    inherited(case, tape)
    if stop["winner"] is None:
        require(tape["stop"] == "cap" and tape["decision"] is None and n == CAP and stop["stop"] == "47_birth_cap",
                "A negative stream stops before or after its full cap")
    else:
        require(tape["stop"] == "observer" and tape["decision"] == stop["winner"] and stop["winner"]["birth"] == n + MARK
                and stop["stop"] == "provisional_primary", "An issued positive fails to stop before the subsequent draw")
    raw, cp = tape["raw"], tape["checkpoint"]
    events = tape["accepted_events"]
    require(tape["raw_columns"] == ["raw_draw", "accepted_position", "held_pair", "third", "knot", "verdict", "gate_reason"]
            and events == tape["new_accepted_events"] and len(events) == n, "The new write ledger includes an inherited birth or has another order")
    clock = replay(case["stage"], laws, raw, tape["refusals"], seed, 0.9)
    counts, choices = tape["counts"], clock["dispositions"]
    require(counts["raw_offers"] == len(raw) == stop["new_offers"] == clock["raw_draws"] and digest(raw) == tape["raw_sha256"]
            and counts["accepted_births"] == choices.get("accepted", 0) == n
            and counts["repeat_offers"] == choices.get("repeat", 0) and counts["rejected_offers"] == choices.get("rejected", 0)
            and stop["stage_sha256"] == tape["stage_sha256"] == clock["terminal_roster_sha256"] == digest(case["stage"] + laws)
            and digest(cp["rng_state"]) == cp["rng_state_sha256"] == clock["rng_state_sha256"]
            and digest(cp["gate_bank"]) == cp["gate_bank_sha256"] and cp["at_birth"] == n and cp["at_raw_draw"] == len(raw)
            and tape["accepted_gate_checks"]["individual_prefixes"]["prefixes_certified"] == n,
            "An exact row disposition, terminal roster, or stopped RNG state differs")
    payers = []
    selected = [r for r in raw if r[5] == "accepted"]
    for i, (law, event, row) in enumerate(zip(laws, events, selected, strict=True), 1):
        before = case["stage"] + laws[:i - 1]
        payer = tuple(event["held_pair"])
        donors = [j for j, k in enumerate(before) if set(payer) < set(k)]
        require(donors and donors == event["payer_roster_indices"] and event["birth"] == event["absolute_birth"] == MARK + i
                and event["local_birth"] == i and event["birth_offset"] == MARK and event["verdict"] == "accepted"
                and tuple(event["knot"]) == tuple(sorted((*payer, event["third"]))) == law
                and row == [event["raw_draw"], i, list(payer), event["third"], list(law), "accepted", event["gate_reason"]]
                and event["stage_sha256"] == digest(before + (law,)),
                "An accepted raw row has a different knot, actual payer, source indices, or chronological position")
        payers.append(payer)
    return laws, tuple(payers), clock | {"absolute_start": MARK, "absolute_end": MARK + n, "all_actual_payer_indices_checked": len(payers)}
