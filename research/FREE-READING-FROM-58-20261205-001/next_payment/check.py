"""Calibrate the prescribed local payment on the single saved, unoffered tip."""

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
RELEASE = "da45a66aab45f7ddc8043217a3207efe41bd1021"
FORK = Path("research") / TICKET / "reader/fork.json"
INTERSECTION = HERE.parent / "one_birth/intersection.json"
STREAM = 3
AGE = 65
KNOT, PAYER, THIRD = (3, 44, 46), (3, 46), 44
TARGET, LOST = (46, 4, 44, 25), ("0001", "1110")
TARGET_SLOT = 0
ORIGINAL_WIDTH = 27
ORIGINAL_MASK = (1 << ORIGINAL_WIDTH) - 1
WORDS = tuple(f"{i:04b}" for i in range(16))
FLIP = str.maketrans("01", "10")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def archive(path):
    raw = check_output(["git", "show", f"{RELEASE}:{path.as_posix()}"], cwd=ROOT)
    return raw, {"revision": RELEASE, "path": path.as_posix(), "sha256": sha256(raw).hexdigest()}


def module(name):
    path = Path("experiments") / FAMILY / f"{name}.py"
    raw, reference = archive(path)
    need((ROOT / path).read_bytes() == raw, f"The frozen {name} implementation differs")
    spec = spec_from_file_location(f"_next_payment_{name}", ROOT / path)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result, reference


def pins(axes, word):
    return [(name + 1) * (1 if bit == "1" else -1) for name, bit in zip(axes, word, strict=True)]


def formula(stage, width):
    return [[sign * (name + 1) for name in law] for law in stage for sign in (-1, 1)] + [[width, -width]]


def words(stage, width, axes):
    with Glucose3(bootstrap_with=formula(stage, width)) as board:
        return tuple(word for word in WORDS if board.solve(assumptions=pins(axes, word)))


def originals(stage, width, axes, word, extra=()):
    fixed = pins(axes, word)
    found = {}
    with Glucose3(bootstrap_with=formula(stage, width) + list(extra)) as board:
        while board.solve(assumptions=fixed):
            model = board.get_model()
            state = sum(1 << (name - 1) for name in model if name > 0)
            origin = state & ORIGINAL_MASK
            need(origin not in found, "An original input is counted twice")
            found[origin] = hex(state)
            board.add_clause([-(name + 1) if origin >> name & 1 else name + 1 for name in range(ORIGINAL_WIDTH)])
    return dict(sorted(found.items()))


def in_arm(arm, width, word, extra_axes=(), forbidden=()):
    need(arm.names(range(ORIGINAL_WIDTH)) == tuple(range(ORIGINAL_WIDTH)), "A private map changes an original identity")
    extra = [[-lit for lit in pins(arm.names(extra_axes), value)] for value in forbidden]
    return originals(arm.stage, width + len(arm.private_bits), arm.names(TARGET), word, extra)


def first_join():
    raw = INTERSECTION.read_bytes()
    data = json.loads(raw)
    row = data["all_eleven_and_full_signed"][0]
    need(data["scientific_release"] == RELEASE and not data["all_candidate_raw_offers_at_their_prefix"]
         and (row["stream"], row["before_actual_birth"], tuple(row["knot"]), tuple(row["axes"]), tuple(row["lost_words"]))
         == (STREAM, AGE, KNOT, TARGET, LOST) and [item["payer"] for item in row["payment_options"]] == [list(PAYER)],
         "The independently joined earliest unoffered tip differs")
    return row, {"path": INTERSECTION.relative_to(ROOT).as_posix(), "sha256": sha256(raw).hexdigest()}


def through_64(fixed, reader, engine):
    """Replay only the six actually accepted writes between the fork and the tip prefix."""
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
    kept = [draw for draw in raw if draw[5] == "accepted"]
    need(count == len(kept) == 6 and tuple(fork["all_eleven"]) == reader.ALL_ELEVEN
         and fixed["reference"]["stage_sha256"] == fork["fork_stage_sha256"], "The selected prefixes disagree at the fork")
    stage = fixed["stage"]
    arms = {name: reader.engine.Arm(name, layout["roster"], layout["shifts"], layout["private_bits"]) for name, layout in fork["paid"].items()}
    book = reader.engine.source.old_gates.GateBook()
    width = reader.engine.source.width
    for age, (law, event, row, draw) in enumerate(zip(laws, events, saved, kept, strict=True), 59):
        pair = reader.engine.source.validate_accepted(stage, law, stage + (law,), event, age)
        need(draw == [event["raw_draw"], age - 58, list(pair), event["third"], list(law), "accepted", event["gate_reason"]]
             and row["birth"] == age and row["knot"] == list(law) and row["payer"] == list(pair),
             "An earlier actual accepted write differs from its archived receipt")
        for name, arm in arms.items():
            actual = arm.retain(book, age, law, pair, width(stage), require_drawn=True)
            need(actual is not None and actual["drawn_used"] and engine.encode(actual) == engine.encode(row["arms"][name]),
                 f"The archived exact payer disagrees in {name} at birth {age}")
        stage += (law,)
    need(len(stage) == len(fixed["base"]) + AGE - 1 and arms["physical"].stage == stage,
         "The archived physical prefix extends beyond birth 64 or differs from its paid copy")
    return stage, fixed["births"] + laws, arms, book, fork, {"tape": tape_ref, "payments": paid_ref, "fork": fork_ref}


def signed_source(reader, local, arms, before, after, width, fork, expected):
    real_always_allowed = set(WORDS) - set(LOST)
    physical_before, physical_after = (words(stage, width, TARGET) for stage in (before, after))
    need(physical_before == WORDS and set(physical_after) == real_always_allowed, "The alternative does not form the exact marked relation")
    shape = reader.transfer.score.native.verified(physical_after, TARGET_SLOT)
    need(shape["is_knot"], "The proposed source fails its finite relation test")
    neutral, true = (reader.engine.Arm(name, **local["layouts"][name]) for name in ("fresh_null", "fresh_true"))
    for arm, wanted in ((neutral, physical_before), (true, physical_after)):
        need(words(arm.stage, width + len(arm.private_bits), arm.names(TARGET)) == wanted,
             "The new paid projection changes the marked word table")
    cut_config = {"bare_K": ("omit_58", reader.R, reader.WORDS), "omit_D": ("omit_D", reader.Q, reader.WORDS),
                  "omit_J": ("omit_J", reader.Q, reader.WORDS)}
    signed = {}
    for sign in LOST:
        restored = originals(before, width, TARGET, sign)
        neutral_restored = in_arm(neutral, width, sign)
        sibling = sign[0].translate(FLIP) + sign[1:]
        intact_siblings = originals(after, width, TARGET, sibling)
        need(restored.keys() == neutral_restored.keys() and not in_arm(true, width, sign) and restored.keys() <= intact_siblings.keys(),
             "The new source does not preserve every complete input on an intact sibling")
        older = {}
        for name, (label, anchored_axes, forbidden) in cut_config.items():
            cut = set(fork["cuts"][name])
            literal = tuple(law for i, law in enumerate(after) if i not in cut)
            old_open = originals(literal, width, TARGET, sign)
            old_paid = in_arm(arms[name], width, sign)
            clauses = [[-lit for lit in pins(anchored_axes, word)] for word in forbidden]
            need(old_open.keys() == old_paid.keys() and not originals(literal, width, TARGET, sign, clauses)
                 and not in_arm(arms[name], width, sign, anchored_axes, forbidden),
                 "An older signed cut either bypasses its exclusion or changes under its private lift")
            older[label] = {"literal": old_open, "paid": old_paid}
        opposite_44 = sign[:2] + sign[2].translate(FLIP) + sign[3:]
        kept_h = originals(after, width, TARGET, opposite_44)
        immediate = older["omit_58"]["literal"]
        need(immediate.keys() <= kept_h.keys(), "An older immediate return cannot keep 46 while 44 flips")
        counts = {"new_immediate": len(restored), "new_intact_sibling": len(restored.keys() & intact_siblings.keys()),
                  **{name: len(row["literal"]) for name, row in older.items()}, "omit_58_keeps_46_flips_44": len(immediate)}
        joined = expected["signs"][sign]["counts"]
        need(counts["new_immediate"] == joined["intact_support"] and counts["new_intact_sibling"] == joined["preserved_sibling"]
             and all(counts[name] == joined["restorations"][name] > 0 for name in older),
             "The new and older signed cohorts disagree with the verified static filter")
        signed[sign] = {"counts": counts, "new_literal": restored, "new_neutral": neutral_restored,
                        "intact_siblings": {key: intact_siblings[key] for key in restored}, "older_paid_and_literal": older,
                        "omit_58_originals_intact_with_same_46_opposite_44": {key: kept_h[key] for key in immediate}}
    first, second = (signed[sign]["new_literal"] for sign in LOST)
    need({key ^ ORIGINAL_MASK for key in first} == set(second), "Complementary signs have different original supports")
    return {"before": physical_before, "after": physical_after, "words_lost": LOST, "canonical": shape}, signed


def run():
    began = perf_counter()
    reader, reader_ref = module("reading")
    physical, physical_ref = module("physical")
    engine = physical.registered()
    fixed = physical.fixed()
    expected, join_ref = first_join()
    before, births, older, book, fork, references = through_64(fixed, reader, engine)
    after = before + (KNOT,)
    width = reader.engine.source.width(before)
    donors = [i for i, law in enumerate(before) if set(PAYER) < set(law)]
    need(donors == [94] and before[94] == (3, 26, 46) and width == 48, "The hypothetical payer or name clock changes")
    test_offer = {"scope": "unoffered static input", "birth": AGE, "absolute_birth": AGE, "knot": KNOT,
                  "held_pair": PAYER, "third": THIRD, "verdict": "accepted", "payer_roster_indices": donors,
                  "stage_sha256": engine.digest(after)}
    older_payments, older_projection = {}, {}
    for name, arm in older.items():
        payment = arm.retain(book, AGE, KNOT, PAYER, width, require_drawn=True)
        need(payment is not None and payment["drawn_used"] and payment["gate"]["passes"], "An older paid arm fails at the static tip")
        older_payments[name] = payment
        deleted = set(fork["cuts"][name])
        older_projection[name] = reader.transfer.layout_proof(arm, after, tuple(law for i, law in enumerate(after) if i not in deleted))
    inherited = fork["configuration"]
    configuration = {**inherited, "birth": AGE, "R": TARGET, "R_words": LOST, "N": KNOT, "N_payer": PAYER,
                     "N_third": THIRD, "g": TARGET[0], "source_holder": TARGET[0], "replaced_slot": TARGET_SLOT,
                     "width": width, "stage_sha256": engine.digest(after)}
    started = perf_counter()
    local = reader.transfer.prepare_local(fixed["base"], births + (KNOT,), configuration, test_offer)
    prepare_seconds = perf_counter() - started
    if local["passes"]:
        table, signed = signed_source(reader, local, older, before, after, width, fork, expected)
    else:
        table, signed = None, {}
    result = {"scope": "static preparation at an unoffered tip on the fourth saved history", "stream": STREAM,
              "actual_prefix_ends": AGE - 1, "actual_prefix_sha256": engine.digest(before), "hypothetical_tip": test_offer,
              "tip_payer_donors": [before[i] for i in donors], "new_proposal_draws": 0, "new_growth_histories": 0,
              "after_tip_growth": 0, "all_eleven_older_arms_pay": all(row["passes"] for row in older_payments.values()),
              "local_preparation": {name: local.get(name) for name in ("passes", "status", "eligible_count", "selection")},
              "anchor_attempts": [{"rank": row["rank"], "anchors": row["anchors"],
                                   "writes": [{k: step[k] for k in ("knot", "passes", "gate")} for step in row["writes"]],
                                   "forks": {arm: {k: step[k] for k in ("knot", "passes", "gate")} for arm, step in row["forks"].items()}}
                                  for row in local["attempts"]],
              "exact_local_projections": {name: row["full_projection_exact"] for name, row in local.get("projection", {}).items()},
              "new_source_word_table": table, "signed_original_counts": {sign: row["counts"] for sign, row in signed.items()},
              "references": {**references, "join": join_ref, "physical_code": physical_ref, "reading_code": reader_ref}}
    evidence = {"configuration": configuration, "local_preparation": local, "signed_source": signed,
                "older_payments_at_tip": older_payments, "older_exact_projections": older_projection}
    timing = {"prepare_seconds": prepare_seconds, "elapsed_seconds": perf_counter() - began}
    return engine, result, evidence, timing


if __name__ == "__main__":
    engine, result, evidence, timing = run()
    body = engine.encode(evidence) + b"\n"
    result["receipts_gzip_payload_sha256"] = sha256(body).hexdigest()
    details, summary = HERE / "receipts.json.gz", HERE / "result.json"
    if summary.exists():
        need(engine.encode(engine.read(summary)["evidence"]) == engine.encode(result)
             and gzip.decompress(details.read_bytes()) == body, "The single-tip calibration changes on replay")
    else:
        details.write_bytes(gzip.compress(body, mtime=0))
        engine.write_record(summary, {"evidence": result, "timing": timing})
    print(engine.encode({"preparation": result["local_preparation"], "signed_original_counts": result["signed_original_counts"], "timing": timing}).decode("ascii"))
