"""Grow the registered continuations from the same sealed physical stage."""

from copy import deepcopy
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = "PAIRED-SOURCE-GROWTH-20261205-001"
PRIOR_FAMILY = Path(PRIOR) / f"{PRIOR}-E001_free"
ARCHIVE = Path("artifacts") / PRIOR_FAMILY
GROWTH = Path("experiments") / PRIOR_FAMILY / "growth.py"
GROWTH_SEAL = "8b592a07d54615ba085e8ff3536ecbdb5beb626b"
DONOR_SEAL = "89ea3155a063b30952846670e4765a7aa3dd2ad2"
HISTORY_SEAL = "55734fa180593362cf7ee8ef0c31ce4f3a72f5ad"
SOURCE_GROUP = 1
BIRTH_OFFSET = 51
CAP = 96
GROUPS = tuple(range(8))
SEED_START = 202612052376000


def _sealed_bytes(path, revision):
    return subprocess.check_output(["git", "show", f"{revision}:{path.as_posix()}"], cwd=ROOT)


@cache
def _prior_growth():
    path = ROOT / GROWTH
    if path.read_bytes() != _sealed_bytes(GROWTH, GROWTH_SEAL):
        raise ValueError("The paired-source growth adapter differs from its seal")
    spec = spec_from_file_location("_further_use_prior_growth", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def registered():
    return _prior_growth().registered()


def _reference(path, revision, raw):
    return {"path": path.as_posix(), "revision": revision, "sha256": sha256(raw).hexdigest()}


def _array_prefix(text, key, count):
    """Decode only the requested entries of an array in the compact sealed record."""
    marker = f'"{key}":['
    position = text.index(marker) + len(marker)
    decode = json.JSONDecoder().raw_decode
    items = []
    for index in range(count):
        if index:
            if text[position] != ",":
                raise ValueError(f"The archive has fewer than {count} entries for {key}")
            position += 1
        item, position = decode(text, position)
        items.append(item)
    return tuple(items)


def origin():
    """Return the original donor and the fixed accepted prefix through birth 51."""
    growth = _prior_growth()
    engine = growth.registered()
    donor_path = ARCHIVE / f"donors/group-{SOURCE_GROUP}.json"
    history_path = ARCHIVE / f"later/group-{SOURCE_GROUP}.json"
    donor_raw = _sealed_bytes(donor_path, DONOR_SEAL)
    history_raw = _sealed_bytes(history_path, HISTORY_SEAL)
    donor = growth.checked_base(SOURCE_GROUP, json.loads(donor_raw))
    text = history_raw.decode("ascii")
    births = tuple(map(tuple, _array_prefix(text, "births", BIRTH_OFFSET)))
    events = _array_prefix(text, "accepted_events", BIRTH_OFFSET)
    stage = donor + births

    raw_draw = 0
    for birth, (knot, event) in enumerate(zip(births, events, strict=True), start=1):
        before = stage[:len(donor) + birth - 1]
        pair = tuple(event["held_pair"])
        payers = [i for i, law in enumerate(before) if all(v in law for v in pair)]
        engine.require(
            event["birth"] == birth and event["raw_draw"] > raw_draw and event["verdict"] == "accepted"
            and tuple(event["knot"]) == knot == tuple(sorted((*pair, event["third"])))
            and payers and event["payer_roster_indices"] == payers
            and event["stage_sha256"] == engine.digest(before + (knot,)),
            f"The sealed donor or physical prefix differs at birth {birth}",
        )
        raw_draw = event["raw_draw"]

    return {"donor": donor, "births": births, "events": events, "stage": stage,
            "reference": {"donor": _reference(donor_path, DONOR_SEAL, donor_raw),
                          "history": _reference(history_path, HISTORY_SEAL, history_raw),
                          "birth": BIRTH_OFFSET, "stage_sha256": engine.digest(stage)}}


def _generate(stage, seed, cap, offset, observer):
    engine = registered()
    events = []

    def observe(birth, knot, full_stage, *, offer):
        event = {**offer, "local_birth": birth, "absolute_birth": offset + birth}
        events.append(event)
        return observer(birth, knot, full_stage, offer=deepcopy(event))

    result = engine._stream(stage, seed, cap, observe)
    end = result["terminal_birth"]
    result.update(accepted_events=events, new_accepted_events=events, birth_offset=offset,
                  terminal_local_birth=end, terminal_absolute_birth=offset + end,
                  requested_local_cap=cap, requested_absolute_cap=offset + cap)
    return result


def run(index, observer, output):
    """Write one suffix after the caller has verified its seals and group order.

    The observer and raw ledger use the suffix's one-based birth and draw
    clocks. Each accepted event also gives its absolute birth and the indices
    of all laws holding the drawn pair on the full preceding roster.
    """
    engine = registered()
    engine.require(type(index) is int and index in GROUPS, "Expected a group from zero through seven")
    output = Path(output)
    engine.require(not output.exists(), "The continuation ledger already exists")
    source = origin()
    result = _generate(source["stage"], SEED_START + index, CAP, BIRTH_OFFSET, observer)
    result.update(group=index, origin=source["reference"])
    engine.write_record(output, result)
    return result
