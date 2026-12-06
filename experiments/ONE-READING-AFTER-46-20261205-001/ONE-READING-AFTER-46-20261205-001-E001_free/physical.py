"""Fork the sealed birth-46 roster and retain each new physical offer tape."""

from copy import deepcopy
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = "FREE-FROM-BIRTH-24-20261205-001"
FAMILY = Path(PRIOR) / f"{PRIOR}-E001_free"
PRIOR_CODE = ROOT / "experiments" / FAMILY / "physical.py"
PRIOR_SEAL = "0408e5ca0902bee45e9ebd83af0bdee48f8135af"
SOURCE_STREAM = 6
BIRTH_OFFSET = 46
CAP = 47
GROUPS = tuple(range(8))
SEED_START = 202612052385000
STAGE_SHA256 = "559a2caaec74abb867b9374a4ae2b321952e80febce3a52e37a8deb88ee9d1c1"


@cache
def prior():
    raw = subprocess.check_output(["git", "show", f"{PRIOR_SEAL}:{PRIOR_CODE.relative_to(ROOT)}"], cwd=ROOT)
    if PRIOR_CODE.read_bytes() != raw:
        raise ValueError("The inherited physical generator differs from its seal")
    spec = spec_from_file_location("_one_reading_after_46_prior_physical", PRIOR_CODE)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def registered():
    return prior().registered()


def _read_fixed():
    engine = registered()
    mother = prior().fixed()
    prefix_ref = mother["reference"]
    path = ROOT / "artifacts" / FAMILY / f"streams/stream-{SOURCE_STREAM}/K.json"
    engine.check_seal(PRIOR_SEAL, (path,))
    tape = engine.read(path)
    offset = prefix_ref["birth"]
    seed = prior().SEED_START + SOURCE_STREAM
    base, prefix = mother["base"], mother["stage"]
    suffix = tuple(map(tuple, tape["births"]))
    continued_events = tuple(tape["accepted_events"])
    stage = prefix + suffix
    k = tape["decision"]
    engine.require(len(base) == 34 and offset == 24 and tape["origin"] == prefix_ref
                   and tape["group"] == SOURCE_STREAM and tape["seed"] == seed and tape["phase"] == "K"
                   and tape["stop"] == "observer" and tape["birth_offset"] == offset
                   and tape["terminal_absolute_birth"] == offset + len(suffix) == BIRTH_OFFSET
                   and tape["terminal_birth"] == tape["terminal_local_birth"] == len(suffix) == len(continued_events)
                   and tape["whole_source_stage"] == prefix_ref["stage_sha256"] == engine.digest(prefix)
                   and tape["stage_sha256"] == engine.digest(stage) == STAGE_SHA256
                   and k["phase"] == "K" and k["birth"] == BIRTH_OFFSET and k["stage_sha256"] == STAGE_SHA256
                   and tuple(k["knot"]) == suffix[-1] == (4, 13, 29) and tuple(k["payer"]) == (13, 29),
                   "The fixed origin is not the actual seventh continuation through its repeat at birth 46")

    raw = tape["raw"]
    engine.require(tape["raw_sha256"] == engine.digest(raw) and len(raw) == tape["counts"]["raw_offers"]
                   == tape["checkpoint"]["at_raw_draw"] == continued_events[-1]["raw_draw"]
                   and tape["checkpoint"]["at_birth"] == len(suffix)
                   and tape["accepted_gate_checks"]["individual_prefixes"]["prefixes_certified"] == len(suffix),
                   "The saved repeat tape has a different raw clock or accepted whole-stage checks")
    kept = (row for row in raw if row[5] == "accepted")
    for local, (knot, event, row) in enumerate(zip(suffix, continued_events, kept, strict=True), 1):
        before = prefix + suffix[:local - 1]
        pair = event["held_pair"]
        payers = [i for i, law in enumerate(before) if set(pair) < set(law)]
        engine.require(payers and event["payer_roster_indices"] == payers and event["verdict"] == "accepted"
                       and event["local_birth"] == local and event["birth"] == event["absolute_birth"] == offset + local
                       and event["birth_offset"] == offset and tuple(event["knot"]) == tuple(sorted((*pair, event["third"]))) == knot
                       and event["stage_sha256"] == engine.digest(before + (knot,))
                       and row == [event["raw_draw"], local, pair, event["third"], list(knot), "accepted", event["gate_reason"]],
                       f"The actual accepted offer or payer differs at birth {offset + local}")

    births = mother["births"] + suffix
    events = mother["events"] + continued_events
    reference = {"seal": PRIOR_SEAL, "stream": SOURCE_STREAM, "birth": BIRTH_OFFSET,
                 "parent": prefix_ref, "repeat_tape": engine.reference(path), "repeat_seed": seed,
                 "repeat_raw_draws": len(raw), "repeat_raw_sha256": tape["raw_sha256"],
                 "shared_upper_offers": prefix_ref["original_raw_draws"] + len(raw),
                 "events_sha256": engine.digest(events), "stage_sha256": STAGE_SHA256}
    return {"base": base, "donor": base, "births": births, "events": events, "stage": stage,
            "markers": {"M": mother["mark"], "K": k}, "reference": reference}, tape


def fixed():
    """Return the fixed donor and all physical accepted births through absolute 46."""
    return _read_fixed()[0]


def _stream(stage, seed, offset, cap, observe, previous=None):
    engine = registered()
    fresh = []

    def on_birth(local, knot, full_stage, *, offer):
        event = prior()._absolute(offer, offset, local)
        fresh.append(event)
        return observe(event["birth"], knot, full_stage, offer=deepcopy(event))

    result = engine._stream(stage, seed, cap, on_birth, previous=previous)
    old_events = previous["accepted_events"] if previous is not None else ()
    local_end = result["terminal_birth"]
    result.update(accepted_events=list(old_events) + fresh, new_accepted_events=fresh, birth_offset=offset,
                  terminal_local_birth=local_end, terminal_absolute_birth=offset + local_end,
                  requested_local_cap=cap, requested_absolute_cap=offset + cap,
                  resumed_from_sha256=engine.digest(previous) if previous is not None else None)
    return result


def phase(index, observe, *, previous=None, output=None):
    """Observe one authorized seed for at most 47 accepted births after 46.

    ``observe(absolute_birth, knot, full_stage, offer=event)`` returns a
    nonempty decision to stop before the next draw, or ``None`` to continue.
    Raw rows and checkpoints retain the seed-local clock. ``previous`` is an
    independently rejected provisional stop from the same seed and window.
    """
    engine = registered()
    engine.require(type(index) is int and index in GROUPS, "Expected a registered continuation index")
    if output is not None:
        output = Path(output)
        engine.require(not output.exists(), "The continuation ledger already exists")
    source = fixed()
    seed = SEED_START + index
    if previous is not None:
        engine.require(previous["group"] == index and previous["seed"] == seed and previous["origin"] == source["reference"]
                       and previous["birth_offset"] == BIRTH_OFFSET and previous["requested_local_cap"] == CAP
                       and previous["stop"] == "observer" and previous["decision"] and 0 < previous["terminal_birth"] < CAP,
                       "The stopped segment belongs to a different seed, window or fixed origin")
        checkpoint = previous["checkpoint"]
        engine.require(engine.digest(checkpoint["rng_state"]) == checkpoint["rng_state_sha256"]
                       and engine.digest(checkpoint["gate_bank"]) == checkpoint["gate_bank_sha256"],
                       "The saved proposal or gate state differs")
    result = _stream(source["stage"], seed, BIRTH_OFFSET, CAP, observe, previous=previous)
    result.update(group=index, origin=source["reference"])
    if output is not None:
        engine.write_record(output, result)
    return result
