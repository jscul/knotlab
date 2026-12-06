"""Fork the actual sealed birth-58 stage and record its fresh offer tapes."""

from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from subprocess import check_output


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = "ONE-READING-AFTER-46-20261205-001"
PREVIOUS_CODE = Path("experiments") / PREVIOUS / f"{PREVIOUS}-E001_free/physical.py"
PREVIOUS_SEAL = "cbc4bea80e9ab4d0e4f4deaca4ac8e6234efa93d"
SOURCE_RECEIPT = Path("research") / PREVIOUS / "source58/result.json"
PREFIX = "REQUEST-AND-FURTHER-USE-20261205-001"
PREFIX_CODE = Path("experiments") / PREFIX / f"{PREFIX}-E001_two_tests/branches.py"
PREFIX_SEAL = "26ae6d9941b86ff7fbf46e8e8e016c25e1862bd6"
SOURCE = "FREE-FROM-BIRTH-24-20261205-001"
SOURCE_SEAL = "0408e5ca0902bee45e9ebd83af0bdee48f8135af"
SOURCE_STREAM = 6
SOURCE_TAPE = Path("artifacts") / SOURCE / f"{SOURCE}-E001_free/streams/stream-{SOURCE_STREAM}/N.json"
BIRTH_OFFSET = 58
CAP = 47
GROUPS = tuple(range(8))
SEED_START = 202612052387000
STAGE_SHA256 = "712d99bc2925968fca1e04cba39224b4024c3158a4975f31645f1df57c70f00f"


def _git(seal, path):
    return check_output(["git", "show", f"{seal}:{path.as_posix()}"], cwd=ROOT)


@cache
def _load(seal, path):
    source = ROOT / path
    if source.read_bytes() != _git(seal, path):
        raise ValueError(f"The inherited physical helper differs from its seal: {path}")
    spec = spec_from_file_location(f"_free_reading_from_58_{source.stem}", source)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def prior():
    return _load(PREVIOUS_SEAL, PREVIOUS_CODE)


def registered():
    return prior().registered()


def _archived_tape():
    raw = _git(SOURCE_SEAL, SOURCE_TAPE)
    take = _load(PREFIX_SEAL, PREFIX_CODE)._array_prefix
    return raw.decode("ascii"), take, {"seal": SOURCE_SEAL, "path": SOURCE_TAPE.as_posix(), "sha256": sha256(raw).hexdigest()}


def fixed():
    """Return the original 34-knot donor and all actual writes through birth 58."""
    engine = registered()
    source_physical = prior().prior()
    mother = source_physical.fixed()
    prefix = mother["reference"]
    tape, take, tape_ref = _archived_tape()
    start, seed = prefix["birth"], source_physical.SEED_START + SOURCE_STREAM
    count = BIRTH_OFFSET - start
    suffix = tuple(map(tuple, take(tape, "births", count)))
    accepted = take(tape, "accepted_events", count)
    terminal = accepted[-1]
    raw = take(tape, "raw", terminal["raw_draw"])
    engine.require(len(mother["base"]) == 34 and set().union(*mother["base"]) == set(range(27)) and start == 24
                   and tape.startswith(f'{{"seed":{seed},') and engine.digest(mother["stage"]) == prefix["stage_sha256"]
                   and len(raw) == 111 and sum(row[5] == "accepted" for row in raw) == count
                   and all(row[0] == n for n, row in enumerate(raw, 1)), "The archive does not begin at the fixed birth-24 fork")
    stage = mother["stage"]
    kept = (row for row in raw if row[5] == "accepted")
    for local, (law, event, row) in enumerate(zip(suffix, accepted, kept, strict=True), 1):
        pair = event["held_pair"]
        donors = [i for i, written in enumerate(stage) if set(pair) < set(written)]
        engine.require(law not in stage and len(set(law)) == 3 and law[-1] <= 1 + max(map(max, stage))
                       and donors and donors == event["payer_roster_indices"] and event["birth_offset"] == start
                       and event["local_birth"] == local and event["birth"] == event["absolute_birth"] == start + local
                       and event["verdict"] == "accepted" and tuple(sorted((*pair, event["third"]))) == tuple(event["knot"]) == law
                       and row == raw[event["raw_draw"] - 1]
                       == [event["raw_draw"], local, pair, event["third"], list(law), "accepted", event["gate_reason"]],
                       f"The original draw or payer differs at birth {start + local}")
        stage += (law,)
        engine.require(engine.digest(stage) == event["stage_sha256"], f"The original stage differs at birth {start + local}")
    births, events = mother["births"] + suffix, mother["events"] + accepted
    repeat = events[45]
    engine.require(len(births) == len(events) == BIRTH_OFFSET and set().union(*stage) == set(range(45))
                   and engine.digest(stage) == terminal["stage_sha256"] == STAGE_SHA256
                   and raw[-1][0] == terminal["raw_draw"] and births[-1] == (6, 15, 44)
                   and terminal["held_pair"] == [6, 15] and terminal["third"] == 44
                   and repeat["birth"] == 46 and repeat["knot"] == [4, 13, 29] and repeat["held_pair"] == [13, 29],
                   "The terminal stage is not the verified actual birth-58 source")
    reference = {"seal": SOURCE_SEAL, "stream": SOURCE_STREAM, "birth": BIRTH_OFFSET,
                 "parent": prefix, "history_tape": tape_ref, "history_seed": seed,
                 "history_raw_draws": len(raw), "history_raw_sha256": engine.digest(raw),
                 "shared_upper_offers": prefix["original_raw_draws"] + len(raw),
                 "events_sha256": engine.digest(events), "stage_sha256": STAGE_SHA256,
                 "stage_receipt": {"seal": PREVIOUS_SEAL, "path": SOURCE_RECEIPT.as_posix()}}
    markers = {"M": mother["mark"], "K": {"phase": "K", "birth": 46, "knot": repeat["knot"],
                                           "payer": repeat["held_pair"], "stage_sha256": repeat["stage_sha256"]},
               "source": {"birth": BIRTH_OFFSET, "knot": terminal["knot"], "payer": terminal["held_pair"],
                          "stage_sha256": STAGE_SHA256}}
    return {"base": mother["base"], "donor": mother["base"], "births": births, "events": events,
            "stage": stage, "markers": markers, "reference": reference}


def phase(index, observe, *, previous=None, output=None):
    """Observe a bounded fresh tape after runner authorization.

    The callback receives ``(absolute_birth, knot, full_stage, offer=event)``.
    A nonempty decision stops before the next draw. Raw and checkpoint clocks
    are seed-local. ``previous`` resumes an independently rejected stop.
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
                       and engine.digest(checkpoint["gate_bank"]) == checkpoint["gate_bank_sha256"], "The saved proposal or gate state differs")
    result = prior()._stream(source["stage"], seed, BIRTH_OFFSET, CAP, observe, previous=previous)
    result.update(group=index, origin=source["reference"])
    if output is not None:
        engine.write_record(output, result)
    return result
