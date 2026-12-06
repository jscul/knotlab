"""Replay the fixed formation and check the three physical windows on a closed archive."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from random import Random
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
CODE = ROOT / "experiments" / TICKET / f"{TICKET}-E001_free/physical.py"
SOURCE = "REUSE-GROWN-20261203-001"
SOURCE_PATH = ROOT / "artifacts" / SOURCE / f"{SOURCE}-E001_free_births/witness_grown.json"
SOURCE_SEAL = "d86bd527df217d26e663ffaeb95ddfe525118ca9"
SECOND = "SECOND-BINDING-20261203-001"
CASE_PATH = ROOT / "artifacts" / SECOND / f"{SECOND}-E001_free_continuations/continuations/case-001.json"
CASE_SEAL = "7d71192235278d5d50d818d7d86dd336984c7861"
ARCHIVED_OFFSET = 200


def load():
    spec = spec_from_file_location("_birth_24_physical_calibration", CODE)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def replay_fixed(physical, engine):
    fixed, archived = physical._read_fixed()
    source = fixed["reference"]
    old_seed = source["original_upper_seed"]
    engine.require(old_seed not in range(physical.SEED_START, physical.SEED_START + len(physical.GROUPS)),
                   "The original formation must use an archived seed")
    result = engine._stream(fixed["base"], old_seed, source["birth"], lambda *_, **__: None)
    engine.require(engine.encode(result["births"]) == engine.encode(fixed["births"])
                   and result["raw"] == archived["raw"] and result["refusals"] == archived["refusals"]
                   and result["accepted_events"] == list(fixed["events"])
                   and result["stage_sha256"] == source["stage_sha256"]
                   and result["checkpoint"]["rng_state_sha256"] == archived["checkpoint"]["rng_state_sha256"]
                   and result["accepted_gate_checks"]["individual_prefixes"]["prefixes_certified"] == source["birth"],
                   "The capped archive replay differed before the physical fork")
    return {"source": source, "M": fixed["mark"], "last_actual_offer": fixed["events"][-1],
            "counts": result["counts"], "exact_refusal_checks": result["exact_new_refusals"],
            "exact_accepted_gate_checks": result["accepted_gate_checks"], "next_fresh_distinction": 1 + max(map(max, fixed["stage"]))}


def tape_check(engine, stage, seed, receipt):
    """Independently reconstruct the exact archived RNG order and full-roster payers."""
    rng = Random(seed)
    roster = list(stage)
    accepted = 0
    for ordinal, (draw, local, pair, third, knot, verdict, reason) in enumerate(receipt["raw"], 1):
        held = sorted({payer for law in roster for payer in combinations(law, 2)})
        expected_pair = held[rng.randrange(len(held))]
        width = 1 + max(v for law in roster for v in law)
        expected_third = rng.randrange(width) if rng.random() < 0.9 else width
        law = tuple(sorted((*expected_pair, expected_third)))
        repeated = expected_third in expected_pair or law in roster
        engine.require((draw, local, tuple(pair), third, tuple(knot))
                       == (ordinal, accepted + 1, expected_pair, expected_third, law)
                       and (verdict == "repeat") == repeated, f"Independent raw draw differs at {ordinal}")
        if verdict == "accepted":
            event = receipt["accepted_events"][accepted]
            payers = [i for i, old in enumerate(roster) if set(expected_pair) < set(old)]
            roster.append(law)
            accepted += 1
            engine.require(event["raw_draw"] == draw and event["gate_reason"] == reason
                           and event["local_birth"] == local and event["absolute_birth"] == event["birth"] == ARCHIVED_OFFSET + local
                           and event["payer_roster_indices"] == payers and event["stage_sha256"] == engine.digest(roster),
                           "An independently reconstructed accepted clock, payer or stage differs")
    engine.require(accepted == receipt["terminal_local_birth"] and receipt["raw"][-1][5] == "accepted"
                   and engine.digest(rng.getstate()) == receipt["checkpoint"]["rng_state_sha256"],
                   "The independently reconstructed terminal RNG position differs")


def replay_windows(physical, engine):
    for path, revision in ((SOURCE_PATH, SOURCE_SEAL), (CASE_PATH, CASE_SEAL)):
        engine.check_seal(revision, (path,))
    original, archived = map(engine.read, (SOURCE_PATH, CASE_PATH))
    stage = tuple(map(tuple, original["base"] + original["births"][:ARCHIVED_OFFSET]))
    seed = archived["seed"]
    engine.require(archived["weight_old"] == 0.9 and engine.digest(stage) == archived["parent_sha256"]
                   and seed not in range(physical.SEED_START, physical.SEED_START + len(physical.GROUPS)),
                   "The closed calibration trajectory uses the wrong parent, weighting or seed")
    expected = tuple(map(tuple, archived["suffix"]))
    observed = []

    def through(last):
        def observe(birth, knot, full, *, offer):
            local = birth - ARCHIVED_OFFSET
            engine.require(local == len(observed) + 1 and knot == expected[local - 1]
                           and full == stage + expected[:local] and offer["birth"] == birth
                           and (last is None or local <= last), "The callback passed its own stop or observed another birth")
            observed.append(offer)
            return {"archived_calibration_birth": birth} if local == last else None
        return observe

    k = physical._advance("K", stage, seed, ARCHIVED_OFFSET, through(64))
    started = perf_counter()
    n = physical._advance("N", stage, seed, ARCHIVED_OFFSET, through(160), parent=k)
    n_seconds = perf_counter() - started
    started = perf_counter()
    provisional = physical._advance("use", stage, seed, ARCHIVED_OFFSET, through(170), parent=n)
    resumed = physical._advance("use", stage, seed, ARCHIVED_OFFSET, through(None), parent=n,
                                previous=json.loads(engine.encode(provisional)))
    use_seconds = perf_counter() - started
    windows = (k, n, provisional, resumed)
    engine.require([record["terminal_local_birth"] for record in windows] == [64, 160, 170, 256]
                   and [record["requested_local_cap"] for record in windows] == [64, 160, 256, 256]
                   and [record["stop"] for record in windows] == ["observer", "observer", "observer", "cap"]
                   and [record["markers"] for record in (k, n, resumed)]
                   == [{"M": 200, "K": 264}, {"M": 200, "K": 264, "N": 360}, {"M": 200, "K": 264, "N": 360}]
                   and resumed["starting_accepted_position"] == 170 and resumed["accepted_events"] == observed
                   and resumed["new_accepted_events"] == observed[170:]
                   and resumed["accepted_gate_checks"]["individual_prefixes"]["prefixes_certified"] == 256,
                   "The same-seed resume changed a phase cap, callback order, or accepted gate count")
    for left, right in zip(windows[:-1], windows[1:], strict=True):
        engine.require(left["raw"] == right["raw"][:len(left["raw"])]
                       and left["accepted_events"] == right["accepted_events"][:left["terminal_birth"]],
                       "A later phase changes the preceding physical receipt")
    tape_check(engine, stage, seed, resumed)
    return {"source": engine.reference(SOURCE_PATH), "case": engine.reference(CASE_PATH), "seed": seed,
            "local_births_at_receipts": [record["terminal_local_birth"] for record in windows],
            "absolute_births_at_receipts": [record["terminal_absolute_birth"] for record in windows],
            "raw_draws_at_receipts": [len(record["raw"]) for record in windows], "terminal_counts": resumed["counts"],
            "raw_sha256": resumed["raw_sha256"], "rng_state_sha256": resumed["checkpoint"]["rng_state_sha256"],
            "all_observed_archived_laws_and_actual_offer_reconstruction_match": True}, {"N_s": n_seconds, "use_and_resume_s": use_seconds}


def run():
    physical = load()
    engine = physical.registered()
    began = perf_counter()
    parent = replay_fixed(physical, engine)
    parent_seconds = perf_counter() - began
    start = perf_counter()
    windows, times = replay_windows(physical, engine)
    return ({"parent": parent, "closed_archive": windows, "B383_future_draws": 0},
            {"parent_replay_s": parent_seconds, "archived_full_three_window_replay_s": perf_counter() - start, **times})


if __name__ == "__main__":
    proof, timing = run()
    engine = load().registered()
    result = {"evidence": proof, "timing": timing}
    path = HERE / "calibration.json"
    if path.exists():
        engine.require(engine.read(path)["evidence"] == json.loads(engine.encode(proof)), "The sealed physical calibration differs")
    else:
        engine.write_record(path, result)
    print(json.dumps(result, indent=2))
