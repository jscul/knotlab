"""Start fresh streams at the licensed birth-65 fork of a recorded physical prefix."""

from collections import Counter
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = "FREE-READING-FROM-58-20261205-001"
FAMILY = Path(PREVIOUS) / f"{PREVIOUS}-E001_free"
PRIOR_CODE = Path("experiments") / FAMILY / "physical.py"
PARENT_SEAL = "311ac657c4a46d35f66fc054f17dffd50480d119"
SOURCE_STREAM = 3
SOURCE_TAPE = Path("artifacts") / FAMILY / f"streams/stream-{SOURCE_STREAM}/physical.json"
SOURCE_RECEIPT = Path("research") / PREVIOUS / "next_payment/result.json"
ACTUAL_END = 64
BIRTH_OFFSET = 65
CAP = 47
GROUPS = tuple(range(8))
SEED_START = 202612052389000
ACTUAL_STAGE_SHA256 = "f13fbfe394e91c04e2ca2c7aa8f3415e0c8833306db15ec33de1336679f00b13"
STAGE_SHA256 = "8a1fc17b1cfc84d9096aaf02fc892845bffa9680f0ca6b4fa32572b659c75988"
LICENSED_KNOT, LICENSED_PAYER, LICENSED_THIRD = (3, 44, 46), (3, 46), 44
LICENSED_AXES, LICENSED_WORDS = (46, 4, 44, 25), ("0001", "1110")


def archive(path):
    raw = check_output(["git", "show", f"{PARENT_SEAL}:{path.as_posix()}"], cwd=ROOT)
    return raw, {"seal": PARENT_SEAL, "path": path.as_posix(), "sha256": sha256(raw).hexdigest()}


@cache
def prior():
    frozen, _ = archive(PRIOR_CODE)
    path = ROOT / PRIOR_CODE
    if path.read_bytes() != frozen:
        raise ValueError("The inherited physical module differs from its seal")
    spec = spec_from_file_location("_free_reading_after_65_prior", path)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def registered():
    return prior().registered()


def _recorded_prefix():
    engine = registered()
    old = prior()
    mother = old.fixed()
    start = mother["reference"]["birth"]
    count = ACTUAL_END - start
    seed = old.SEED_START + SOURCE_STREAM
    raw_blob, tape_reference = archive(SOURCE_TAPE)
    tape = raw_blob.decode("ascii")
    take = old._load(old.PREFIX_SEAL, old.PREFIX_CODE)._array_prefix
    laws = tuple(map(tuple, take(tape, "births", count)))
    offers = take(tape, "accepted_events", count)
    raw = take(tape, "raw", offers[-1]["raw_draw"])
    engine.require(start == 58 and count == 6 and len(raw) == 14 and tape.startswith(f'{{"seed":{seed},')
                   and all(row[0] == draw for draw, row in enumerate(raw, 1)), "The recorded fork prefix differs from the sealed fourth stream")
    by_status = Counter(row[5] for row in raw)
    engine.require(by_status["accepted"] == count, "The recorded fork prefix has a different accepted clock")
    stage = mother["stage"]
    kept = (row for row in raw if row[5] == "accepted")
    for local, (law, event, raw_event) in enumerate(zip(laws, offers, kept, strict=True), 1):
        pair = event["held_pair"]
        donors = [i for i, prior_law in enumerate(stage) if set(pair) < set(prior_law)]
        engine.require(event["birth"] == event["absolute_birth"] == start + local and event["birth_offset"] == start
                       and event["local_birth"] == local and event["verdict"] == "accepted"
                       and law not in stage and len(set(law)) == 3 and law[-1] <= 1 + max(map(max, stage))
                       and tuple(sorted((*pair, event["third"]))) == tuple(event["knot"]) == law
                       and donors and donors == event["payer_roster_indices"]
                       and raw_event == raw[event["raw_draw"] - 1]
                       == [event["raw_draw"], local, pair, event["third"], list(law), "accepted", event["gate_reason"]],
                       f"The sealed physical offer or payer differs at birth {start + local}")
        stage += (law,)
        engine.require(engine.digest(stage) == event["stage_sha256"], f"The archived roster differs at birth {start + local}")
    engine.require(offers[-1]["birth"] == ACTUAL_END and offers[-1]["raw_draw"] == raw[-1][0]
                   and engine.digest(stage) == ACTUAL_STAGE_SHA256, "The observed prefix does not end at birth 64")
    return mother, laws, offers, stage, raw, dict(by_status), seed, tape_reference


def fixed():
    """Return the sealed donor, 64 recorded births, and one licensed, unoffered write."""
    engine = registered()
    mother, laws, offers, before, raw, counts, seed, tape = _recorded_prefix()
    base = mother["base"]
    stage = before + (LICENSED_KNOT,)
    parents = [i for i, law in enumerate(before) if set(LICENSED_PAYER) < set(law)]
    receipt_blob, receipt_reference = archive(SOURCE_RECEIPT)
    receipt = json.loads(receipt_blob)["evidence"]
    tip = receipt["hypothetical_tip"]
    preparation = receipt["local_preparation"]
    selection = preparation["selection"]
    engine.require(len(base) == 34 and set().union(*base) == set(range(27)) and set().union(*before) == set(range(48))
                   and LICENSED_KNOT not in before and tuple(sorted((*LICENSED_PAYER, LICENSED_THIRD))) == LICENSED_KNOT
                   and parents == [94] and before[94] == (3, 26, 46)
                   and receipt["stream"] == SOURCE_STREAM and receipt["actual_prefix_ends"] == ACTUAL_END
                   and receipt["actual_prefix_sha256"] == ACTUAL_STAGE_SHA256 and receipt["after_tip_growth"] == 0
                   and tip["birth"] == tip["absolute_birth"] == BIRTH_OFFSET and tip["payer_roster_indices"] == parents
                   and tuple(tip["held_pair"]) == LICENSED_PAYER and tip["third"] == LICENSED_THIRD and tuple(tip["knot"]) == LICENSED_KNOT
                   and tip["stage_sha256"] == engine.digest(stage) == STAGE_SHA256
                   and tuple(receipt["new_source_word_table"]["words_lost"]) == LICENSED_WORDS
                   and selection["anchors"] == [0, 10] and selection["private_names"] == [48, 49]
                   and receipt["all_eleven_older_arms_pay"] and preparation["passes"], "The licensed write or its paid witness differs from the seal")
    licensed = {**tip, "origin": "licensed_alternate", "drawn": False, "raw_draw": None, "local_birth": None,
                "birth_offset": None, "gate_reason": "licensed_whole_stage"}
    births = mother["births"] + laws + (LICENSED_KNOT,)
    events = mother["events"] + offers + (licensed,)
    source = mother["reference"]
    shared_offers = source["shared_upper_offers"] + len(raw)
    engine.require(len(births) == len(events) == BIRTH_OFFSET and shared_offers == 198,
                   "The supplied write cannot add an inherited raw offer")
    reference = {"seal": PARENT_SEAL, "stream": SOURCE_STREAM, "birth": BIRTH_OFFSET, "parent": source,
                 "history_tape": tape, "history_seed": seed, "history_raw_draws": len(raw), "history_raw_sha256": engine.digest(raw),
                 "history_raw_counts": counts, "last_recorded_birth": ACTUAL_END, "actual_prefix_stage_sha256": ACTUAL_STAGE_SHA256,
                 "shared_upper_offers": shared_offers, "recorded_births": ACTUAL_END, "licensed_births": 1,
                 "licensed_receipt": receipt_reference, "events_sha256": engine.digest(events), "stage_sha256": STAGE_SHA256}
    mark = {"birth": BIRTH_OFFSET, "knot": tip["knot"], "payer": tip["held_pair"], "third": LICENSED_THIRD,
            "stage_sha256": STAGE_SHA256, "raw_draw": None, "drawn": False,
            "axes": LICENSED_AXES, "lost_words": LICENSED_WORDS, "local_preparation": selection,
            "all_eleven_older_arms_pay": receipt["all_eleven_older_arms_pay"]}
    return {"base": base, "donor": base, "births": births, "events": events, "stage": stage,
            "markers": {**mother["markers"], "licensed_tip": mark}, "reference": reference}


def phase(index, observe, *, previous=None, output=None):
    """Observe one authorized fresh seed for at most 47 accepted births after 65.

    Call ``observe(absolute_birth, knot, full_stage, offer=event)`` on each
    accepted birth. A nonempty decision halts before the next raw offer.
    Fresh raw and checkpoint positions are seed-local. ``previous`` resumes
    an independently rejected provisional stop on the same tape.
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
    result = prior().prior()._stream(source["stage"], seed, BIRTH_OFFSET, CAP, observe, previous=previous)
    result.update(group=index, origin=source["reference"])
    if output is not None:
        engine.write_record(output, result)
    return result
