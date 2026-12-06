"""Certify every raw proposal and actual held pair of an issued birth-58 tape."""

from hashlib import sha256
from subprocess import run

from origin387 import CAP, GROUPS, MARK, OLD_GROUP, OLD_STAGE, PRIOR_SEAL, REFERENCE, ROOT, TICKET
from origin387 import K, archived_path, digest, git_bytes, read_at, require, scheduled
from chronology370 import replay
from replay385 import equal
from source_parent import array_prefix


FAMILY = f"{TICKET}/{TICKET}-E001_free"
ARTIFACTS = f"artifacts/{FAMILY}"


def path(g, piece):
    suffix = ".json.gz" if piece == "readings" else ".json"
    return f"{ARTIFACTS}/streams/stream-{g}/{piece}{suffix}"


def frozen_inputs(design, code, science):
    for a, b in ((design, code), (code, science)):
        run(["git", "merge-base", "--is-ancestor", a, b], cwd=ROOT, check=True)
    c = read_at(design, f"experiments/{FAMILY}/contract.json")
    require(c["status"] == "Frozen" and c["input_revision"] == PRIOR_SEAL, "The fresh study inputs differ from the declared freeze")
    equal(c["schedule"], {"fixed_through": MARK, "first_new": MARK + 1, "last_new": MARK + CAP, "proposal_seeds": [scheduled(g) for g in GROUPS],
                          "primary_replacement_slots": [0, 1, 3], "old_third_probability": 0.9}, "frozen birth-58 schedule")
    for locator, expected in c["input_sha256"].items():
        revision = design if locator == c["preregistration"] else c["input_revision"]
        require(sha256(git_bytes(revision, locator)).hexdigest() == expected, "A declared immutable input changes its SHA-256 digest")
    return c["input_sha256"]


def source_checked(case, tape):
    booking = tape["origin"]
    proof = case["origin_evidence"]["physical"]
    tape_archive = booking["history_tape"]
    require(booking["stream"] == OLD_GROUP and booking["birth"] == MARK
            and booking["history_seed"] == proof["clock"]["seed"]
            and booking["stage_receipt"] == {"seal": PRIOR_SEAL, "path": f"{REFERENCE}/result.json"}
            and booking["stage_sha256"] == tape["whole_source_stage"] == digest(case["stage"]) == OLD_STAGE,
            "The issued future moved away from the fixed birth-58 source")
    raw = git_bytes(tape_archive["seal"], tape_archive["path"])
    require(tape_archive["seal"] == booking["seal"] and tape_archive["path"] == proof["path"]
            and sha256(raw).hexdigest() == tape_archive["sha256"] == proof["tape_sha256"],
            "The saved future uses a different inherited physical tape")
    reference = read_at(booking["seal"], archived_path("K", OLD_GROUP))["origin"]
    equal(reference, booking["parent"], "the inherited birth-24 provenance")
    accepted_before = read_at(reference["seal"], reference["formation"]["path"])["accepted_events"]
    through_source = array_prefix(raw.decode("ascii"), "accepted_events", MARK - len(accepted_before))
    old_raw = array_prefix(raw.decode("ascii"), "raw", through_source[-1]["raw_draw"])
    require(digest(through_source) == proof["events_through_stop_sha256"] and booking["history_raw_draws"] == len(old_raw) == 111
            and booking["history_raw_sha256"] == digest(old_raw)
            and booking["shared_upper_offers"] == reference["original_raw_draws"] + len(old_raw) == 184
            and booking["events_sha256"] == digest(accepted_before + through_source),
            "The issued tape shifts the number or identities of the 184 inherited proposals and 58 accepted knots")
    require(through_source[K - 1 - len(accepted_before)]["birth"] == K, "The fixed chronology lost the older repeat")


def checked_trace(case, g, body, stop):
    s = scheduled(g)
    suffix = tuple(map(tuple, body["births"]))
    n = len(suffix)
    require(body["group"] == stop["stream"] == g and s == body["seed"] == stop["seed"]
            and body["starting_accepted_position"] == 0 and body["resumed_from_sha256"] is None
            and body["requested_local_cap"] == CAP and body["requested_absolute_cap"] == MARK + CAP
            and body["birth_offset"] == stop["start"] == MARK
            and 0 < n <= CAP and stop["new_births"] == body["terminal_birth"] == body["terminal_local_birth"] == n
            and body["terminal_absolute_birth"] == stop["end"] == MARK + n,
            "The tape changes a frozen seed, raw clock origin or endpoint")
    source_checked(case, body)
    if stop["winner"] is None:
        require(n == CAP and body["stop"] == "cap" and body["decision"] is None and stop["stop"] == "47_birth_cap",
                "A negative stream did not exhaust its local 47-birth window")
    else:
        require(body["stop"] == "observer" and body["decision"] == stop["winner"] and stop["stop"] == "provisional_primary"
                and stop["winner"]["birth"] == MARK + n, "An issued primary did not halt on its own accepted birth")
    raw, cp = body["raw"], body["checkpoint"]
    events = body["accepted_events"]
    require(body["raw_columns"] == ["raw_draw", "accepted_position", "held_pair", "third", "knot", "verdict", "gate_reason"]
            and body["new_accepted_events"] == events and len(events) == n,
            "The fresh tape changes column identities or repeats an inherited accepted event")
    exact = replay(case["stage"], suffix, raw, body["refusals"], s, 0.9)
    counts, disposition = body["counts"], exact["dispositions"]
    require(stop["new_offers"] == counts["raw_offers"] == len(raw) == exact["raw_draws"]
            and counts["accepted_births"] == disposition["accepted"] == n
            and counts["rejected_offers"] == disposition.get("rejected", 0) and counts["repeat_offers"] == disposition.get("repeat", 0)
            and body["raw_sha256"] == digest(raw)
            and stop["stage_sha256"] == body["stage_sha256"] == exact["terminal_roster_sha256"] == digest(case["stage"] + suffix)
            and digest(cp["rng_state"]) == exact["rng_state_sha256"] == cp["rng_state_sha256"]
            and digest(cp["gate_bank"]) == cp["gate_bank_sha256"] and cp["at_birth"] == n and cp["at_raw_draw"] == len(raw)
            and body["accepted_gate_checks"]["individual_prefixes"]["prefixes_certified"] == n,
            "An exact stopped tape, RNG digest, or native disposition differs")
    payers = []
    for i, (k, e, row) in enumerate(zip(suffix, events, [r for r in raw if r[5] == "accepted"], strict=True), 1):
        before = case["stage"] + suffix[:i - 1]
        payer = tuple(e["held_pair"])
        donors = [j for j, previous in enumerate(before) if set(payer) < set(previous)]
        require(donors and donors == e["payer_roster_indices"] and e["verdict"] == "accepted"
                and e["birth"] == e["absolute_birth"] == MARK + i and e["local_birth"] == i and e["birth_offset"] == MARK
                and tuple(e["knot"]) == tuple(sorted((*payer, e["third"]))) == k and e["stage_sha256"] == digest(before + (k,))
                and row == [e["raw_draw"], i, list(payer), e["third"], list(k), "accepted", e["gate_reason"]],
                "A confirmed native birth changes its raw order, actual pair or sponsor positions")
        payers.append(payer)
    return suffix, tuple(payers), exact | {"absolute_start": MARK, "absolute_end": MARK + n, "actual_payer_indices_checked": n}
