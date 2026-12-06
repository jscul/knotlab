"""Fork the sealed history through birth 98 at its licensed birth-99 write."""

from collections import Counter
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = "FREE-READING-AFTER-65-20261205-001"
FAMILY = Path(PREVIOUS) / f"{PREVIOUS}-E001_free"
PARENT_SEAL = "3a2e1cbab25a078bbb4dba20ecf5b9d5881c5b4e"
PRIOR_CODE = Path("experiments") / FAMILY / "physical.py"
SOURCE_STREAM = 7
SOURCE_TAPE = Path("artifacts") / FAMILY / f"streams/stream-{SOURCE_STREAM}/physical.json"
SOURCE_RECEIPT = Path("research") / PREVIOUS / "next_payment/result.json"
ACTUAL_END, BIRTH_OFFSET, CAP = 98, 99, 47
GROUPS = tuple(range(8))
SEED_START = 202612053391000
ACTUAL_STAGE_SHA256 = "cb9698c31e83396e09354bee1404f6d2bc975da76a17dee3694917d6313da5fd"
STAGE_SHA256 = "a047cf9794b4808c2de135cb2bacb1910541d0a4a23beb90ac55f9fc40830f90"
LICENSED_KNOT, LICENSED_PAYER, LICENSED_THIRD = (25, 46, 58), (25, 58), 46
LICENSED_AXES, LICENSED_WORDS = (46, 4, 44, 58), ("0000", "1111")


def archive(path):
    raw = check_output(["git", "show", f"{PARENT_SEAL}:{path.as_posix()}"], cwd=ROOT)
    return raw, {"seal": PARENT_SEAL, "path": path.as_posix(), "sha256": sha256(raw).hexdigest()}


@cache
def prior():
    frozen, _ = archive(PRIOR_CODE)
    source = ROOT / PRIOR_CODE
    if source.read_bytes() != frozen:
        raise ValueError("The inherited physical module differs from its seal")
    spec = spec_from_file_location("_grown_recursion_older_physical", source)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def registered():
    return prior().registered()


def _take_prefix(text, name, count):
    older = prior().prior()
    return older._load(older.PREFIX_SEAL, older.PREFIX_CODE)._array_prefix(text, name, count)


def _recorded_prefix(mother):
    engine = registered()
    start = mother["reference"]["birth"]
    seed = prior().SEED_START + SOURCE_STREAM
    raw_blob, tape_reference = archive(SOURCE_TAPE)
    tape = raw_blob.decode("ascii")
    count = ACTUAL_END - start
    laws = tuple(map(tuple, _take_prefix(tape, "births", count)))
    offers = _take_prefix(tape, "accepted_events", count)
    raw = _take_prefix(tape, "raw", offers[-1]["raw_draw"])
    counts = dict(Counter(row[5] for row in raw))
    engine.require(start == 65 and count == 33 and len(raw) == 142 and tape.startswith(f'{{"seed":{seed},')
                   and counts == {"accepted": 33, "rejected": 99, "repeat": 10}
                   and all(row[0] == draw for draw, row in enumerate(raw, 1)), "The eighth saved stream has a different recorded prefix")
    stage = mother["stage"]
    kept = (row for row in raw if row[5] == "accepted")
    for local, (law, event, raw_event) in enumerate(zip(laws, offers, kept, strict=True), 1):
        pair = event["held_pair"]
        donors = [i for i, old in enumerate(stage) if set(pair) < set(old)]
        engine.require(event["birth"] == event["absolute_birth"] == start + local and event["birth_offset"] == start
                       and event["local_birth"] == local and event["verdict"] == "accepted"
                       and law not in stage and len(set(law)) == 3 and law[-1] <= 1 + max(map(max, stage))
                       and tuple(sorted((*pair, event["third"]))) == tuple(event["knot"]) == law
                       and donors and donors == event["payer_roster_indices"] and raw_event == raw[event["raw_draw"] - 1]
                       == [event["raw_draw"], local, pair, event["third"], list(law), "accepted", event["gate_reason"]],
                       f"An archived exact draw differs at birth {start + local}")
        stage += (law,)
        engine.require(engine.digest(stage) == event["stage_sha256"], f"The archived stage differs at birth {start + local}")
    engine.require(offers[-1]["birth"] == ACTUAL_END and raw[-1][0] == offers[-1]["raw_draw"]
                   and engine.digest(stage) == ACTUAL_STAGE_SHA256, "The recorded history does not end at the verified birth-98 stage")
    return laws, offers, stage, {"history_tape": tape_reference, "history_seed": seed, "history_raw_draws": len(raw),
                                 "history_raw_counts": counts, "history_raw_sha256": engine.digest(raw)}


def _licensed_event(before):
    engine = registered()
    blob, reference = archive(SOURCE_RECEIPT)
    receipt = json.loads(blob)["evidence"]
    tip = receipt["licensed_tip"]
    preparation = receipt["local_preparation"]
    marks = preparation["selection"]
    donors = [i for i, old in enumerate(before) if set(LICENSED_PAYER) < set(old)]
    engine.require(LICENSED_KNOT not in before and tuple(sorted((*LICENSED_PAYER, LICENSED_THIRD))) == LICENSED_KNOT
                   and donors == [127] and before[127] == (25, 32, 58)
                   and (tip["birth"], tuple(tip["knot"]), tuple(tip["held_pair"]), tip["third"], tip["payer_roster_indices"])
                   == (BIRTH_OFFSET, LICENSED_KNOT, LICENSED_PAYER, LICENSED_THIRD, donors)
                   and tip["stage_sha256"] == engine.digest(before + (LICENSED_KNOT,)) == STAGE_SHA256
                   and receipt["stream"] == SOURCE_STREAM and receipt["recorded_prefix_ends"] == ACTUAL_END
                   and receipt["recorded_prefix_sha256"] == ACTUAL_STAGE_SHA256 and receipt["inherited_actual_offers"] == 340
                   and receipt["after_tip_growth"] == 0 and receipt["prior_fourteen_pay"] and receipt["prior_fourteen_exact_projections"]
                   and preparation["passes"] and marks["anchors"] == [0, 10] and marks["private_names"] == [60, 61]
                   and tuple(receipt["new_word_table"]["axes"]) == LICENSED_AXES and tuple(receipt["new_word_table"]["words_lost"]) == LICENSED_WORDS,
                   "The licensed write or its matched payment differs from the closure")
    engine.require(tip["origin"] == "licensed_alternate" and not tip["drawn"]
                   and all(tip[key] is None for key in ("raw_draw", "local_birth", "birth_offset")), "The supplied write acquired a fictitious draw")
    mark = {"birth": BIRTH_OFFSET, "knot": tip["knot"], "payer": tip["held_pair"], "third": tip["third"],
            "stage_sha256": STAGE_SHA256, "raw_draw": None, "drawn": False, "axes": LICENSED_AXES, "lost_words": LICENSED_WORDS,
            "local_preparation": marks, "prior_fourteen_pay": receipt["prior_fourteen_pay"]}
    return {**tip, "gate_reason": "licensed_whole_stage"}, mark, reference


def fixed():
    """Return one donor, 97 recorded births, and the two licensed writes at 65 and 99."""
    engine = registered()
    mother = prior().fixed()
    laws, offers, before, recent = _recorded_prefix(mother)
    supplied, mark, receipt = _licensed_event(before)
    base = mother["base"]
    stage = before + (LICENSED_KNOT,)
    births = mother["births"] + laws + (LICENSED_KNOT,)
    events = mother["events"] + offers + (supplied,)
    licensed = [row["birth"] for row in events if row.get("origin") == "licensed_alternate"]
    shared = mother["reference"]["shared_upper_offers"] + recent["history_raw_draws"]
    engine.require(licensed == [65, 99] and all(events[age - 1][key] is None for age in licensed
                                                for key in ("raw_draw", "local_birth", "birth_offset"))
                   and all((row["raw_draw"] is None) == (row["birth"] in licensed) for row in events)
                   and len(base) == 34 and set().union(*base) == set(range(27)) and set().union(*stage) == set(range(60))
                   and len(events) == len(births) == BIRTH_OFFSET and stage == base + births and shared == 340,
                   "The source must retain its physical names, genuine offers and two distinct licensed clocks")
    reference = {"seal": PARENT_SEAL, "stream": SOURCE_STREAM, "birth": BIRTH_OFFSET, "parent": mother["reference"], **recent,
                 "last_recorded_birth": ACTUAL_END, "actual_prefix_stage_sha256": ACTUAL_STAGE_SHA256,
                 "shared_upper_offers": shared, "recorded_births": len(births) - len(licensed), "licensed_births": len(licensed),
                 "licensed_ages": licensed, "licensed_receipt": receipt, "events_sha256": engine.digest(events), "stage_sha256": STAGE_SHA256}
    markers = {**mother["markers"], "licensed_65": mother["markers"]["licensed_tip"], "licensed_tip": mark}
    return {"base": base, "donor": base, "births": births, "events": events, "stage": stage, "markers": markers, "reference": reference}


def _stream(stage, seed, offset, cap, observe, *, previous=None):
    """Use the same sealed absolute-clock adapter as the preceding forks."""
    return prior().prior().prior()._stream(stage, seed, offset, cap, observe, previous=previous)


def phase(index, observe, *, previous=None, output=None):
    """Observe one authorized 47-birth extension with absolute ages 100 through 146.

    Call ``observe(absolute_birth, knot, full_stage, offer=event)`` on each
    accepted write. A nonempty decision halts before the next raw offer.
    Fresh raw and checkpoint positions remain seed-local. ``previous`` can
    resume an independently rejected provisional stop on the same tape.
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
    result = _stream(source["stage"], seed, BIRTH_OFFSET, CAP, observe, previous=previous)
    result.update(group=index, origin=source["reference"])
    if output is not None:
        engine.write_record(output, result)
    return result
