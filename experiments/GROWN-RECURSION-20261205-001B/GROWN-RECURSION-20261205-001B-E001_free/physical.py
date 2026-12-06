"""Run the observed two-window continuation on one chronological proposal tape."""

from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from subprocess import check_output


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "FREE-READING-FROM-58-20261205-001"
PARENT_SEAL = "311ac657c4a46d35f66fc054f17dffd50480d119"
FAMILY = Path(PARENT) / f"{PARENT}-E001_free"
BIRTH_OFFSET, FIRST_CAP, NEXT_CAP = 58, 47, 47
GROUPS = tuple(range(8))
SEED_START = 202612053392000
STAGE_SHA256 = "712d99bc2925968fca1e04cba39224b4024c3158a4975f31645f1df57c70f00f"


@cache
def inherited(name):
    """Load one of the frozen birth-58 implementations."""
    relative = Path("experiments") / FAMILY / f"{name}.py"
    source = ROOT / relative
    raw = check_output(["git", "show", f"{PARENT_SEAL}:{relative.as_posix()}"], cwd=ROOT)
    if source.read_bytes() != raw:
        raise ValueError(f"The inherited birth-58 module differs from its seal: {name}")
    spec = spec_from_file_location(f"_observed_recursion_parent_{name}", source)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def registered():
    return inherited("physical").registered()


def fixed():
    """Use the actual closed prefix through 58 without adding a selected write."""
    source = inherited("physical").fixed()
    ref = source["reference"]
    registered().require(ref["birth"] == BIRTH_OFFSET and ref["shared_upper_offers"] == 184
                         and ref["stage_sha256"] == STAGE_SHA256 and len(source["base"]) == 34
                         and len(source["births"]) == len(source["events"]) == BIRTH_OFFSET
                         and source["events"][-1]["knot"] == [6, 15, 44] and source["events"][-1]["raw_draw"] == 111,
                         "The observed experiment must start on the recorded birth-58 root")
    return source


def _phase(source, seed, observe, *, previous=None):
    """Run a first window or resume after its actual qualifying birth."""
    engine = registered()
    offset = source["reference"]["birth"]
    cap, start, milestone = FIRST_CAP, offset, None
    window = "first"
    if previous is not None:
        mark = previous["terminal_birth"]
        milestone = offset + mark
        engine.require(previous["window"] == "first" and previous["seed"] == seed
                       and previous["origin"] == source["reference"] and previous["birth_offset"] == offset
                       and previous["requested_local_cap"] == FIRST_CAP and previous["stop"] == "observer"
                       and 0 < mark <= FIRST_CAP and previous["terminal_absolute_birth"] == milestone
                       and previous["decision"]["birth"] == milestone
                       and previous["accepted_events"][-1]["birth"] == milestone
                       and previous["raw"][-1][0] == previous["accepted_events"][-1]["raw_draw"],
                       "A second window must resume the exact actually observed first mark")
        checkpoint = previous["checkpoint"]
        engine.require(engine.digest(checkpoint["rng_state"]) == checkpoint["rng_state_sha256"]
                       and engine.digest(checkpoint["gate_bank"]) == checkpoint["gate_bank_sha256"], "The saved proposal or gate state differs")
        cap, start, window = mark + NEXT_CAP, milestone, "second"
    stream = inherited("physical").prior()._stream
    tape = stream(source["stage"], seed, offset, cap, observe, previous=previous)
    tape.update(window=window, window_start_birth=start, first_mark_birth=milestone, origin=source["reference"])
    if previous is not None:
        count, draws = previous["terminal_birth"], len(previous["raw"])
        engine.require(tape["starting_accepted_position"] == count and tape["raw"][:draws] == previous["raw"]
                       and tape["accepted_events"][:count] == previous["accepted_events"]
                       and tape["resumed_from_sha256"] == engine.digest(previous), "The second window changes the real tape through the first mark")
    return tape


def phase(index, observe, *, previous=None, output=None):
    """Observe genuine accepted writes; after a first mark pass that ledger to resume.

    ``observe(absolute_birth, knot, full_stage, offer=event)`` receives the
    accepted write before the next raw offer. A nonempty decision with its
    absolute ``birth`` stops. The second window has 47 more accepted positions.
    """
    engine = registered()
    engine.require(type(index) is int and index in GROUPS, "Expected the registered stream index")
    if output is not None:
        output = Path(output)
        engine.require(not output.exists(), "The continuation ledger already exists")
    if previous is not None:
        engine.require(previous["group"] == index, "Cannot resume another registered history")
    tape = _phase(fixed(), SEED_START + index, observe, previous=previous)
    tape["group"] = index
    if output is not None:
        engine.write_record(output, tape)
    return tape
