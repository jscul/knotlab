"""Verify both licensed gates and time the physical adapter on a closed older tape."""

from collections import Counter
import json
from pathlib import Path
from runpy import run_path
from time import perf_counter

from pysat.solvers import Glucose3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
CODE = ROOT / "experiments" / TICKET / f"{TICKET}-E001_free/physical.py"
ARCHIVED_STREAM = 0
STOP_LOCAL = 4
WORDS = tuple(f"{i:04b}" for i in range(16))


def words(stage, axes):
    with Glucose3(bootstrap_with=[[sign * (v + 1) for v in law] for law in stage for sign in (-1, 1)]) as solver:
        return tuple(word for word in WORDS if solver.solve(assumptions=[(v + 1) * (1 if bit == "1" else -1)
                                                                       for v, bit in zip(axes, word, strict=True)]))


def check_marks(source, engine):
    q = source["markers"]["M"]
    b65, b99 = (source["markers"][key] for key in ("licensed_65", "licensed_tip"))
    marks = ((24, q["Q"], q["Q_words"]), (46, (3, 4, 29, 25), q["Q_words"]),
             (58, (3, 4, 44, 25), q["Q_words"]), (65, b65["axes"], b65["lost_words"]), (99, b99["axes"], b99["lost_words"]))
    base_size = len(source["base"])
    found = {}
    for age, axes, signs in marks:
        before = source["stage"][:base_size + age - 1]
        after = source["stage"][:base_size + age]
        was, now = words(before, axes), words(after, axes)
        engine.require(was == WORDS and set(now) == set(WORDS) - set(signs), f"The marked reading differs at birth {age}")
        event = source["events"][age - 1]
        engine.require(event["birth"] == age and event["stage_sha256"] == engine.digest(after), "A mark uses a different physical stage")
        found[age] = {"axes": axes, "before_count": len(was), "after_count": len(now), "lost_words": sorted(set(was) - set(now)),
                      "genuine_offer": event["raw_draw"] is not None}
    return found


def full_gate(source, engine):
    native = engine.upper_engine()
    kernel = native.registered.old.load_growth()
    check = native.prior.previous.lawful
    started = perf_counter()
    fork = check(source["base"], source["births"])
    complete_seconds = perf_counter() - started
    gates, timing = {}, {}
    for age in source["reference"]["licensed_ages"]:
        prior = source["stage"][:len(source["base"]) + age - 1]
        knot, event = source["births"][age - 1], source["events"][age - 1]
        held = kernel.Held(prior)
        engine.require(tuple(event["held_pair"]) in held.fans and knot not in held.have and knot[-1] < held.n
                       and not event["drawn"] and all(event[key] is None for key in ("raw_draw", "local_birth", "birth_offset")),
                       "The supplied write must pay on an existing pair without a draw clock")
        started = perf_counter()
        bank = kernel.ModelBank(8431, kernel._base_witnesses(prior), len(prior))
        setup_seconds = perf_counter() - started
        started = perf_counter()
        held.add(knot)
        counted = Counter()
        engine.require(not held.bad_fan((knot,)), "A supplied write failed the native held-law check")
        passed, _ = bank.check(held.knots, held.n, counted)
        gate_seconds = perf_counter() - started
        engine.require(passed and engine.digest(held.knots) == event["stage_sha256"], "A supplied write failed the native whole-stage check")
        gates[age] = {"payer": event["held_pair"], "stage_sha256": event["stage_sha256"], "work": dict(counted)}
        timing[age] = {"bank_setup_s": setup_seconds, "native_gate_s": gate_seconds}
    return {"all_99_prefixes": fork, "licensed": gates}, {"fork_gate_s": complete_seconds, "licensed": timing}


def closed_replay(physical, engine):
    """Check the inherited stop, resume and cap using only one completely saved older history."""
    previous = physical["prior"]()
    old_source = previous.fixed()
    path = Path("artifacts") / physical["FAMILY"] / "streams" / f"stream-{ARCHIVED_STREAM}/physical.json"
    raw, reference = physical["archive"](path)
    archive = json.loads(raw)
    cap, offset = physical["CAP"], physical["BIRTH_OFFSET"]
    seed = previous.SEED_START + ARCHIVED_STREAM
    engine.require(seed == archive["seed"] and seed not in range(physical["SEED_START"], physical["SEED_START"] + len(physical["GROUPS"]))
                   and archive["terminal_local_birth"] == cap and archive["origin"] == old_source["reference"]
                   and ARCHIVED_STREAM != physical["SOURCE_STREAM"], "Calibration requires a different closed older tape")
    laws = tuple(map(tuple, archive["births"]))
    observed = []

    def observe(age, knot, stage, *, offer):
        local = len(observed) + 1
        saved = archive["accepted_events"][local - 1]
        expected = {**saved, "birth": offset + local, "absolute_birth": offset + local, "birth_offset": offset}
        engine.require(offer == expected and age == offset + local and knot == laws[local - 1] and stage == old_source["stage"] + laws[:local],
                       "The inherited callback shifts a saved offer, stage or age")
        observed.append(offer)
        return {"calibration_stop": age} if local == STOP_LOCAL else None

    stream = physical["_stream"]
    started = perf_counter()
    stopped = stream(old_source["stage"], seed, offset, cap, observe)
    stopped_seconds = perf_counter() - started
    started = perf_counter()
    resumed = stream(old_source["stage"], seed, offset, cap, observe, previous=json.loads(engine.encode(stopped)))
    resumed_seconds = perf_counter() - started
    draw = archive["accepted_events"][STOP_LOCAL - 1]["raw_draw"]
    engine.require(stopped["stop"] == "observer" and stopped["terminal_local_birth"] == STOP_LOCAL
                   and stopped["terminal_absolute_birth"] == offset + STOP_LOCAL and stopped["raw"] == archive["raw"][:draw]
                   and resumed["stop"] == "cap" and resumed["terminal_local_birth"] == cap and resumed["terminal_absolute_birth"] == offset + cap
                   and resumed["accepted_events"] == observed and resumed["raw"] == archive["raw"] and resumed["refusals"] == archive["refusals"]
                   and resumed["stage_sha256"] == archive["stage_sha256"] and resumed["raw_sha256"] == archive["raw_sha256"]
                   and engine.encode(resumed["checkpoint"]) == engine.encode(archive["checkpoint"])
                   and resumed["resumed_from_sha256"] == engine.digest(stopped), "The bounded stop/resume changes the closed physical tape")
    return {"archive": reference, "archived_seed": seed, "true_archived_absolute_cap": archive["terminal_absolute_birth"],
            "callback_rebase_test": [observed[0]["absolute_birth"], observed[-1]["absolute_birth"]],
            "provisional_test_stop": stopped["terminal_absolute_birth"], "provisional_stop_raw_rows": draw,
            "archived_raw_rows": len(archive["raw"]), "raw_sha256": resumed["raw_sha256"],
            "terminal_stage_sha256": resumed["stage_sha256"], "rng_state_sha256": resumed["checkpoint"]["rng_state_sha256"]}, {
                "closed_stop_s": stopped_seconds, "closed_resume_to_cap_s": resumed_seconds}


def run():
    physical = run_path(str(CODE))
    began = perf_counter()
    source, engine = physical["fixed"](), physical["registered"]()
    source_seconds = perf_counter() - began
    began = perf_counter()
    marks = check_marks(source, engine)
    mark_seconds = perf_counter() - began
    gates, gate_timing = full_gate(source, engine)
    archive, replay_timing = closed_replay(physical, engine)
    result = {"source": source["reference"], "roots": {"lower_knots": len(source["base"]), "lower_names": 27,
             "total_knots": len(source["stage"]), "next_fresh_distinction": 60}, "marked_readings": marks,
              "physical_gate": gates, "older_closed_replay": archive, "new_391_proposal_draws": 0}
    timing = {"source_read_and_verify_s": source_seconds, "mark_reads_s": mark_seconds, **gate_timing, **replay_timing}
    return engine, result, timing


if __name__ == "__main__":
    engine, result, timing = run()
    path = HERE / "calibration.json"
    if path.exists():
        engine.require(engine.encode(engine.read(path)["evidence"]) == engine.encode(result), "Archived calibration changes on replay")
    else:
        engine.write_record(path, {"evidence": result, "timing": timing})
    print(engine.encode(timing).decode("ascii"))
