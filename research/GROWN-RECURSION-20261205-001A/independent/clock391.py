"""Authenticate the two licensed writes and independently replay released raw proposals."""

from functools import cache
from hashlib import sha256
from subprocess import run

from origin391 import (
    BEFORE_SHA, CAP, GROUPS, INCUMBENT_GROUP, MARK, PARENT_SEAL, ROOT, SLOT, STAGE_SHA,
    TICKET, TIP_RECEIPT, Y, b389_path, digest, fork_65, git_bytes, read_at, require, scheduled,
)
from clock389 import inherited as inherited65
from origin389 import PARENT_SEAL as B387_CLOSURE, STAGE_SHA as STAGE65, TIP_RECEIPT as TIP65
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
            "The frozen executable and results must derive from the registered immutable source")
    equal(contract["schedule"], {"fixed_through": MARK, "first_new": MARK + 1, "last_new": MARK + CAP,
                                 "proposal_seeds": [scheduled(i) for i in GROUPS], "primary_replacement_slots": [SLOT],
                                 "old_third_probability": 0.9}, "frozen slot, seeds and age limits")
    for locator, expected in contract["input_sha256"].items():
        revision = design if locator == contract["preregistration"] else PARENT_SEAL
        require(sha256(git_bytes(revision, locator)).hexdigest() == expected, "An immutable source or registration digest differs")
    return contract["input_sha256"]


@cache
def origin_events():
    locator = b389_path(INCUMBENT_GROUP, "physical")
    raw = git_bytes(PARENT_SEAL, locator)
    mother = read_at(PARENT_SEAL, locator)["origin"]
    inherited65(fork_65(), {"origin": mother, "whole_source_stage": STAGE65})
    old_tape = mother["history_tape"]
    oldest = mother["parent"]
    formation = oldest["parent"]
    observed = read_at(formation["seal"], formation["formation"]["path"])["accepted_events"]
    older = oldest["history_tape"]
    observed += array_prefix(git_bytes(older["seal"], older["path"]).decode("ascii"), "accepted_events", 58 - len(observed))
    observed += array_prefix(git_bytes(old_tape["seal"], old_tape["path"]).decode("ascii"), "accepted_events", 64 - len(observed))
    tip = read_at(B387_CLOSURE, TIP65)["evidence"]["hypothetical_tip"]
    observed.append({**tip, "origin": "licensed_alternate", "drawn": False, "raw_draw": None, "local_birth": None,
                     "birth_offset": None, "gate_reason": "licensed_whole_stage"})
    observed += array_prefix(raw.decode("ascii"), "accepted_events", 33)
    new_tip = read_at(PARENT_SEAL, TIP_RECEIPT)["evidence"]["licensed_tip"]
    observed.append({**new_tip, "gate_reason": "licensed_whole_stage"})
    require([e["birth"] for e in observed] == list(range(1, MARK + 1))
            and [(e["birth"], e["drawn"]) for e in observed if e["raw_draw"] is None] == [(65, False), (99, False)]
            and tuple(observed[-1]["knot"]) == Y
            and digest(observed[:65]) == mother["events_sha256"], "The independent inherited ledger changes a birth or provenance tag")
    return observed, mother, raw, locator


def inherited(case, body):
    issued, proof = body["origin"], case["source391"]
    events, mother, raw, locator = origin_events()
    require(issued["seal"] == issued["history_tape"]["seal"] == PARENT_SEAL
            and issued["history_tape"]["path"] == locator
            and sha256(raw).hexdigest() == issued["history_tape"]["sha256"] == proof["physical_archive_sha256"]
            and issued["stream"] == INCUMBENT_GROUP and issued["history_seed"] == 202612052389007
            and issued["last_recorded_birth"] == 98 and issued["recorded_births"] == 97
            and issued["licensed_ages"] == [65, 99] and issued["licensed_births"] == 2 and issued["birth"] == MARK
            and issued["parent"] == mother and issued["history_raw_draws"] == 142 and issued["shared_upper_offers"] == 340
            and issued["history_raw_sha256"] == proof["actual_raw_66_to_98_sha256"]
            and issued["history_raw_counts"] == {"accepted": 33, "rejected": 99, "repeat": 10}
            and issued["actual_prefix_stage_sha256"] == BEFORE_SHA == digest(case["stage"][:-1])
            and body["whole_source_stage"] == issued["stage_sha256"] == STAGE_SHA == digest(case["stage"]),
            "The tape changes the 97 observed births, the two licensed writes, or their source")
    proof_ref = issued["licensed_receipt"]
    require(proof_ref == {"seal": PARENT_SEAL, "path": TIP_RECEIPT,
                          "sha256": sha256(git_bytes(PARENT_SEAL, TIP_RECEIPT)).hexdigest()}
            and digest(events) == issued["events_sha256"]
            and tuple(tuple(e["knot"]) for e in events) == case["births"],
            "The closed event ledger does not match the independently reconstructed source chronology")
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
