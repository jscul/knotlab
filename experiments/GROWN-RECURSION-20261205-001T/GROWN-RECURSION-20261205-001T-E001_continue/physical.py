"""Continue the exact native N replicate-7 cursor after its last issued birth."""

from argparse import ArgumentParser
from copy import deepcopy
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
import os
from pathlib import Path
import resource
from subprocess import check_output
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
M = "GROWN-RECURSION-20261205-001M"
M_CODE = "880a150c711e605a725c035267923d4379689e69"
M_FILE = Path("experiments", M, f"{M}-E001_continue/physical.py")
N = "GROWN-RECURSION-20261205-001N"
N_SCIENCE = "1b50a4bae295536cea01290699c7a4bde2aaefbd"
N_OUTPUT = Path("artifacts", N, f"{N}-E001_strict")
N_TRIAL = N_OUTPUT / "suffixes/rep-7"
ORIGINAL_OFFSET = 49
MARK = 58
START = 60
CAP = MARK + 47
CLOSED_RAW = 43
PREREG = Path("research", TICKET, "preregistration.md")
CONTRACT = HERE.relative_to(ROOT) / "contract.json"


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


@cache
def native():
    """Load the sealed continuation and its own J/L dependencies."""
    path = ROOT / M_FILE
    frozen = check_output(["git", "show", f"{M_CODE}:{M_FILE.as_posix()}"], cwd=ROOT)
    require(path.read_bytes() == frozen, "The inherited M continuation adapter differs from its seal")
    spec = spec_from_file_location("t_sealed_m_physical", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    # L imports the four J modules by file name. Preserve a calling T reader's aliases.
    aliases = ("physical", "job", "source", "receiving")
    prior = {key: sys.modules.pop(key) for key in aliases if key in sys.modules}
    search_path = sys.path[:]
    try:
        module.l_marks()
    finally:
        for key in aliases:
            sys.modules.pop(key, None)
        sys.modules.update(prior)
        sys.path[:] = search_path
    return module


def engine():
    return native().engine()


def stamp(value):
    return native().stamp(value)


def write(path, value):
    """Issue a fresh receipt using the established experiment record format."""
    return native().write(path, value)


def enforce_budget():
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    resource.setrlimit(resource.RLIMIT_AS, (min(v for v in (soft, hard, 3 * 1024**3) if v >= 0), hard))
    cpus = os.sched_getaffinity(0)
    if len(cpus) > 1:
        os.sched_setaffinity(0, {min(cpus)})


def absolute_events(tape):
    return [native().l_marks().event_at(event, ORIGINAL_OFFSET, local)
            for local, event in enumerate(tape["accepted_events"], 1)]


@cache
def _fixed():
    """Authenticate the actual original roster, the first 49 births, and all 43 N offers."""
    old = native()
    trial, trial_ref = old.sealed_json(N_SCIENCE, N_TRIAL / "physical.json.gz")
    stop, stop_ref = old.sealed_json(N_SCIENCE, N_TRIAL / "stop.json")
    binding, binding_ref = old.sealed_json(N_SCIENCE, N_OUTPUT / "binding.json")
    l_path = old.L_OUTPUT / "sources/group-5.json.gz"
    source, source_ref = old.sealed_json(old.L_SCIENCE, l_path)
    seeds, seed_ref = old.sealed_json(old.L_DESIGN, Path("research", old.L, "seeds.json"))
    expected = {"replicate": 7, "source_group": 5, "seed": trial["seed"]}
    require(binding["schedule"][-1] == expected and expected in seeds["streams"] and stop["seed"] == trial["seed"]
            and stop["replicate"] == 7 and stop["source_group"] == 5 and stop["start"] == ORIGINAL_OFFSET
            and stop["evidence_sha256"]["physical.json.gz"] == trial_ref["sha256"],
            "The sealed physical receipt is not the selected original replicate")
    origin = source["origin"]
    base = tuple(map(tuple, origin["base"]))
    seed_base = tuple(map(tuple, origin["stage"]))
    start_births = tuple(map(tuple, origin["births"]))
    start_events = origin["events"]
    known = tuple(map(tuple, trial["births"]))
    stage = seed_base + known
    evidence = binding["source"]
    require(evidence["sealed_L_source"] == source_ref and stamp(origin) == evidence["real_and_paid_rosters_sha256"]
            and stamp(seed_base) == evidence["source_stage_sha256"] == trial["whole_source_stage"]
            and len(base) == 32 and len(start_births) == len(start_events) == ORIGINAL_OFFSET
            and seed_base == base + start_births and len(set(stage)) == len(stage)
            and source["birth"] == origin["birth"] == trial["birth_offset"] == ORIGINAL_OFFSET
            and stop["end"] == trial["terminal_absolute_birth"] == START
            and len(known) == trial["terminal_birth"] == START - ORIGINAL_OFFSET
            and stop["raw_offers"] == len(trial["raw"]) == CLOSED_RAW
            and stop["physical_raw_sha256"] == trial["raw_sha256"] == stamp(trial["raw"])
            and stop["end_stage_sha256"] == trial["stage_sha256"] == stamp(stage)
            and trial["starting_accepted_position"] == 0,
            "The underlying lower roster or the absolute and seed-local clocks differ from N")
    require(trial["stop"] == "observer" and trial["decision"] == stop["decision"] ==
            {"phase": "permanent_loss", "birth": 60, "closure": {"already_unpaid": ["omit_J"]}},
            "The recorded stopping decision for the earlier N reading changed")
    require(trial["absolute_accepted_events"] == absolute_events(trial), "The sealed native events changed on the absolute clock")
    events = tuple(start_events + trial["absolute_accepted_events"])
    births = start_births + known
    cursor = base
    for age, (law, event) in enumerate(zip(births, events, strict=True), 1):
        pair, third = tuple(event["held_pair"]), event["third"]
        require(age == event["birth"] and law == tuple(event["knot"]) == tuple(sorted((*pair, third)))
                and event["verdict"] == "accepted" and law not in cursor
                and event["payer_roster_indices"] == [i for i, written in enumerate(cursor) if set(pair) < set(written)]
                and bool(event["payer_roster_indices"]), "An accepted event lacks its literal physical payer or chronology")
        cursor += (law,)
        require(stamp(cursor) == event["stage_sha256"], "An accepted event belongs to a different physical prefix")
    require(cursor == stage and events[7]["knot"] == [12, 24, 28]
            and events[53]["knot"] == [23, 28, 35] and events[57]["knot"] == [29, 35, 45]
            and events[58]["knot"] == [4, 7, 46] and events[59]["knot"] == [22, 29, 45],
            "The source births or the already issued post-mark births differ")
    old.checkpoint_eligible(trial)
    return {"base": base, "births": births, "events": events, "stage": stage, "seed_base": seed_base,
            "tape": trial, "mark_birth": MARK, "start_birth": START, "absolute_cap": CAP,
            "old_reading_stop": trial["decision"], "refs": {"physical": trial_ref, "stop": stop_ref,
            "N_binding": binding_ref, "L_source": source_ref, "original_seed_register": seed_ref,
            "native_continuation": old.sealed(M_CODE, M_FILE)[1]}}


def fixed():
    """Return a separate copy of the sealed prefix for a scientific observer."""
    return deepcopy(_fixed())


def authorize(design_seal, code_seal):
    """Bind this adapter and the registered stop to the immutable N source."""
    require(design_seal and code_seal, "New physical offers require the design and code seals")
    for earlier, later in ((N_SCIENCE, design_seal), (design_seal, code_seal)):
        check_output(["git", "merge-base", "--is-ancestor", earlier, later], cwd=ROOT)
    old = native()
    references = {}
    for label, path in (("preregistration", PREREG), ("contract", CONTRACT)):
        raw, ref = old.sealed(design_seal, path)
        require(raw == (ROOT / path).read_bytes() == old.sealed(code_seal, path)[0],
                "The physical registration differs from its frozen bytes")
        references[label] = ref
    code, ref = old.sealed(code_seal, HERE.relative_to(ROOT) / "physical.py")
    require(code == Path(__file__).read_bytes(), "The running physical adapter differs from its code seal")
    return {**references, "physical_code": ref, "predecessors": deepcopy(_fixed()["refs"])}


def _continue(case, preceding, absolute_cap, observer):
    """Use the sealed M live cursor validator on the N seed-local clock."""
    old = native()
    base = case["seed_base"]
    previous_events = absolute_events(preceding)
    starting_age = ORIGINAL_OFFSET + preceding["terminal_birth"]
    last_raw = preceding["checkpoint"]["at_raw_draw"]
    require(starting_age < absolute_cap <= CAP and preceding["seed"] == case["tape"]["seed"],
            "The requested physical extension changes the original seed or exceeds the accepted-birth cap")
    decisions, events = [], []

    def accepted(local, law, stage, *, offer):
        event = old.l_marks().event_at(offer, ORIGINAL_OFFSET, local)
        require(event["birth"] == starting_age + len(events) + 1 and not decisions
                and event["raw_draw"] > last_raw and event["stage_sha256"] == stamp(stage),
                "The live observer did not receive the exact next accepted event")
        events.append(event)
        result = observer(event["birth"], law, stage, offer=event)
        if result is not None:
            require(isinstance(result, dict) and result.get("birth") == event["birth"],
                    "A scientific stop must identify its exact accepted birth")
            decisions.append(result)
        return result

    tape = old.checked_extension(base, preceding, absolute_cap - ORIGINAL_OFFSET, accepted)
    boundary = tape["live_pre_draw_boundary"]
    require(boundary["absolute_birth"] == old.OFFSET + preceding["terminal_birth"]
            and boundary["raw_already_closed"] == last_raw and boundary["next_raw_draw"] == last_raw + 1
            and boundary["rng_state_sha256"] == preceding["checkpoint"]["rng_state_sha256"]
            and boundary["gate_bank_sha256"] == preceding["checkpoint"]["gate_bank_sha256"],
            "The inherited cursor proof does not bind the next draw to the N checkpoint")
    boundary["absolute_birth"] = starting_age
    terminal_age = ORIGINAL_OFFSET + tape["terminal_birth"]
    require(len(events) == terminal_age - starting_age > 0 and previous_events + events == absolute_events(tape)
            and old.plain(decisions[0] if decisions else None) == tape["decision"]
            and (bool(decisions) or terminal_age == absolute_cap), "The native and scientific endpoints differ")
    return {**tape, "birth_offset": ORIGINAL_OFFSET, "absolute_start_birth": starting_age,
            "terminal_absolute_birth": terminal_age, "registered_absolute_cap": absolute_cap,
            "requested_native_birth_cap": absolute_cap - ORIGINAL_OFFSET,
            "absolute_accepted_events": previous_events + events, "segment_absolute_accepted_events": events,
            "segment_raw_offers": len(tape["raw"]) - last_raw, "predecessor_raw_cursor": last_raw,
            "first_new_raw_draw": last_raw + 1, "predecessor_rng_reused": True, "resumed_from_sha256": stamp(preceding)}


def extend(observer, *, design_seal, code_seal):
    """Expose the unchanged stream after raw 43, stopping at the observer or birth 105."""
    enforce_budget()
    authority = authorize(design_seal, code_seal)
    case = _fixed()
    require(callable(observer) and case["start_birth"] == START and case["tape"]["checkpoint"]["at_raw_draw"] == CLOSED_RAW,
            "The requested observer or continuation boundary is invalid")
    return {**_continue(case, case["tape"], CAP, observer), "T_authority": authority}


def calibrate():
    """Check the boundary and an already issued continuation without opening raw 44."""
    enforce_budget()
    started = perf_counter()
    old, case = native(), _fixed()
    tape, base = case["tape"], case["seed_base"]
    upper = engine().upper_engine()
    checkpoint = upper.checkpoint_state(base, tape["seed"], tuple(map(tuple, tape["births"])), tape["raw"], tape["refusals"])
    require(old.plain(checkpoint) == tape["checkpoint"], "The exact N proposal or gate-bank cursor could not be rebuilt")
    checkpoint_seconds = perf_counter() - started

    # Reproduce only already issued raw offers, stopping at the earlier actual mark.
    early = engine()._stream(base, tape["seed"], MARK - ORIGINAL_OFFSET, lambda *args, **kwargs: None)
    cutoff = early["checkpoint"]["at_raw_draw"]
    require(early["terminal_birth"] == MARK - ORIGINAL_OFFSET and cutoff == 27
            and early["raw"] == tape["raw"][:cutoff] and early["stage_sha256"] == case["events"][MARK-1]["stage_sha256"],
            "The closed event at actual birth 58 changed")
    observed = []

    def observe(age, law, stage, *, offer):
        require(offer == case["events"][age-1] and tuple(law) == tuple(offer["knot"])
                and stage == case["base"] + case["births"][:age],
                "An archived continuation birth changed its native payer, gate verdict or prefix")
        observed.append(offer)
        return tape["decision"] if age == START else None

    continued = _continue(case, early, START, observe)
    require(continued["raw"] == tape["raw"] and continued["refusals"] == tape["refusals"]
            and continued["accepted_events"] == tape["accepted_events"] and old.plain(continued["checkpoint"]) == tape["checkpoint"]
            and continued["stage_sha256"] == tape["stage_sha256"] and continued["decision"] == tape["decision"]
            and observed == list(case["events"][MARK:START]),
            "The closed continuation did not reproduce both clocks, both accepted knots and the exact N stop")
    return {"predecessors": case["refs"], "source_mark_birth": MARK, "live_start_birth": START, "last_issued_raw_offer": CLOSED_RAW,
            "next_raw_offer_unopened": CLOSED_RAW + 1, "scheduled_absolute_cap": CAP, "additional_accepted_births_available": CAP - START,
            "closed_prefix": {"stage_sha256": tape["stage_sha256"], "raw_sha256": tape["raw_sha256"],
                              "rng_state_sha256": checkpoint["rng_state_sha256"], "gate_bank_sha256": checkpoint["gate_bank_sha256"]},
            "archived_native_resume_boundary": continued["live_pre_draw_boundary"],
            "archived_proposal_replay": continued["restored_proposal_replay"], "archived_accepted_events": observed,
            "earlier_reading_stop": tape["decision"], "new_draws": 0, "cpu_count": len(os.sched_getaffinity(0)),
            "max_address_space_bytes": resource.getrlimit(resource.RLIMIT_AS)[0],
            "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "checkpoint_reconstruction_seconds": checkpoint_seconds, "total_seconds": perf_counter()-started}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--calibrate", action="store_true", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    write(args.output, calibrate())
