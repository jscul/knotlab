"""Check the physical fork and time five saved offers without proposing any."""

from collections import Counter
from pathlib import Path
from runpy import run_path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
CODE = ROOT / "experiments" / TICKET / f"{TICKET}-E001_free/physical.py"
OFFERS = 5


def replay(fixed, recorded, expected, engine, kernel):
    """Feed the native cadence-one gate the original pairs and third distinctions."""
    saved = {event["raw_draw"]: event for event in expected}
    stage = kernel.Held(fixed["stage"])
    began = perf_counter()
    bank = kernel.ModelBank(8431, kernel._base_witnesses(fixed["stage"]), len(stage.knots))
    bank_seconds = perf_counter() - began
    counts = Counter()
    steps, cost, accepted = [], [], []
    for raw, local, pair, third, law, verdict, reason in recorded:
        payer, knot = tuple(pair), tuple(law)
        engine.require(payer in stage.fans and third <= stage.n and tuple(sorted((*payer, third))) == knot,
                       "A saved offer lacks its original held payer or third distinction")
        width_before, began = stage.n, perf_counter()
        if third in payer or knot in stage.have:
            actual, gate = "repeat", None
        else:
            stage.add(knot)
            states = None
            if stage.bad_fan((knot,)):
                passed, gate = False, "three_held_laws"
            elif knot[-1] >= width_before:
                passed, gate = True, "fresh"
            else:
                passed, states = bank.check(stage.knots, stage.n, counts)
                gate = "word_scan"
            actual = "accepted" if passed else "rejected"
            if states is not None:
                bank.states, bank.prefix = states, len(stage.knots)
            if not passed:
                stage.undo(width_before)
        cost.append({"raw_draw": raw, "seconds": perf_counter() - began})
        engine.require((actual, gate) == (verdict, reason), "The native gate disagrees with an already recorded offer")
        step = {"raw_draw": raw, "original_local_birth": local, "payer": pair, "third": third, "knot": law,
                "verdict": actual, "gate_reason": gate}
        if actual == "accepted":
            event = saved[raw]
            stage_sha = engine.digest(stage.knots)
            donors = [i for i, prior in enumerate(stage.knots[:-1]) if set(payer) < set(prior)]
            engine.require(event["absolute_birth"] == fixed["reference"]["birth"] + len(accepted) + 1
                           and event["local_birth"] == local and event["knot"] == law and event["held_pair"] == pair
                           and event["stage_sha256"] == stage_sha and event["payer_roster_indices"] == donors,
                           "The saved gate replay changes the accepted payer or ordered stage")
            step.update(absolute_birth=event["absolute_birth"], stage_sha256=stage_sha, payer_roster_indices=donors)
            accepted.append(knot)
        steps.append(step)
    engine.require(len(accepted) == len(expected), "Saved accepted rows differ between the raw and accepted archives")
    return steps, tuple(accepted), dict(counts), {"fresh_bank_setup_s": bank_seconds, "per_offer_gate_s": cost,
                                                 "five_offer_gate_s": sum(row["seconds"] for row in cost)}


def run():
    physical = run_path(str(CODE))
    began = perf_counter()
    fixed, engine = physical["fixed"](), physical["registered"]()
    source_seconds = perf_counter() - began
    upper = engine.upper_engine()
    validate = upper.prior.previous.lawful
    began = perf_counter()
    whole_source = validate(fixed["base"], fixed["births"])
    certify_source_seconds = perf_counter() - began
    body, take, reference = physical["_archived_tape"]()
    fork_draw = fixed["reference"]["history_raw_draws"]
    offers = take(body, "raw", fork_draw + OFFERS)[fork_draw:]
    count = sum(row[5] == "accepted" for row in offers)
    last_local = fixed["events"][-1]["local_birth"]
    expected = take(body, "accepted_events", last_local + count)[last_local:]
    engine.require(reference == fixed["reference"]["history_tape"] and len(offers) == OFFERS,
                   "The calibration must use exactly the next five saved raw rows")
    steps, births, work, timing = replay(fixed, offers, expected, engine, upper.registered.old.load_growth())
    began = perf_counter()
    whole_suffix = validate(fixed["stage"], births)
    certify_suffix_seconds = perf_counter() - began
    result = {"source": fixed["reference"], "fixed_knots": len(fixed["stage"]), "fixed_names": 45,
              "next_fresh_distinction": 45, "last_original_offer": fixed["events"][-1],
              "origin_gate": whole_source, "archived_offers_replayed": steps, "native_work": work,
              "accepted_prefix_checks": whole_suffix, "new_proposal_draws": 0}
    timing.update(source_read_and_verify_s=source_seconds, source_whole_gate_s=certify_source_seconds,
                  suffix_independent_gate_s=certify_suffix_seconds)
    return engine, result, timing


if __name__ == "__main__":
    engine, result, timing = run()
    path = HERE / "calibration.json"
    if path.exists():
        engine.require(engine.encode(engine.read(path)["evidence"]) == engine.encode(result), "The physical calibration receipt changes on replay")
    else:
        engine.write_record(path, {"evidence": result, "timing": timing})
    print(engine.encode(timing).decode("ascii"))
