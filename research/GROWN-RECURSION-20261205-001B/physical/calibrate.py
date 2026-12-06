"""Verify exact old clocks, pre-offer binding, and both positive archived menu fixtures."""

from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
CODE = ROOT / "experiments" / TICKET / f"{TICKET}-E001_free"
SEALED_65 = "3a2e1cbab25a078bbb4dba20ecf5b9d5881c5b4e"
SECOND_STUDY = "FREE-READING-AFTER-65-20261205-001"
ARCHIVED_STOP = 4


def archive(seal, path):
    raw = check_output(["git", "show", f"{seal}:{path.as_posix()}"], cwd=ROOT)
    return raw, {"revision": seal, "path": path.as_posix(), "sha256": sha256(raw).hexdigest()}


def module(name, location=None, *, seal=None):
    path = CODE / f"{name}.py" if location is None else ROOT / location
    if seal is not None and path.read_bytes() != archive(seal, path.relative_to(ROOT))[0]:
        raise ValueError("The archived control code differs from its seal")
    spec = spec_from_file_location(f"_observed_physical_calibration_{name}", path)
    loaded = module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def uninterrupted_old_tape(physical, engine):
    """Exercise the exact production boundary on a long, already recorded other tape."""
    b387 = physical.inherited("physical")
    b383 = b387.prior().prior()
    source = b383.fixed()
    family = Path(b387.SOURCE) / f"{b387.SOURCE}-E001_free"
    path = Path("artifacts") / family / "streams/stream-6/N.json"
    raw, reference = archive(b387.SOURCE_SEAL, path)
    take = b387._load(b387.PREFIX_SEAL, b387.PREFIX_CODE)._array_prefix
    tape = raw.decode("ascii")
    old_seed, offset = b383.SEED_START + 6, source["reference"]["birth"]
    cap = ARCHIVED_STOP + physical.NEXT_CAP
    laws = tuple(map(tuple, take(tape, "births", cap)))
    events = take(tape, "accepted_events", cap)
    offers = list(take(tape, "raw", events[-1]["raw_draw"]))
    refusals = list(take(tape, "refusals", sum(row[5] == "rejected" for row in offers)))
    seen = []

    def observe(age, knot, stage, *, offer):
        local = len(seen) + 1
        engine.require(age == offset + local and knot == laws[local - 1] and stage == source["stage"] + laws[:local]
                       and offer == events[local - 1], "The old archive changes an accepted proposal or callback")
        seen.append(offer)
        return {"birth": age, "calibration_only": True} if local == ARCHIVED_STOP else None

    began = perf_counter()
    first = physical._phase(source, old_seed, observe)
    first_seconds = perf_counter() - began
    began = perf_counter()
    resumed = physical._phase(source, old_seed, observe, previous=json.loads(engine.encode(first)))
    resume_seconds = perf_counter() - began
    direct = b387.prior()._stream(source["stage"], old_seed, offset, cap, lambda *args, **kwargs: None)
    engine.require(first["window"] == "first" and first["terminal_birth"] == ARCHIVED_STOP and first["stop"] == "observer"
                   and first["raw"] == offers[:events[ARCHIVED_STOP - 1]["raw_draw"]]
                   and resumed["window"] == "second" and resumed["terminal_birth"] == cap and resumed["stop"] == "cap"
                   and resumed["terminal_absolute_birth"] == offset + cap and resumed["accepted_events"] == list(events) == seen
                   and resumed["raw"] == offers and resumed["refusals"] == refusals
                   and engine.encode(direct["checkpoint"]) == engine.encode(resumed["checkpoint"])
                   and direct["stage_sha256"] == resumed["stage_sha256"] and direct["raw"] == resumed["raw"]
                   and resumed["resumed_from_sha256"] == engine.digest(first), "Stop and resume changed the saved draws or terminal RNG")
    return {"archive": reference, "archive_seed": old_seed, "archived_offset": offset,
            "synthetic_stop_for_clock_test": first["terminal_absolute_birth"], "tested_after_stop": physical.NEXT_CAP,
            "accepted_checked": len(events), "raw_checked": len(offers), "refusals_checked": len(refusals),
            "raw_sha256": resumed["raw_sha256"], "checkpoint_sha256": engine.digest(resumed["checkpoint"])}, {
                "closed_stop_s": first_seconds, "closed_same_seed_resume_s": resume_seconds}


def repeated_menu_binding(physical, job, menu, fixed, engine):
    """Read actual archived refusals under one stable prebirth menu per accepted position."""
    reader = physical.inherited("reading").start(fixed["base"], fixed["births"], fixed["events"])
    path = Path("artifacts") / physical.FAMILY / "streams/stream-0/physical.json"
    raw, reference = archive(physical.PARENT_SEAL, path)
    b387 = physical.inherited("physical")
    take = b387._load(b387.PREFIX_SEAL, b387.PREFIX_CODE)._array_prefix
    text = raw.decode("ascii")
    accepted = take(text, "accepted_events", ARCHIVED_STOP)
    offers = list(take(text, "raw", accepted[-1]["raw_draw"]))
    book = job.Menus(menu, engine, physical.BIRTH_OFFSET)
    cap = physical.BIRTH_OFFSET + ARCHIVED_STOP
    callback = book.observe(reader, menu.first(), cap)

    def archived_stop(age, knot, stage, *, offer):
        verdict = callback(age, knot, stage, offer=offer)
        engine.require(verdict is None, "The archived binding control unexpectedly forms a primary")
        return {"birth": age, "calibration_only": True} if age == cap else None

    began = perf_counter()
    tape = physical._phase(fixed, b387.SEED_START, archived_stop)
    elapsed = perf_counter() - began
    bound = book.seal(tape)
    engine.require(tape["raw"] == offers and tape["accepted_events"] == list(accepted) and not bound["disagreements"]
                   and len(bound["menus"]) == ARCHIVED_STOP and any(row[5] != "accepted" for row in tape["raw"])
                   and all(link["menu_serial"] == row[1] for row, link in zip(offers, bound["raw_to_menu"], strict=True)),
                   "An archived refusal should use the same menu as the next accepted offer")
    return {"archive": reference, "counts": bound["counts"], "links": bound["raw_to_menu"],
            "menu_hashes": [row["menu_sha256"] for row in bound["menus"]]}, elapsed


def positive_menus(physical, job, menu, receiving, fixed, engine):
    folder = Path("experiments") / SECOND_STUDY / f"{SECOND_STUDY}-E001_free"
    saved_65 = module("closed_65_physical", folder / "physical.py", seal=SEALED_65).fixed()
    first = physical.inherited("reading").start(fixed["base"], fixed["births"], fixed["events"])
    for age in range(59, 65):
        stage = saved_65["base"] + saved_65["births"][:age]
        engine.require(first.observe(age, stage[-1], stage, offer=saved_65["events"][age - 1]) is None,
                       "An earlier actual archived row displaced the first menu fixture")
    first_book = job.Menus(menu, engine, 64)
    started = perf_counter()
    first_book.before_draw(first, menu.first(), 65)
    first_seconds = perf_counter() - started
    prepare_offer = saved_65["events"][-1]
    first_key = job.proposal_key(prepare_offer["knot"], prepare_offer["held_pair"], prepare_offer["third"])
    first_menu = first_book.entries[65]["menu"]
    engine.require(set(first_book.choices[65]) == {first_key} and first_menu["exact_raw_mass"] == [1, 9920],
                   "The first blinded menu misses or duplicates the known archived licensed option")
    marked = first.observe(65, saved_65["stage"][-1], saved_65["stage"], offer=prepare_offer)
    engine.require(marked is not None, "The first archived menu choice fails the original reader")
    outcome = receiving._prepare(saved_65["base"], saved_65["births"], saved_65["events"], first, marked, archived_fixture=True)
    second = outcome["reader"]
    engine.require(outcome["passes"] and second is not None and not outcome["enrollment"]["observed_mark"],
                   "The archived receiving control must remain supplied")
    family = Path(SECOND_STUDY) / f"{SECOND_STUDY}-E001_free"
    tape_path = Path("artifacts") / family / "streams/stream-7/physical.json"
    tape, tape_ref = archive(SEALED_65, tape_path)
    scan = physical.inherited("physical")
    take = scan._load(scan.PREFIX_SEAL, scan.PREFIX_CODE)._array_prefix
    text = tape.decode("ascii")
    for event in take(text, "accepted_events", 33):
        knot = tuple(event["knot"])
        engine.require(second.observe(event["birth"], knot, second.stage + (knot,), offer=event) is None,
                       "An earlier actual archived row displaced the second menu fixture")
    mark = outcome["enrollment"]["mark"]
    latest, true, neutral = job.RECEIVING_ROLES
    spec = menu.second(mark["axes"], mark["words"], mark["holder"], latest=latest, true=true, neutral=neutral)
    next_book = job.Menus(menu, engine, 98)
    began = perf_counter()
    next_book.before_draw(second, spec, 99)
    next_seconds = perf_counter() - began
    second_key = ((25, 46, 58), (25, 58), 46)
    next_menu = next_book.entries[99]["menu"]
    engine.require(set(next_book.choices[99]) == {second_key} and next_menu["exact_raw_mass"] == [1, 16600],
                   "The second blinded menu misses or duplicates the known archived option")
    return {"first": first_book.entries[65], "second": next_book.entries[99], "second_archive": tape_ref,
            "first_preparation": outcome["enrollment"]["local_preparation"], "archived_only": True}, {
                "observed_65_menu_s": first_seconds, "observed_99_menu_s": next_seconds}


def run():
    physical, job, menu, receiving = (module(name) for name in ("physical", "job", "menu", "receiving"))
    began = perf_counter()
    fixed, engine = physical.fixed(), physical.registered()
    root_gate = engine.upper_engine().prior.previous.lawful(fixed["base"], fixed["births"])
    source_seconds = perf_counter() - began
    prior_tape, prior_times = uninterrupted_old_tape(physical, engine)
    binding, binding_time = repeated_menu_binding(physical, job, menu, fixed, engine)
    controls, control_times = positive_menus(physical, job, menu, receiving, fixed, engine)
    evidence = {"source": fixed["reference"], "fixed_gate": root_gate, "closed_stop_resume": prior_tape,
                "archived_raw_menu_binding": binding, "archived_blind_positive_menus": controls, "new_392_proposal_draws": 0}
    timing = {"fixed_source_and_gates_s": source_seconds, "archived_raw_binding_s": binding_time, **prior_times, **control_times}
    path = HERE / "calibration.json"
    if path.exists():
        engine.require(engine.encode(engine.read(path)["evidence"]) == engine.encode(evidence), "The archived physical validation changes on replay")
    else:
        engine.write_record(path, {"evidence": evidence, "timing": timing})
    return timing


if __name__ == "__main__":
    print(json.dumps(run(), separators=(",", ":")))
