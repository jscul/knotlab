"""Replay the fixed b46 source and benchmark the 47-birth cap on a closed tape."""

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
OLD = "REQUEST-AND-FURTHER-USE-20261205-001"
OLD_FAMILY = Path(OLD) / f"{OLD}-E001_two_tests"
OLD_CODE = ROOT / "experiments" / OLD_FAMILY / "branches.py"
OLD_CODE_SEAL = "26ae6d9941b86ff7fbf46e8e8e016c25e1862bd6"
OLD_TAPE = ROOT / "artifacts" / OLD_FAMILY / "physical/group-0.json"
OLD_TAPE_SEAL = "1bf063ebf602413cba3251bb4f72175bc6d577b6"


def load(path, name):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fixed_replay(physical, engine):
    origin, archived = physical._read_fixed()
    source = origin["reference"]
    parent = physical.prior().fixed()
    offset = parent["reference"]["birth"]
    old_seed = archived["seed"]
    engine.require(old_seed not in range(physical.SEED_START, physical.SEED_START + len(physical.GROUPS)),
                   "The fixed-origin replay must use its archived seed")
    receipt = physical._stream(parent["stage"], old_seed, offset, physical.BIRTH_OFFSET - offset, lambda *_, **__: None)
    engine.require(engine.encode(receipt["births"]) == engine.encode(archived["births"])
                   and receipt["raw"] == archived["raw"] and receipt["refusals"] == archived["refusals"]
                   and receipt["accepted_events"] == archived["accepted_events"]
                   and receipt["stage_sha256"] == source["stage_sha256"]
                   and engine.encode(receipt["checkpoint"]) == engine.encode(archived["checkpoint"])
                   and receipt["accepted_gate_checks"]["individual_prefixes"]["prefixes_certified"] == physical.BIRTH_OFFSET - offset,
                   "The fixed-origin replay changed a source offer or accepted prefix")
    return {"source": source, "markers": origin["markers"], "terminal_offer": origin["events"][-1],
            "fixed_laws": len(origin["stage"]), "next_fresh_distinction": 1 + max(map(max, origin["stage"])),
            "b383_through_K_counts": receipt["counts"], "b383_exact_refusals": receipt["exact_new_refusals"],
            "b383_accepted_gates": receipt["accepted_gate_checks"], "b383_rng_sha256": receipt["checkpoint"]["rng_state_sha256"]}


def verify_rng(engine, stage, seed, ledger):
    """Reconstruct the ordered pool and third draw independently through the reported stop."""
    rng = Random(seed)
    roster = list(stage)
    accepted = 0
    for ordinal, (draw, birth, pair, third, knot, verdict, _) in enumerate(ledger["raw"], 1):
        held = sorted({pair for law in roster for pair in combinations(law, 2)})
        expected_pair = held[rng.randrange(len(held))]
        width = max(v for law in roster for v in law) + 1
        expected_third = rng.randrange(width) if rng.random() < 0.9 else width
        proposal = tuple(sorted((*expected_pair, expected_third)))
        engine.require((draw, birth, tuple(pair), third, tuple(knot))
                       == (ordinal, accepted + 1, expected_pair, expected_third, proposal)
                       and (verdict == "repeat") == (third in expected_pair or proposal in roster),
                       "The independent seed tape differs from the reported proposer draw")
        if verdict == "accepted":
            roster.append(proposal)
            accepted += 1
    engine.require(accepted == ledger["terminal_local_birth"] and ledger["raw"][-1][5] == "accepted"
                   and engine.digest(rng.getstate()) == ledger["checkpoint"]["rng_state_sha256"],
                   "The independent RNG stops on a different draw or accepted position")


def closed_window(physical, engine):
    engine.check_seal(OLD_CODE_SEAL, (OLD_CODE,))
    engine.check_seal(OLD_TAPE_SEAL, (OLD_TAPE,))
    archived = load(OLD_CODE, "_after_46_archived_b376_source").origin()
    expected = engine.read(OLD_TAPE)
    stage = archived["stage"]
    offset, cap, seed = archived["reference"]["birth"], physical.CAP, expected["seed"]
    engine.require(expected["origin"] == archived["reference"] and expected["whole_source_stage"] == engine.digest(stage)
                   and seed not in range(physical.SEED_START, physical.SEED_START + len(physical.GROUPS)),
                   "The closed calibration fork has a different registered origin or seed")
    laws = tuple(map(tuple, expected["births"][:cap]))
    draws = expected["accepted_events"][cap - 1]["raw_draw"]
    observed = []

    def observe(age, knot, full, *, offer):
        local = age - offset
        engine.require(local == len(observed) + 1 and knot == laws[local - 1] and full == stage + laws[:local]
                       and offer["birth"] == offer["absolute_birth"] == age and offer["local_birth"] == local,
                       "The fresh fork does not reproduce a closed archived callback")
        observed.append(offer)
        return {"archived_provisional_stop": age} if local == 12 else None

    first = physical._stream(stage, seed, offset, cap, observe)
    resumed = physical._stream(stage, seed, offset, cap, observe, previous=json.loads(engine.encode(first)))
    engine.require(first["terminal_local_birth"] == 12 and first["stop"] == "observer"
                   and first["raw"] == expected["raw"][:expected["accepted_events"][11]["raw_draw"]]
                   and resumed["starting_accepted_position"] == 12 and resumed["new_accepted_events"] == observed[12:]
                   and resumed["terminal_local_birth"] == cap and resumed["terminal_absolute_birth"] == offset + cap
                   and resumed["requested_absolute_cap"] == offset + cap and resumed["stop"] == "cap"
                   and resumed["raw"] == expected["raw"][:draws] and resumed["accepted_events"] == observed
                   and resumed["refusals"] == [row for row in expected["refusals"] if row["raw_draw"] <= draws]
                   and resumed["accepted_gate_checks"]["individual_prefixes"]["prefixes_certified"] == cap,
                   "A stop or resume skipped an offer, changed the cap, or altered an archived refusal")
    for event, original in zip(observed, expected["accepted_events"][:cap], strict=True):
        normalized = physical.prior()._absolute(original, offset, original["local_birth"])
        engine.require(event == normalized, "The clock normalization changed an archived draw or payer")
    verify_rng(engine, stage, seed, resumed)
    return {"tape": engine.reference(OLD_TAPE), "seed": seed, "fixed_birth": offset,
            "archived_first_stop": first["terminal_absolute_birth"], "archived_cap_stop": resumed["terminal_absolute_birth"],
            "first_stop_draws": len(first["raw"]), "draws_at_cap": draws, "accepted_at_cap": cap,
            "counts_at_cap": resumed["counts"], "raw_sha256_at_cap": resumed["raw_sha256"],
            "rng_state_sha256_at_cap": resumed["checkpoint"]["rng_state_sha256"], "exact_replay_and_same_seed_resume": True}


def run():
    physical = load(CODE, "_after_46_physical_calibration")
    engine = physical.registered()
    began = perf_counter()
    source = fixed_replay(physical, engine)
    source_seconds = perf_counter() - began
    began = perf_counter()
    tape = closed_window(physical, engine)
    timing = {"fixed_origin_replay_s": source_seconds, "closed_47_birth_window_s": perf_counter() - began}
    return engine, {"fixed_origin": source, "closed_archive": tape, "B385_fresh_draws": 0}, timing


if __name__ == "__main__":
    engine, evidence, timing = run()
    result = {"evidence": evidence, "timing": timing}
    path = HERE / "calibration.json"
    if path.exists():
        engine.require(engine.read(path)["evidence"] == json.loads(engine.encode(evidence)), "The archived physical calibration differs")
    else:
        engine.write_record(path, result)
    print(json.dumps(result, indent=2))
