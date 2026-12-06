"""Certify the physical fork and exercise stop/resume on a closed saved tape."""

from collections import Counter
import json
from pathlib import Path
from runpy import run_path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
CODE = ROOT / "experiments" / TICKET / f"{TICKET}-E001_free/physical.py"
ARCHIVED_STREAM = 2
ARCHIVED_LIMIT = 4


def gate_at_tip(physical, engine, source):
    upper = engine.upper_engine()
    kernel = upper.registered.old.load_growth()
    check_prefix = upper.prior.previous.lawful
    before, knot = source["stage"][:-1], source["births"][-1]
    payer = tuple(source["events"][-1]["held_pair"])
    began = perf_counter()
    actual_certification = check_prefix(source["base"], source["births"][:-1])
    actual_seconds = perf_counter() - began
    held = kernel.Held(before)
    engine.require(payer in held.fans and knot not in held.have and knot[-1] < held.n and held.n == 48,
                   "The licensed offer changes its retained pair or present-name status")
    began = perf_counter()
    bank = kernel.ModelBank(8431, kernel._base_witnesses(before), len(held.knots))
    bank_seconds = perf_counter() - began
    began = perf_counter()
    held.add(knot)
    counts = Counter()
    engine.require(not held.bad_fan((knot,)), "The licensed offer fails the native held-law check")
    passed, _ = bank.check(held.knots, held.n, counts)
    gate_seconds = perf_counter() - began
    engine.require(passed and engine.digest(held.knots) == physical["STAGE_SHA256"],
                   "The native whole-stage gate rejects the licensed tip")
    began = perf_counter()
    licensed_certification = check_prefix(before, (knot,))
    licensed_seconds = perf_counter() - began
    return {"full_recorded_prefix_gate": actual_certification, "licensed_tip_gate": licensed_certification,
            "native_licensed_offer_work": dict(counts)}, {"recorded_prefix_gate_s": actual_seconds, "gate_bank_setup_s": bank_seconds,
                                                          "native_licensed_offer_gate_s": gate_seconds, "licensed_tip_independent_gate_s": licensed_seconds}


def closed_replay(physical, engine):
    """Replay a different older stream, bounding every draw by its known archive."""
    before = physical["prior"]()
    source = before.fixed()
    path = Path("artifacts") / physical["FAMILY"] / "streams" / f"stream-{ARCHIVED_STREAM}/physical.json"
    archive, reference = physical["archive"](path)
    take = before._load(before.PREFIX_SEAL, before.PREFIX_CODE)._array_prefix
    text = archive.decode("ascii")
    laws = tuple(map(tuple, take(text, "births", ARCHIVED_LIMIT)))
    events = take(text, "accepted_events", ARCHIVED_LIMIT)
    raw = list(take(text, "raw", events[-1]["raw_draw"]))
    seed = before.SEED_START + ARCHIVED_STREAM
    starts = physical["SEED_START"]
    engine.require(text.startswith(f'{{"seed":{seed},') and seed not in range(starts, starts + len(physical["GROUPS"]))
                   and ARCHIVED_STREAM != physical["SOURCE_STREAM"], "The calibration must use another already archived continuation")
    offset = physical["BIRTH_OFFSET"]
    seen = []

    def observe(age, knot, stage, *, offer):
        local = len(seen) + 1
        old_offer = events[local - 1]
        normalized = {**old_offer, "birth": offset + local, "absolute_birth": offset + local, "birth_offset": offset}
        engine.require(age == offset + local and knot == laws[local - 1] and stage == source["stage"] + laws[:local]
                       and offer == normalized, "The inherited callback or absolute clock changes a saved offer")
        seen.append(offer)
        return {"calibration_stop": age} if local == 2 else None

    stream = before.prior()._stream
    began = perf_counter()
    first = stream(source["stage"], seed, offset, ARCHIVED_LIMIT, observe)
    first_seconds = perf_counter() - began
    began = perf_counter()
    resumed = stream(source["stage"], seed, offset, ARCHIVED_LIMIT, observe, previous=json.loads(engine.encode(first)))
    resumed_seconds = perf_counter() - began
    engine.require(first["terminal_local_birth"] == 2 and first["terminal_absolute_birth"] == 67
                   and first["stop"] == "observer" and first["raw"] == raw[:events[1]["raw_draw"]]
                   and resumed["terminal_local_birth"] == ARCHIVED_LIMIT and resumed["terminal_absolute_birth"] == offset + ARCHIVED_LIMIT
                   and resumed["stop"] == "cap" and resumed["raw"] == raw and resumed["accepted_events"] == seen
                   and resumed["checkpoint"]["at_raw_draw"] == len(raw) and resumed["stage_sha256"] == events[-1]["stage_sha256"],
                   "The saved closed-tape stop or resume changes a raw offer, position or stage")
    result = {"archive": reference, "archived_stream": ARCHIVED_STREAM, "archived_seed": seed,
              "actual_archived_last_birth_replayed": events[-1]["birth"], "actual_archived_raw_rows_replayed": len(raw),
              "actual_archived_stage_sha256": resumed["stage_sha256"], "archived_raw_sha256": engine.digest(raw),
              "test_callback_offset_only": offset, "test_callback_absolute_ages": [row["absolute_birth"] for row in seen],
              "test_provisional_stop_raw": len(first["raw"]), "test_continued_raw": len(resumed["raw"]),
              "test_resumed_from": resumed["resumed_from_sha256"] == engine.digest(first)}
    engine.require(result["test_resumed_from"], "The resumed ledger points to a different checkpoint")
    return result, {"archived_tape_stop_s": first_seconds, "archived_tape_resume_s": resumed_seconds}


def run():
    physical = run_path(str(CODE))
    began = perf_counter()
    source, engine = physical["fixed"](), physical["registered"]()
    source_seconds = perf_counter() - began
    tip = source["events"][-1]
    engine.require(source["events"][-2]["birth"] == 64 and source["reference"]["shared_upper_offers"] == 198
                   and tip["origin"] == "licensed_alternate" and not tip["drawn"]
                   and all(tip[name] is None for name in ("raw_draw", "local_birth", "birth_offset")),
                   "The licensed tip must have no archived draw or tape-local position")
    gate, gate_times = gate_at_tip(physical, engine, source)
    calibration, replay_times = closed_replay(physical, engine)
    result = {"source": source["reference"], "marks": source["markers"], "starting_knots": len(source["base"]),
              "actual_recorded_births": len(source["births"]) - 1, "licensed_birth": tip,
              "next_fresh_distinction": 48, "gate": gate, "closed_replay": calibration, "new_389_proposal_draws": 0}
    return engine, result, {"source_read_and_verify_s": source_seconds, **gate_times, **replay_times}


if __name__ == "__main__":
    engine, result, timing = run()
    path = HERE / "calibration.json"
    if path.exists():
        engine.require(engine.encode(engine.read(path)["evidence"]) == engine.encode(result), "Calibration changed on archived replay")
    else:
        engine.write_record(path, {"evidence": result, "timing": timing})
    print(engine.encode(timing).decode("ascii"))
