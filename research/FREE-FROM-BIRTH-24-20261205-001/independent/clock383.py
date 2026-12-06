"""Replay only issued suffix draws on the exact physical birth-24 stage."""

from fixed383 import GROUP, MARK, OLD_STAMP, PARENT_SEAL, fixed, require, seed
from chronology370 import replay
from relations370 import digest


RULE = {"K": 64, "N": 96, "use": 96}


def same_prefix(previous, current):
    """Verify physical and raw identity through a stopped phase before resuming it."""
    count = previous["terminal_local_birth"]
    draws = len(previous["raw"])
    refusals = len(previous["refusals"])
    require(previous["births"] == current["births"][:count]
            and previous["accepted_events"] == current["accepted_events"][:count]
            and previous["raw"] == current["raw"][:draws]
            and previous["refusals"] == current["refusals"][:refusals]
            and previous["origin"] == current["origin"] and previous["seed"] == current["seed"],
            "The resumed phase changes a preceding accepted law, raw draw, or physical start")
    return count


def check_phase(group, label, body, previous=None, provisional=None):
    origin = fixed()
    cap = RULE[label]
    start = same_prefix(previous, body) if previous else 0
    offset = same_prefix(provisional, body) if provisional else start
    seen_births = tuple(map(tuple, body["births"]))
    events, raw, cp = body["accepted_events"], body["raw"], body["checkpoint"]
    total = len(seen_births)
    require(body["group"] == group and body["phase"] == label and body["seed"] == seed(group) != origin["physical_archive_seed"]
            and body["phase_start_birth"] == MARK + start and body["starting_accepted_position"] == offset
            and body["phase_parent_sha256"] == (digest(previous) if previous else None)
            and body["resumed_from_sha256"] == (digest(provisional) if provisional else None),
            "A branch uses a foreign seed, start age, or unauthenticated checkpoint")
    linked = body["origin"]
    require(linked["group"] == GROUP and linked["birth"] == MARK and linked["seal"] == PARENT_SEAL
            and all(linked[k] == v for k, v in origin["original_events"].items())
            and {linked[k]["path"]: linked[k]["sha256"] for k in ("donor", "formation")} == origin["archive_sha256"],
            "The fresh seed is attached to different inherited offers or source evidence")
    require(linked["stage_sha256"] == body["whole_source_stage"] == OLD_STAMP == digest(origin["stage"])
            and body["requested_local_cap"] == start + cap and body["requested_absolute_cap"] == MARK + start + cap
            and body["birth_offset"] == MARK and 0 < total - start <= cap and body["terminal_birth"] == body["terminal_local_birth"] == total
            and body["terminal_absolute_birth"] == MARK + total and len(events) == total
            and body["new_accepted_events"] == events[offset:], "The absolute physical clock, stage, or local raw window changed")
    if body["stop"] == "cap":
        require(total == start + cap and body["decision"] is None, "A capped phase stops early or after selecting an object")
    else:
        require(body["stop"] == "observer" and body["decision"], "A phase has no exact registered stop or cap")
    checked = replay(origin["stage"], seen_births, raw, body["refusals"], seed(group), 0.9)
    require(body["raw_sha256"] == digest(raw) and body["stage_sha256"] == checked["terminal_roster_sha256"]
            and cp["at_birth"] == total and cp["at_raw_draw"] == len(raw)
            and cp["rng_state_sha256"] == digest(cp["rng_state"]) == checked["rng_state_sha256"]
            and cp["gate_bank_sha256"] == digest(cp["gate_bank"]), "The exact cumulative RNG, gates, or born-law digest differs")
    raw_accepted = tuple(row for row in raw if row[5] == "accepted")
    drawn = []
    for i, (e, row, k) in enumerate(zip(events, raw_accepted, seen_births, strict=True), 1):
        before = origin["stage"] + seen_births[:i - 1]
        payer = tuple(e["held_pair"])
        donors = [index for index, law in enumerate(before) if set(payer) < set(law)]
        require(len(donors) > 0 and donors == e["payer_roster_indices"] and row ==
                [e["raw_draw"], i, list(payer), e["third"], list(k), "accepted", e["gate_reason"]]
                and tuple(e["knot"]) == k and e["birth"] == e["absolute_birth"] == MARK + i
                and e["local_birth"] == i and e["birth_offset"] == MARK and e["stage_sha256"] == digest(before + (k,))
                and e["verdict"] == "accepted", "An accepted event changes its payer, donor indices, stage hash, or absolute clock")
        drawn.append(payer)
    checked.update(absolute_start=MARK + start, absolute_end=MARK + total, accepted_since_M=total,
                   exact_payer_receipts_reconciled=len(drawn))
    return origin["births"] + seen_births, origin["payers"] + tuple(drawn), checked
