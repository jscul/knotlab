"""Independently replay T's stopped RNG segment and the two birth-58 omissions."""

from collections import Counter
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EPIC = "GROWN-RECURSION-20261205-001"
sys.path.insert(0, str(ROOT / "research" / f"{EPIC}J" / "independent"))
from inputs400 import equal, git_bytes, records381, require, sealed, digest
from chronology370 import names, native_pairs, replay
from retained_originals import gate


DESIGN = "333c7251ef6229980c50567fd085b1e50c60603c"
CODE = "e87207de6a03f44e0b1b66416309f61d26861a13"
SCIENCE = "2f408aaa45ff4d3339aab9d3ac81edd0c0194f96"
N_SCIENCE = "1b50a4bae295536cea01290699c7a4bde2aaefbd"
FAMILY = f"{EPIC}T/{EPIC}T-E001_continue"
FOLDER = f"artifacts/{FAMILY}"
START, MARK, OFFSET, CAP = 60, 58, 49, 105


def authenticate(tape, summary, physical_ref, readings_ref):
    records381.ancestry(N_SCIENCE, DESIGN, CODE, SCIENCE)
    require(summary["code_seal"] == CODE and summary["design_seal"] == DESIGN
            and summary["physical_sha256"] == physical_ref["sha256"] and summary["readings_sha256"] == readings_ref["sha256"],
            "T's summary does not bind its issued physical and comparison records")
    authority = tape["T_authority"]
    refs = authority["predecessors"]
    for ref in (authority["preregistration"], authority["contract"], authority["physical_code"], *refs.values()):
        records381.ancestry(ref["seal"], SCIENCE)
        require(sha256(git_bytes(ref["seal"], ref["path"])).hexdigest() == ref["sha256"],
                "An earlier registered physical input is absent or has different authoritative bytes")
    require(authority["preregistration"]["seal"] == authority["contract"]["seal"] == DESIGN
            and authority["physical_code"]["seal"] == CODE and refs["physical"]["seal"] == refs["stop"]["seal"] == N_SCIENCE,
            "T's physical chain refers to another design, code or origin")
    contract, _ = sealed(DESIGN, authority["contract"]["path"])
    require(contract["ticket"] == f"{EPIC}T" and contract["status"] == "Frozen", "The registered continuation is not frozen")
    for path, expected in contract["input_sha256"].items():
        revision = DESIGN if path == contract["preregistration"] else contract["input_revision"]
        require(sha256(git_bytes(revision, path)).hexdigest() == expected, "A frozen T input hash changed")
    return {name: sealed(ref["seal"], ref["path"])[0] for name, ref in refs.items() if name != "native_continuation"}


def check_bank(checkpoint, stage):
    bank = checkpoint["gate_bank"]
    ordered = {k: bank[k] for k in ("bit_generator", "last_repaired_stage_length", "witness_array_shape", "witness_array_dtype", "witness_array_sha256")}
    generator = bank["bit_generator"]
    ordered["bit_generator"] = {k: generator[k] for k in ("bit_generator", "state", "has_uint32", "uinteger")}
    ordered["bit_generator"]["state"] = {k: generator["state"][k] for k in ("state", "inc")}
    # The T JSON sorts keys. The native checkpoint hashes their declared order.
    rows, width = bank["witness_array_shape"]
    require(digest(ordered) == checkpoint["gate_bank_sha256"] and rows > 0 and bank["witness_array_dtype"] == "uint8"
            and width <= max(map(max, stage)) + 1 and bank["last_repaired_stage_length"] <= len(stage),
            "The archived gate-bank cursor metadata changes the native checkpoint")
    return checkpoint["gate_bank_sha256"]


def physical_event(stage, age, event, offered, local):
    law, pair = tuple(event["knot"]), tuple(event["held_pair"])
    third = event["third"]
    donors = [i for i, knot in enumerate(stage) if set(pair) < set(knot)]
    require(event["birth"] == age and event["verdict"] == "accepted" and law not in stage and donors
            and event["payer_roster_indices"] == donors and tuple(sorted((*pair, third))) == law
            and event["stage_sha256"] == digest(stage + (law,))
            and offered == [event["raw_draw"], local, list(pair), third, list(law), "accepted", event["gate_reason"]],
            f"The real accepted birth {age} loses its own native knot, raw payer or ordered stage")
    return law


def audit_tape(tape, archive):
    previous, earlier, stop = (archive[k] for k in ("physical", "L_source", "stop"))
    source = earlier["origin"]
    base = tuple(map(tuple, source["base"]))
    before = base
    for age, event in enumerate(source["events"], 1):
        nxt = physical_event(before, age, event, earlier["raw_through_R"][event["raw_draw"] - 1], age)
        before += (nxt,)
    seed_base = tuple(map(tuple, source["stage"]))
    plan = {"source_group": 5, "replicate": 7, "seed": previous["seed"]}
    require(plan == archive["N_binding"]["schedule"][-1] and plan in archive["original_seed_register"]["streams"]
            and previous["seed"] == tape["seed"] == stop["seed"] and before == seed_base
            and stop["source_stage_sha256"] == previous["whole_source_stage"] == tape["whole_source_stage"] == digest(before)
            and source["birth"] == len(source["events"]) == previous["birth_offset"] == tape["birth_offset"] == OFFSET,
            "The paired physical tape changes the real 49-birth start or original entropy stream")
    cut = previous["checkpoint"]
    local_start, first = cut["at_birth"], cut["at_raw_draw"] + 1
    old_stage = seed_base + tuple(map(tuple, previous["births"]))
    old_events = previous["absolute_accepted_events"]
    require(stop["end"] == tape["absolute_start_birth"] == START == local_start + OFFSET
            and stop["raw_offers"] == len(previous["raw"]) == first - 1 == 43
            and previous["raw"] == tape["raw"][:first - 1]
            and previous["refusals"] == tape["refusals"][:len(previous["refusals"])]
            and previous["accepted_events"] == tape["accepted_events"][:local_start]
            and old_events == tape["absolute_accepted_events"][:local_start]
            and tape["starting_accepted_position"] == local_start and tape["resumed_from_sha256"] == digest(previous)
            and tape["predecessor_rng_reused"] is True and tape["predecessor_raw_cursor"] == first - 1,
            "T changed the issued N tape or its exact checkpoint")
    require(previous["raw_sha256"] == digest(previous["raw"]) == stop["physical_raw_sha256"]
            and previous["stage_sha256"] == digest(old_stage) == stop["end_stage_sha256"],
            "The archived b60 raw or roster digest differs")
    rng = Random(0)
    version, content, gauss = cut["rng_state"]
    rng.setstate((version, tuple(content), gauss))
    boundary = {"absolute_birth": START, "raw_already_closed": first - 1, "next_raw_draw": first,
                "stage_sha256": digest(old_stage), "rng_state_sha256": digest(rng.getstate()), "gate_bank_sha256": check_bank(cut, old_stage)}
    require(boundary["rng_state_sha256"] == cut["rng_state_sha256"], "The original b60 RNG cursor does not decode")
    equal(boundary, tape["live_pre_draw_boundary"], "the physical continuation boundary")
    by_raw = {e["raw_draw"]: e for e in tape["absolute_accepted_events"]}
    for event in old_events:
        age = event["birth"]
        before += (physical_event(before, age, event, previous["raw"][event["raw_draw"] - 1], age - OFFSET),)
    require(before == old_stage, "The replayed actual b60 stage changes an archived payer")
    pool, width = native_pairs(before), max(names(before)) + 1
    segment, tally, position = [], Counter(), local_start
    for raw_id, issued in enumerate(tape["raw"][first - 1:], first):
        payer = rng.choice(sorted(pool))
        third = rng.randrange(width) if rng.random() < 0.9 else width
        law = tuple(sorted((*payer, third)))
        equal(issued[:5], (raw_id, position + 1, payer, third, law), "the exact raw spelling drawn from the saved cursor")
        verdict = issued[5]
        require((verdict == "repeat") == (third in payer or law in before) and verdict in ("repeat", "accepted", "rejected"),
                "A recorded raw repeat or gate outcome differs")
        tally[verdict] += 1
        if verdict == "accepted":
            position += 1
            event = by_raw[raw_id]
            physical_event(before, OFFSET + position, event, issued, position)
            segment.append(event)
            before += (law,)
            pool.update(combinations(law, 2))
            width += third == width
    close = tape["checkpoint"]
    terminal = {"absolute_birth": position + OFFSET, "raw_already_closed": len(tape["raw"]), "stage_sha256": digest(before),
                "rng_state_sha256": digest(rng.getstate()), "gate_bank_sha256": check_bank(close, before)}
    require(position == close["at_birth"] == tape["terminal_birth"] and len(tape["raw"]) == close["at_raw_draw"]
            and tape["terminal_absolute_birth"] == terminal["absolute_birth"] == 69 and tape["stage_sha256"] == terminal["stage_sha256"]
            and terminal["rng_state_sha256"] == close["rng_state_sha256"] == digest(close["rng_state"])
            and tape["first_new_raw_draw"] == first and tape["segment_raw_offers"] == sum(tally.values()) == 39
            and segment == tape["segment_absolute_accepted_events"] and len(segment) == 9 and tape["raw_sha256"] == digest(tape["raw"])
            and tape["requested_native_birth_cap"] == tape["requested_absolute_cap"] == CAP - OFFSET
            and tape["registered_absolute_cap"] == CAP and by_raw[close["at_raw_draw"]] == segment[-1],
            "The continued raw, accepted or registered stopping clock differs")
    all_gates = replay(seed_base, tuple(map(tuple, tape["births"])), tape["raw"], tape["refusals"], tape["seed"], 0.9)
    require(all_gates["rng_state_sha256"] == terminal["rng_state_sha256"] and all_gates["terminal_roster_sha256"] == terminal["stage_sha256"],
            "The independently seeded cumulative and restored-segment replays differ")
    all_events = source["events"] + old_events + segment
    return base, before, all_events, {"N_seed": tape["seed"], "start": boundary, "terminal": terminal, "new_dispositions": dict(tally),
                                    "absolute_accepted": segment, "cumulative_gate": all_gates}


def address(stage, law):
    return {pair: [i for i, earlier in enumerate(stage) if set(pair) < set(earlier)] for pair in combinations(law, 2)}


def control_trace(before, events, record, pivot=None):
    stage = before
    arms = []
    for event, published in zip(events, record, strict=True):
        def mapped(values):
            return tuple(v + 2 if pivot is not None and v >= pivot else v for v in values)

        payer, law = mapped(event["held_pair"]), mapped(event["knot"])
        choices = address(stage, law)
        donors = choices[payer]
        attested = {"birth": event["birth"], "before_sha256": digest(stage), "mapped_knot": law, "required_payer": payer,
                    "available_payers": [{"payer": p, "roster_indices": positions} for p, positions in choices.items()],
                    "exact_actual_payer_available": bool(donors)}
        equal((published["birth"], published["before_sha256"], published["mapped_knot"], published["required_payer"], published["drawn_held"]),
              (event["birth"], attested["before_sha256"], law, payer, bool(donors)), "actual payer availability on a rebuilt omission stage")
        equal([(row["held_pair"], [x["index"] for x in row["donors"]]) for row in published["aliases"]],
              [(p, i) for p, i in choices.items() if i], "all nominated held pair spellings in each default arm")
        if donors:
            stage += (law,)
            full = gate(stage)
            require(full["passes"] and published["passes"] and published["drawn_used"]
                    and published["gate"]["ordered_stage_sha256"] == digest(stage),
                    "A published omission paid an actual birth unavailable in its native whole stage")
            attested["after_sha256"] = digest(stage)
            attested["whole_gate"] = full
        else:
            require(not published["passes"] and not published["drawn_used"] and published["reason"] == "actual_payer_unavailable",
                    "The first omitted-payer failure was mislabeled")
        arms.append(attested)
        if not donors:
            break
    return arms


def audit_payments(base, real, events, readings, setup):
    n = len(base)
    context = real[:n + MARK - 1]
    mark = real[n + MARK - 1]
    physical = events[MARK - 1]
    third = physical["third"]
    p, q = max(names(context)) + 1, max(names(context)) + 2
    protected = set(setup["R"]) | set(setup["T"]) | set(base[11]) | set(real[n + 8 - 1]) | set(real[n + 54 - 1]) | set(mark)
    anchors = sorted(pair for pair in native_pairs(context) if max(pair) < 27 and protected.isdisjoint(pair))
    a, b = anchors[0]
    prepared, neutral = ((a, b, p), (a, p, q)), (third, p, q)
    ref = setup["matches"][str(MARK)]
    require(mark == (29, 35, 45) and (a, b) == (0, 9) and (p, q) == (46, 47) and len(anchors) == ref["eligible_original_pairs"],
            "The registered source-58 local preparation chooses a different first legal original pair")
    equal((ref["anchor"], ref["preparation"], ref["neutral"], ref["private_bits"]),
          ((a, b), ((prepared[0], (a, b)), (prepared[1], (a, p))), (neutral, (p, q)), ((p, a, 1), (q, third, 1))),
          "the exact source-only matched neutral construction")
    for law, pair in zip((*prepared, neutral), ((a, b), (a, p), (p, q)), strict=True):
        require(pair in native_pairs(context) and gate(context + (law,))["passes"], "Local matched payments fail their real payer or whole-stage gate")
        context += (law,)
    without = real[:n + MARK - 1]
    require(gate(without)["passes"] and digest(context) == readings["initial"]["fresh_null_58"]["ordered_stage_sha256"]
            and digest(without) == readings["initial"]["omit_58"]["ordered_stage_sha256"],
            "The initial bare and constructed neutral rosters differ from the actual stage-58 controls")
    chosen = {label: control_trace(stage, events[MARK:], [r["arms"][label] for r in readings["steps"]], pivot)
              for label, stage, pivot in (("omit_58", without, None), ("fresh_null_58", context, p))}
    failing = readings["first_paid_failure"]
    decision = readings["decision"]
    require(readings["start"] == MARK and readings["end"] == 69 and readings["known_replayed"] == START - MARK
            and all(len(rows) == 11 and rows[-1]["birth"] == 69 and all(not v["roster_indices"] for v in rows[-1]["available_payers"])
                    and all(r["exact_actual_payer_available"] for r in rows[:-1]) for rows in chosen.values())
            and failing["birth"] == 69 and failing["raw_draw"] == 82 and set(failing["arms"]) == set(chosen)
            and not decision["first_lost_slot"], "The first irreversible omission comparison does not occur on the recorded payer failure")
    needed = (29, 35)
    native = address(real[:-1], tuple(events[-1]["knot"]))
    require(native[needed] == [n + MARK - 1] and real[n + MARK - 1] == mark
            and events[-1]["held_pair"] == list(needed), "The actual accepted b69 has a different or additional real payer source")
    return {"first_failure_birth": 69, "raw_draw": 82, "actual_knot": events[-1]["knot"], "actual_payer": needed,
            "sole_real_payer_donor": {"absolute_birth": MARK, "roster_index": n + MARK - 1, "knot": mark},
            "neutral_anchor": (a, b), "neutral_private_names": (p, q), "private_projection_lift": ref["private_bits"],
            "chronological_omission_results": chosen}


def run():
    tape, physical = sealed(SCIENCE, f"{FOLDER}/physical.json.gz")
    observed, readings = sealed(SCIENCE, f"{FOLDER}/readings.json.gz")
    summary, summary_ref = sealed(SCIENCE, f"{FOLDER}/summary.json")
    config, configuration_ref = sealed(CODE, f"research/{EPIC}T/calibration/science_source.json")
    archive = authenticate(tape, summary, physical, readings)
    base, real, events, trace = audit_tape(tape, archive)
    failures = audit_payments(base, real, events, observed, config)
    require(observed["decision"] == tape["decision"] == summary["decision"] and observed["stage_sha256"] == digest(real)
            and summary["status"] == "irreversible" and summary["first_new_raw"] == 44 and summary["terminal_birth"] == 69
            and summary["new_raw_offers"] == 39 and summary["additional_accepted_births"] == 9,
            "The T observer, native tape and summary disagree at the stop")
    return {"authority": tape["T_authority"], "physical_reference": physical, "readings_reference": readings,
            "summary_reference": summary_ref, "source_layout_reference": configuration_ref,
            "physical_replay": trace, "first_payer_failure": failures, "new_offers_issued": 0}


if __name__ == "__main__":
    started = perf_counter()
    results = run()
    elapsed = perf_counter() - started
    path = HERE / "result.json.gz"
    if path.exists():
        equal(results, json.loads(gzip.decompress(path.read_bytes()))["evidence"], "the existing replay")
    else:
        path.write_bytes(gzip.compress(json.dumps({"evidence": results, "elapsed_s": elapsed}, separators=(",", ":")).encode(), mtime=0))
    print(json.dumps({"receipt": {"path": str(path), "sha256": sha256(path.read_bytes()).hexdigest()}, "elapsed_s": elapsed,
                      "new": results["physical_replay"]["new_dispositions"], "unpaid_birth": results["first_payer_failure"]["first_failure_birth"]},
                     separators=(",", ":")))
