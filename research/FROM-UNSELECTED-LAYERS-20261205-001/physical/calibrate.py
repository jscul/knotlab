"""Check the full donor catalogue and physical phase boundaries on archived seeds."""

from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
CODE = ROOT / "experiments" / TICKET / f"{TICKET}-E001_free/growth.py"
M_SEAL = "beb10acf04e50b442364660be9ece2a5e0d7a828"
K_SEAL = "581a98ef4b4ea8eab826f8fdfe0fd73ef6487d7b"
LATER_SEAL = "55734fa180593362cf7ee8ef0c31ce4f3a72f5ad"
GROUP = 1


def load_growth():
    spec = spec_from_file_location("_physical_calibration_growth", CODE)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def stop_at(age):
    def observe(birth, law, stage, *, offer):
        if offer["birth"] != birth or stage[-1] != law or (age is not None and birth > age):
            raise ValueError("The callback went beyond its stopping birth or saw a different stage")
        return {"archived_calibration_stop": age} if birth == age else None

    return observe


def verify_prefix(engine, phase, archived):
    length = phase["terminal_birth"]
    terminal = archived["accepted_events"][length - 1]
    raw_len = terminal["raw_draw"]
    expected_refusals = [refusal for refusal in archived["refusals"] if refusal["raw_draw"] <= raw_len]
    engine.require(engine.encode(phase["births"]) == engine.encode(archived["births"][:length])
                   and phase["accepted_events"] == archived["accepted_events"][:length]
                   and phase["raw"] == archived["raw"][:raw_len] and phase["refusals"] == expected_refusals
                   and phase["stage_sha256"] == terminal["stage_sha256"]
                   and phase["accepted_gate_checks"]["individual_prefixes"]["prefixes_certified"] == length,
                   "The phased adapter changes an archived birth, exact payer, refusal, or whole-stage check")


def run():
    growth = load_growth()
    engine = growth.registered()
    started = perf_counter()
    archive, references = growth.archive_layers()
    paired = archive[-len(growth.GROUPS):]
    for label, base in paired:
        compared = growth.compare_archive(base)
        matches = [row["label"] for row in compared["incidence_checks"] if row["isomorphic"]]
        engine.require(matches == [label], "A newly added historical donor duplicates another reference")
    example_label, example_base = paired[GROUP]
    comparison = growth.compare_archive(example_base, (("preceding selected group fixture", example_base),))
    engine.require(not comparison["inequivalent"] and comparison["earlier_selected_rosters"] == 1
                   and {row["label"] for row in comparison["incidence_checks"] if row["isomorphic"]}
                   == {example_label, "preceding selected group fixture"},
                   "The archive and earlier-selected comparisons did not both recover their known match")
    timings = {"catalogue_load_and_eight_exact_checks_s": perf_counter() - started}

    files = [growth.PAIRED_ARCHIVE / phase / f"group-{GROUP}.json" for phase in ("donors", "enrollment", "repeat", "later")]
    for path, revision in zip(files, (growth.PAIRED_DONORS_SEAL, M_SEAL, K_SEAL, LATER_SEAL), strict=True):
        engine.check_seal(revision, (path,))
    donor, enrolled, repeated, archived = map(engine.read, files)
    started = perf_counter()
    rebuilt = engine.donor_engine()._attempt(donor["seed"])
    engine.require(engine.encode(rebuilt["record"]) == engine.encode(donor["attempts"][-1]["record"]),
                   "The independently seeded archived lower layer changed")
    timings["one_lower_attempt_s"] = perf_counter() - started
    base = growth.prior().checked_base(GROUP, donor)
    seed = enrolled["seed"]

    def phased(stops, resume=None):
        parent, interim = None, None
        results = []
        for phase, age in zip(growth.WINDOWS, stops, strict=True):
            if phase == "continuation" and resume is not None:
                interim = growth._stream_phase(phase, base, seed, stop_at(resume), parent=parent)
                verify_prefix(engine, interim, archived)
            current = growth._stream_phase(phase, base, seed, stop_at(age), parent=parent, previous=interim)
            verify_prefix(engine, current, archived)
            results.append(current)
            parent = current
        return results, interim

    started = perf_counter()
    stopped, _ = phased((enrolled["terminal_birth"], repeated["terminal_birth"], 51, 90))
    engine.require(stopped[-1]["markers"] == {"M": 22, "K": 30, "N": 51}
                   and all(row["stop"] == "observer" for row in stopped), "An observed archived marker did not stop its phase")
    timings["four_archived_observer_stops_s"] = perf_counter() - started

    # These calibration markers select already archived births. They exercise
    # the hardware and cap accounting without scoring any source or later use.
    started = perf_counter()
    resumed, interim = phased((22, 29, 30, None), resume=51)
    final = resumed[-1]
    engine.require(final["phase_start_birth"] == 30 and final["starting_accepted_position"] == 51
                   and final["terminal_birth"] == final["requested_absolute_cap"] == 126 and final["stop"] == "cap"
                   and final["raw"][:len(interim["raw"])] == interim["raw"]
                   and final["new_accepted_events"] == archived["accepted_events"][51:],
                   "A same-seed resume moved the original 96-birth cap or reissued an accepted birth")
    timings["four_archived_phases_with_resume_s"] = perf_counter() - started
    evidence = {
        "archive_rosters": len(archive), "archive_referenced_files": len(references),
        "archive_roster_sha256": engine.digest(archive), "added_B374_donors": [label for label, _ in paired],
        "archive_and_earlier_selected_match_verified": True,
        "calibration_records": [engine.reference(path) for path in files], "archived_donor_rebuilt": True,
        "checkpoint_births": [row["terminal_birth"] for row in stopped],
        "checkpoint_raw_draws": [len(row["raw"]) for row in stopped],
        "cap_resume": {"phase_begins": 30, "same_seed_resumes_after": 51, "ends": 126,
                       "accepted_beyond_phase_origin": 96, "raw_draws": len(final["raw"]),
                       "raw_sha256": final["raw_sha256"], "checkpoint_rng_sha256": final["checkpoint"]["rng_state_sha256"]},
        "full_raw_offer_payer_and_refusal_ledgers_match": True,
        "registered_lower_or_upper_draws": 0,
    }
    return evidence, timings


if __name__ == "__main__":
    evidence, timings = run()
    engine = load_growth().registered()
    result = {"evidence": evidence, "timings": timings}
    path = HERE / "calibration.json"
    if path.exists():
        engine.require(engine.read(path)["evidence"] == json.loads(engine.encode(evidence)), "The archived calibration evidence differs")
    else:
        engine.write_record(path, result)
    print(json.dumps(result, indent=2))
