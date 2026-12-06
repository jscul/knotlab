"""Check local payment and signed sources at the one licensed alternative at 99."""

import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter

from pysat.solvers import Glucose3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
FAMILY = Path(TICKET) / f"{TICKET}-E001_free"
RELEASE = "87dabfb2345147d5e59880035831f36cfa614038"
PRIOR = "FREE-READING-FROM-58-20261205-001"
PRIOR_SEAL = "311ac657c4a46d35f66fc054f17dffd50480d119"
FORK = Path("research") / TICKET / "reader/fork.json"
SOURCE_CASE = HERE.parent / "one_birth/result.json"
STREAM, AGE = 7, 99
KNOT, PAYER, THIRD = (25, 46, 58), (25, 58), 46
TARGET, LOST, SLOT = (46, 4, 44, 58), ("0000", "1111"), 3
BEFORE_SHA256 = "cb9698c31e83396e09354bee1404f6d2bc975da76a17dee3694917d6313da5fd"
TIP_SHA256 = "a047cf9794b4808c2de135cb2bacb1910541d0a4a23beb90ac55f9fc40830f90"
WORDS = tuple(f"{index:04b}" for index in range(16))
ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1


def need(condition, message):
    if not condition:
        raise ValueError(message)


def archive(path, revision=RELEASE):
    raw = check_output(["git", "show", f"{revision}:{path.as_posix()}"], cwd=ROOT)
    return raw, {"revision": revision, "path": path.as_posix(), "sha256": sha256(raw).hexdigest()}


def module(label, path, revision=RELEASE):
    raw, reference = archive(path, revision)
    source = ROOT / path
    need(source.read_bytes() == raw, f"The inherited code differs from its seal: {path}")
    spec = spec_from_file_location(f"_next_payment_99_{label}", source)
    loaded = module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded, reference


def licensed_case():
    raw = SOURCE_CASE.read_bytes()
    outcome = json.loads(raw)
    rows = outcome["passing"]
    need(outcome["release"] == RELEASE and outcome["new_raw_draws"] == 0 and len(rows) == 1,
         "The sole verified unoffered alternative differs")
    row = rows[0]
    need((row["stream"], row["birth"], tuple(row["knot"]), tuple(row["payer"]), tuple(row["axes"]), tuple(row["words"]))
         == (STREAM, AGE, KNOT, PAYER, TARGET, LOST) and row["primary"] and row["same_actual_pair"] and not row["same_actual_knot"]
         and row["actual_third"] == 34, "The requested case is not the already verified alternate")
    return {"path": SOURCE_CASE.relative_to(ROOT).as_posix(), "sha256": sha256(raw).hexdigest()}


def through_98(fixed, reader, engine):
    """Retain only the 33 recorded births following 65 and verify their paid receipts."""
    folder = Path("artifacts") / FAMILY / "streams" / f"stream-{STREAM}"
    tape, tape_ref = archive(folder / "physical.json")
    paid, paid_ref = archive(folder / "readings.json.gz")
    fork_bytes, fork_ref = archive(FORK)
    fork = json.loads(fork_bytes)
    count = AGE - 1 - fixed["reference"]["birth"]
    take = reader.transfer.prior.array_prefix
    body = tape.decode("ascii")
    laws = tuple(map(tuple, take(body, "births", count)))
    events = take(body, "accepted_events", count)
    saved = take(gzip.decompress(paid).decode("ascii"), "retained_steps", count)
    raw = take(body, "raw", events[-1]["raw_draw"])
    kept = [row for row in raw if row[5] == "accepted"]
    need(count == len(kept) == 33 and len(raw) == 142 and events[-1]["birth"] == AGE - 1
         and body.startswith('{"seed":202612052389007,') and set(fork["paid"]) == set(reader.ALL_FOURTEEN)
         and fixed["reference"]["stage_sha256"] == fork["fork_stage_sha256"], "The archived prefixes do not share the registered birth-65 fork")
    older = reader.engine._arms(fork["paid"])
    book = reader.engine.source.old_gates.GateBook()
    stage = fixed["stage"]
    validate = reader.engine.source.validate_accepted
    width_of = reader.engine.source.width
    for age, (law, event, row, draw) in enumerate(zip(laws, events, saved, kept, strict=True), 66):
        pair = validate(stage, law, stage + (law,), event, age)
        need(draw == [event["raw_draw"], age - 65, list(pair), event["third"], list(law), "accepted", event["gate_reason"]]
             and row["birth"] == age and row["knot"] == list(law) and row["payer"] == list(pair),
             f"Actual birth {age} differs from the saved physical or paid tape")
        for name, arm in older.items():
            actual = arm.retain(book, age, law, pair, width_of(stage), require_drawn=True)
            need(actual is not None and actual["drawn_used"] and engine.encode(actual) == engine.encode(row["arms"][name]),
                 f"The exact archived payment differs at birth {age} in {name}")
        stage += (law,)
    need(engine.digest(stage) == BEFORE_SHA256 and older["physical"].stage == stage,
         "The reconstructed recorded prefix does not end at the nominated stage through 98")
    references = {"tape": tape_ref, "payments": paid_ref, "fork": fork_ref, "recorded_raw_clock": len(raw),
                  "recorded_raw_prefix_sha256": engine.digest(raw), "recorded_events_sha256": engine.digest(events)}
    return stage, fixed["births"] + laws, older, book, fork, references


def flip(word, slot):
    return word[:slot] + str(1 - int(word[slot])) + word[slot + 1:]


def mapped_originals(census, arm, width, sign, blocked_axes=(), blocked_word=None):
    need(arm.names(ORIGINALS) == ORIGINALS, "The private lift changes an original identity")
    blockers = [[-value for value in census.pins(arm.names(blocked_axes), blocked_word)]] if blocked_word is not None else []
    return census.originals(arm.stage, width + len(arm.private_bits), arm.names(TARGET), sign, blockers)


def older_signed(census, reader, fork, older, after, width, sign):
    """Read exact original identities through the appropriate single ancestral exclusion."""
    found = {}
    for name, mark in reader.RESTORATIONS.items():
        cut = set(fork["cuts"][name])
        literal = tuple(law for i, law in enumerate(after) if i not in cut)
        axes = tuple(fork["configuration"][mark])
        source_sign = reader.ALIGNED[reader.aligned_sign(TARGET, sign, SLOT)][mark]
        raw = census.originals(literal, width, TARGET, sign)
        paid = mapped_originals(census, older[name], width, sign)
        blocks = [[-value for value in census.pins(axes, source_sign)]]
        need(raw and raw.keys() == paid.keys() and not census.originals(literal, width, TARGET, sign, blocks)
             and not mapped_originals(census, older[name], width, sign, axes, source_sign),
             "An older omission changes its signed projection or permits a bypass")
        found[name] = {"source_mark": mark, "required_source_word": source_sign, "literal": raw, "paid": paid}
    for literal, neutral in (("omit_65", "fresh_null_65"), ("bare_K", "fresh_null")):
        need(found[literal]["literal"].keys() == found[neutral]["paid"].keys(), "An older literal and matched neutral cohort differs")
    return found


def signed_source(census, reader, local, older, before, after, width, fork):
    old, new = (census.words(stage, width, TARGET) for stage in (before, after))
    need(old == WORDS and set(new) == set(WORDS) - set(LOST), "The alternative changes a different target word table")
    shape = reader.transfer.score.native.verified(new, SLOT)
    need(shape["is_knot"], "The finite relation test fails at the alternate tip")
    true, neutral = (reader.engine.Arm(name, **local["layouts"][name]) for name in ("fresh_true", "fresh_null"))
    for arm, expected in ((true, new), (neutral, old)):
        need(census.words(arm.stage, width + len(arm.private_bits), arm.names(TARGET)) == expected,
             "The new exact paid projection changes the target word table")
    result = {}
    for sign in LOST:
        immediate = census.originals(before, width, TARGET, sign)
        paid_here = mapped_originals(census, neutral, width, sign)
        siblings = census.originals(after, width, TARGET, flip(sign, SLOT))
        need(immediate.keys() == paid_here.keys() and not mapped_originals(census, true, width, sign)
             and immediate.keys() <= siblings.keys() and len(immediate) == 91,
             "The new matched source does not return all 91 complete original inputs with retained grown values")
        previous = older_signed(census, reader, fork, older, after, width, sign)
        mates = {}
        for name, moving in (("omit_65", 0), ("bare_K", 2)):
            from_older = previous[name]["literal"]
            fixed_h = census.originals(after, width, TARGET, flip(sign, moving))
            need(from_older.keys() <= fixed_h.keys(), "An older return cannot keep its later holder while the required distinction reverses")
            with Glucose3(bootstrap_with=census.formula(after, width)) as intact:
                released_h = census.pins(TARGET[:SLOT], sign[:SLOT])
                need(all(not intact.solve(assumptions=released_h + [name + 1 if original >> name & 1 else -name - 1 for name in ORIGINALS])
                         for original in from_older), "Releasing the later holder restores an older value in the intact roster")
            mates[name] = {key: fixed_h[key] for key in from_older}
        counts = {"literal_omit_99": len(immediate), "fresh_null_99": len(paid_here), "intact_siblings": len(immediate.keys() & siblings.keys()),
                  **{name: len(row["literal"]) for name, row in previous.items()}}
        need(tuple(counts[name] for name in ("omit_65", "bare_K", "omit_D", "omit_J")) == (104, 12, 1, 1),
             "The retained earlier signed cohorts differ from the checked alternate")
        result[sign] = {"counts": counts, "literal_omit_99": immediate, "fresh_null_99": paid_here,
                        "intact_58_flipped": {key: siblings[key] for key in immediate},
                        "earlier_matched_and_literal": previous, "earlier_same_holder_reversed_value_intact": mates}
    need({value ^ ORIGINAL_MASK for value in result[LOST[0]]["literal_omit_99"]} == set(result[LOST[1]]["literal_omit_99"]),
         "The two complete original cohorts are not complements")
    return {"axes": TARGET, "before": old, "after": new, "words_lost": LOST, "finite_check": shape}, result


def run():
    started = perf_counter()
    reader, reader_ref = module("reading", Path("experiments") / FAMILY / "reading.py")
    physical, physical_ref = module("physical", Path("experiments") / FAMILY / "physical.py")
    census, census_ref = module("signed_originals", Path("research") / PRIOR / "next_payment/check.py", PRIOR_SEAL)
    fixed, engine = physical.fixed(), physical.registered()
    case_ref = licensed_case()
    before, births, older, book, fork, references = through_98(fixed, reader, engine)
    after = before + (KNOT,)
    width = reader.engine.source.width(before)
    donors = [i for i, law in enumerate(before) if set(PAYER) < set(law)]
    need(width == 60 and KNOT not in before and donors == [127] and before[127] == (25, 32, 58)
         and engine.digest(after) == TIP_SHA256, "The exact licensed payer or proposed stage differs")
    offer = {"scope": "unoffered static input", "birth": AGE, "absolute_birth": AGE, "knot": KNOT, "held_pair": PAYER,
             "third": THIRD, "verdict": "accepted", "payer_roster_indices": donors, "stage_sha256": TIP_SHA256,
             "origin": "licensed_alternate", "drawn": False, "raw_draw": None, "local_birth": None, "birth_offset": None}
    payments, projections = {}, {}
    for name, arm in older.items():
        payment = arm.retain(book, AGE, KNOT, PAYER, width, require_drawn=True)
        need(payment is not None and payment["drawn_used"] and payment["gate"]["passes"], f"{name} cannot pay the licensed write")
        payments[name] = payment
        deleted = set(fork["cuts"][name])
        projections[name] = reader.transfer.layout_proof(arm, after, tuple(law for i, law in enumerate(after) if i not in deleted))
    config = reader.older._fixed_origin()["configuration"]
    source = {**config, "birth": AGE, "R": TARGET, "R_words": LOST, "N": KNOT, "N_payer": PAYER, "N_third": THIRD,
              "g": TARGET[SLOT], "source_holder": TARGET[SLOT], "replaced_slot": SLOT, "width": width, "stage_sha256": TIP_SHA256}
    began = perf_counter()
    local = reader.transfer.prepare_local(fixed["base"], births + (KNOT,), source, offer)
    prepare_seconds = perf_counter() - began
    table, signed = signed_source(census, reader, local, older, before, after, width, fork) if local["passes"] else (None, {})
    result = {"scope": "matched-source feasibility on a single unoffered tip", "stream": STREAM, "recorded_prefix_ends": AGE - 1,
              "recorded_prefix_sha256": BEFORE_SHA256, "inherited_actual_offers": fixed["reference"]["shared_upper_offers"] + references["recorded_raw_clock"],
              "licensed_tip": offer, "tip_payer_donor_knots": [before[i] for i in donors],
              "new_growth_histories": 0, "new_proposal_draws": 0, "after_tip_growth": 0,
              "prior_fourteen_pay": len(payments) == 14 and all(pay["passes"] for pay in payments.values()),
              "prior_fourteen_exact_projections": all(proof["full_projection_exact"] for proof in projections.values()),
              "local_preparation": {key: local.get(key) for key in ("passes", "status", "eligible_count", "selection")},
              "local_exact_projections": {name: value["full_projection_exact"] for name, value in local.get("projection", {}).items()},
              "new_word_table": table, "signed_original_counts": {key: value["counts"] for key, value in signed.items()},
              "references": {**references, "reported_alternate": case_ref, "reader": reader_ref, "physical": physical_ref, "census": census_ref}}
    evidence = {"local_preparation": local, "source_configuration": source, "earlier_tip_payments": payments,
                "earlier_exact_projections": projections, "signed": signed}
    timing = {"prepare_seconds": prepare_seconds, "elapsed_seconds": perf_counter() - started}
    return engine, result, evidence, timing


if __name__ == "__main__":
    engine, result, evidence, timing = run()
    payload = engine.encode(evidence) + b"\n"
    result["receipts_gzip_payload_sha256"] = sha256(payload).hexdigest()
    receipt, summary = HERE / "receipts.json.gz", HERE / "result.json"
    if summary.exists():
        need(engine.encode(engine.read(summary)["evidence"]) == engine.encode(result)
             and gzip.decompress(receipt.read_bytes()) == payload, "The licensed-tip source check changes on replay")
    else:
        receipt.write_bytes(gzip.compress(payload, mtime=0))
        engine.write_record(summary, {"evidence": result, "timing": timing})
    print(engine.encode({"preparation": result["local_preparation"], "signed_original_counts": result["signed_original_counts"], "timing": timing}).decode("ascii"))
