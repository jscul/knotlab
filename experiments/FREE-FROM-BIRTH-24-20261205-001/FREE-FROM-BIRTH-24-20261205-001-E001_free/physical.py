"""Fork the actual birth-24 roster and keep one fresh offer tape per seed."""

from copy import deepcopy
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
PRIOR = "FROM-UNSELECTED-LAYERS-20261205-001"
PRIOR_FAMILY = Path(PRIOR) / f"{PRIOR}-E001_free"
PRIOR_CODE = ROOT / "experiments" / PRIOR_FAMILY / "growth.py"
PRIOR_SEAL = "ee2fc34449ec51180e75f15ff77536f7277bbc32"
SOURCE_GROUP = 2
BIRTH_OFFSET = 24
GROUPS = tuple(range(8))
SEED_START = 202612052383000
WINDOWS = {"K": 64, "N": 96, "use": 96}
PARENTS = {"K": None, "N": "K", "use": "N"}


@cache
def prior():
    saved = subprocess.check_output(["git", "show", f"{PRIOR_SEAL}:{PRIOR_CODE.relative_to(ROOT)}"], cwd=ROOT)
    if PRIOR_CODE.read_bytes() != saved:
        raise ValueError("The inherited physical generator differs from its seal")
    spec = spec_from_file_location("_free_from_birth_24_prior_growth", PRIOR_CODE)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def registered():
    return prior().registered()


def _read_fixed():
    engine = registered()
    archive = ROOT / "artifacts" / PRIOR_FAMILY
    filename = f"group-{SOURCE_GROUP}.json"
    paths = (archive / "donors" / filename, archive / "formation" / filename)
    engine.check_seal(PRIOR_SEAL, paths)
    donor, formed = map(engine.read, paths)
    base = prior().checked_base(SOURCE_GROUP, donor)
    mark = formed["decision"]
    births = tuple(map(tuple, formed["births"]))
    events = tuple(formed["accepted_events"])
    actual = base + births
    engine.require(len(base) == 34 and len(births) == len(events) == BIRTH_OFFSET
                   and formed["phase"] == "enrollment" and formed["terminal_birth"] == BIRTH_OFFSET
                   and formed["stop"] == "observer" and formed["markers"] == {"M": BIRTH_OFFSET}
                   and formed["authority"] == prior().schedule(SOURCE_GROUP) and formed["group"] == SOURCE_GROUP
                   and formed["seed"] == formed["authority"]["growth"]["upper_seed"]
                   and formed["donor_sha256"] == engine.digest(donor) and formed["whole_source_stage"] == engine.digest(base)
                   and mark["phase"] == "M" and mark["birth"] == BIRTH_OFFSET and tuple(mark["knot"]) == births[-1]
                   and formed["stage_sha256"] == mark["stage_sha256"] == engine.digest(actual),
                   "The fixed fork requires precisely the actual group-2 formation through birth 24")

    raw = formed["raw"]
    raw_accepted = (row for row in raw if row[5] == "accepted")
    engine.require(formed["raw_sha256"] == engine.digest(raw) and raw[-1][0] == events[-1]["raw_draw"] == len(raw)
                   and formed["checkpoint"]["at_birth"] == BIRTH_OFFSET and formed["checkpoint"]["at_raw_draw"] == len(raw)
                   and formed["accepted_gate_checks"]["individual_prefixes"]["prefixes_certified"] == BIRTH_OFFSET,
                   "The archived formation raw clock or accepted stage receipts differ")
    for birth, (law, event, row) in enumerate(zip(births, events, raw_accepted, strict=True), 1):
        before = base + births[:birth - 1]
        pair = event["held_pair"]
        payers = [i for i, old in enumerate(before) if set(pair) < set(old)]
        engine.require(event["birth"] == birth and tuple(event["knot"]) == law and event["verdict"] == "accepted"
                       and tuple(sorted((*pair, event["third"]))) == law and payers and event["payer_roster_indices"] == payers
                       and row == [event["raw_draw"], birth, pair, event["third"], list(law), "accepted", event["gate_reason"]]
                       and event["stage_sha256"] == engine.digest(before + (law,)),
                       f"The archived actual draw or full roster differs at birth {birth}")

    reference = {"seal": PRIOR_SEAL, "group": SOURCE_GROUP, "birth": BIRTH_OFFSET,
                 "donor": engine.reference(paths[0]), "formation": engine.reference(paths[1]),
                 "donor_seed": donor["seed"], "donor_sha256": engine.digest(base),
                 "original_upper_seed": formed["seed"], "original_raw_draws": len(raw), "original_raw_sha256": formed["raw_sha256"],
                 "events_sha256": engine.digest(events), "stage_sha256": engine.digest(actual)}
    return {"donor": base, "base": base, "births": births, "events": events, "stage": actual,
            "mark": mark, "reference": reference}, formed


def fixed():
    """Read the sealed lower layer and its unaltered 24 accepted formation events."""
    return _read_fixed()[0]


def _absolute(offer, offset, local_birth):
    birth = offset + local_birth
    return {**offer, "birth": birth, "absolute_birth": birth, "local_birth": local_birth, "birth_offset": offset}


def _advance(kind, stage, seed, offset, observer, *, parent=None, previous=None):
    engine = registered()
    previous_kind = PARENTS[kind]
    if previous_kind is None:
        engine.require(parent is None, "K must start from the originally frozen roster")
        start = 0
        markers = {"M": offset}
    else:
        engine.require(parent is not None and parent["phase"] == previous_kind and parent["stop"] == "observer"
                       and parent["decision"] and parent["birth_offset"] == offset,
                       f"The {kind} window requires its stopped {previous_kind} phase")
        start = parent["terminal_birth"]
        markers = dict(parent["markers"])
        engine.require(markers[previous_kind] == parent["terminal_absolute_birth"] == offset + start
                       and parent["phase_start_birth"] < offset + start <= parent["requested_absolute_cap"]
                       == parent["phase_start_birth"] + WINDOWS[previous_kind], "The earlier marker lies outside its own window")

    local_cap = start + WINDOWS[kind]
    parent_hash = engine.digest(parent) if parent is not None else None
    if previous is not None:
        engine.require(previous["phase"] == kind and previous["phase_parent_sha256"] == parent_hash
                       and previous["birth_offset"] == offset and previous["phase_start_birth"] == offset + start
                       and previous["requested_local_cap"] == local_cap and start < previous["terminal_birth"] < local_cap
                       and previous["stop"] == "observer" and previous["decision"], "The provisional receipt belongs to a different window")
        if parent is not None:
            engine.require(previous["raw"][:len(parent["raw"])] == parent["raw"], "The stopped segment changes its preceding raw tape")

    checkpoint = previous if previous is not None else parent
    if checkpoint is not None:
        state = checkpoint["checkpoint"]
        engine.require(engine.digest(state["rng_state"]) == state["rng_state_sha256"]
                       and engine.digest(state["gate_bank"]) == state["gate_bank_sha256"], "The saved proposal or gate state differs")
    events = []

    def observe(local, knot, full_stage, *, offer):
        event = _absolute(offer, offset, local)
        events.append(event)
        return observer(event["birth"], knot, full_stage, offer=deepcopy(event))

    result = engine._stream(stage, seed, local_cap, observe, previous=checkpoint)
    end = result["terminal_birth"]
    before = checkpoint["accepted_events"] if checkpoint is not None else []
    if kind in ("K", "N") and result["decision"] is not None:
        markers[kind] = offset + end
    result.update(accepted_events=list(before) + events, new_accepted_events=events, birth_offset=offset,
                  terminal_local_birth=end, terminal_absolute_birth=offset + end,
                  requested_local_cap=local_cap, requested_absolute_cap=offset + local_cap,
                  phase=kind, markers=markers, phase_start_birth=offset + start, phase_parent_sha256=parent_hash,
                  resumed_from_sha256=engine.digest(previous) if previous is not None else None)
    return result


def phase(kind, index, observer, parent=None, *, previous=None, output=None):
    """After runner authorization, observe one bounded section of the fresh tape.

    The observer receives ``(absolute_birth, knot, full_stage, offer=event)``.
    Raw accepted positions and checkpoint clocks are seed-local. The output
    includes cumulative fresh births and events, with the fixed origin separate.
    Pass a stopped, independently rejected segment as ``previous`` to continue
    that window from the next raw draw without changing its registered cap.
    """
    engine = registered()
    engine.require(kind in WINDOWS and type(index) is int and index in GROUPS, "Expected a registered phase and group")
    if output is not None:
        output = Path(output)
        engine.require(not output.exists(), "The physical phase ledger already exists")
    source = fixed()
    seed = SEED_START + index
    for record in (parent, previous):
        if record is not None:
            engine.require(record["group"] == index and record["seed"] == seed and record["origin"] == source["reference"],
                           "The stopped segment belongs to a different fresh seed or fixed origin")
    result = _advance(kind, source["stage"], seed, BIRTH_OFFSET, observer, parent=parent, previous=previous)
    result.update(group=index, origin=source["reference"])
    if output is not None:
        engine.write_record(output, result)
    return result
