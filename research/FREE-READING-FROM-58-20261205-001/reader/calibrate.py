"""Rebuild the paid fork and validate the reader on two already-closed tapes."""

from contextlib import ExitStack
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
CODE = ROOT / "experiments" / TICKET / f"{TICKET}-E001_free" / "reading.py"
POSITIVE = "FREE-TWO-GENERATION-20261205-001"
POSITIVE_SEAL = "893320812319eeeca43a27f781730c11c1330d80"


def load_reader():
    spec = spec_from_file_location("b387_archived_calibration", CODE)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


reading = load_reader()
require = reading.require


def source_counts(prefix):
    """Project the marked lost words to distinct complete original assignments."""
    origin = reading.fork_certificate()
    arms = reading.engine._arms(origin["paid"])
    stage = prefix["stage"]
    snapshot = reading.engine.snapshot(stage, arms, origin["cuts"])
    n, signed = snapshot["width"], {}
    clauses = ([-value for value in reading.read.literals(reading.Q, word)] for word in reading.WORDS)
    q_clauses = tuple(clauses)
    for word in reading.WORDS:
        origins = {}
        for name in ("bare_K", "fresh_null", "omit_D", "omit_J"):
            literal = snapshot["raw"][name]
            arm = arms[name]
            restored = reading.engine.original_models(literal, reading.R, word, n)
            restored_paid = reading.engine.original_models(arm.stage, arm.names(reading.R), word, n + len(arm.private_bits))
            require(restored.keys() == restored_paid.keys(), "A source arm changed the complete original cohort")
            origins[name] = {"originals": {hex(value): {"literal": hex(state), "paid": hex(restored_paid[value])}
                                          for value, state in sorted(restored.items())}, "count": len(restored)}
            if name in ("omit_D", "omit_J"):
                with ExitStack() as stack:
                    solver = reading.read.Projection(stack, literal, (1 << n) - 1, q_clauses)
                    require(solver.read(reading.R, word) is None, "A lower source restoration bypasses the older relation")
                origins[name]["Q_only_reimposition_blocks_every_state"] = True
        sibling = reading.transfer.score.cohort(stage[:-1], stage, (1 << n) - 1, reading.R, word, 2, reading.G)
        require(sibling["cohort"] == 12 and sibling["all_survive"]
                and [row["count"] for row in origins.values()] == [12, 12, 1, 2], "The sealed birth-58 cohorts changed")
        signed[word] = {"restored": origins, "sibling": sibling}
    return signed


def summarize_loss(loss):
    fields = ("birth", "knot", "payer", "holder", "holder_birth", "slot", "axes", "words", "gates", "primary")
    return {key: loss[key] for key in fields} | {"signed": {
        word: {"cohort": info["intact_siblings"]["signed_counts"], "fixed_input": info["restored_works_intact"]["counts"],
               "literal_modes": info["literal_modes"]} for word, info in loss["signed"].items()}}


def first_failures(result):
    return {name: {"birth": row["birth"], "knot": row["physical_knot"], "payer": row["drawn"],
                   "reason": row["reason"], "drawn_held": row.get("drawn_held")}
            for name, row in result["first_failures"].items() if row is not None}


def closed_after58(prefix):
    raw, reference = reading.sealed(reading.OLD_SEAL, reading.TAPE)
    tape = json.loads(raw)
    old_events = tape["accepted_events"][reading.MARK - tape["accepted_events"][0]["birth"] + 1:]
    reader = reading.start(prefix["base"], prefix["births"], prefix["events"])
    stage, hits = prefix["stage"], []
    for event in old_events:
        age, law = event["absolute_birth"], tuple(event["knot"])
        stage += (law,)
        if chosen := reader.observe(age, law, stage, offer=event):
            hits.append(chosen)
            # These births were recorded before this reader was built.
            reader.decision = None
    result = reader.receipts()
    through93 = [row for row in result["prefixes"] if row["birth"] <= 93]
    require(all(row["source_signs_open_before"] == earlier["source_signs_open"]
                for earlier, row in zip(result["prefixes"][:-1], result["prefixes"][1:], strict=True)),
            "The source signs were read on different sides of the actual birth")
    require(len(through93) == 35 and all(row["governing_seven_paid"] and row["all_eleven_paid"] for row in through93)
            and sum(len(row["panels"]) for row in through93) == 39 and not any(loss["birth"] <= 93 for loss in result["losses"]),
            "The new reader did not reproduce the previously examined birth-58 window")
    require(result["end"] == tape["terminal_absolute_birth"] == 142, "The recorded B383 continuation ended at a different birth")
    return {"reference": reference, "through93": {"births": 35, "paid_eleven": 35, "readings": 39, "exact_readings": 0},
            "end": result["end"], "tally": result["tally"], "signed_tally": result["signed_tally"], "decisions": hits,
            "first_failures": first_failures(result), "first_source_closures": result["source_word_first_closed"],
            "losses": [summarize_loss(row) for row in result["losses"]]}


def positive_origin():
    record = reading.engine.source.request.recorded
    source, source_ref = record(POSITIVE_SEAL, f"research/{POSITIVE}/source/group-6-b99.json.gz")
    branch, branch_ref = record(POSITIVE_SEAL, f"artifacts/{POSITIVE}/{POSITIVE}-E001_free/physical/group-1.json")

    def label(name):
        return "bare_K" if name == "omit_51" else name

    arms = {label(name): dict(zip(("roster", "shifts", "private_bits"), row, strict=True))
            for name, row in source["phases"]["after"]["layout"].items()}
    cuts = {label(name): positions for name, positions in source["cuts"].items()}
    origin = {"birth": 99, "stage": reading.read.laws_of(source["stage"]), "configuration": source["source"],
              "paid": arms, "cuts": cuts, "primary_paid": reading.ALL_ELEVEN}
    return origin, branch["new_accepted_events"], (source_ref, branch_ref)


def closed_before114():
    origin, accepted, references = positive_origin()
    reader = reading.Reader(origin)
    stage, hits = origin["stage"], []
    for event in accepted:
        age, law = event["absolute_birth"], tuple(event["knot"])
        stage += (law,)
        if decision := reader.observe(age, law, stage, offer={**event, "birth": age}):
            hits.append(decision)
            reader.decision = None
    result = reader.receipts()
    require(result["end"] == 114 and [row["birth"] for row in hits] == [107, 114]
            and all(row["all_eleven_paid"] and row["governing_seven_paid"] for row in hits)
            and not first_failures(result), "The stricter all-eleven reader changed the archived positive controls")
    losses = [summarize_loss(row) for row in result["losses"] if row["primary"]]
    require(all(sign["fixed_input"]["same_original_and_h_forces_g_flip"] == 32
                for row in losses for sign in row["signed"].values()), "An archived fixed-h switch cohort changed")
    return {"references": references, "end": result["end"], "tally": result["tally"], "decisions": hits, "losses": losses}


def synthetic_refusal():
    """Inject one stopped older arm to check classification with unchanged physical events."""
    origin, accepted, _ = positive_origin()
    reader = reading.Reader(origin)
    stage = origin["stage"]
    for event in accepted:
        age, law = event["absolute_birth"], tuple(event["knot"])
        if age > 107:
            break
        if age == 107:
            reader.arms["omit_K"].first_failure = {"birth": age, "reason": "synthetic_stopped_arm_fixture"}
        stage += (law,)
        require(reader.observe(age, law, stage, offer={**event, "birth": age}) is None,
                "A governing-seven result overrode the all-eleven stop")
    outcome = reader.receipts()
    candidates = [row for row in outcome["losses"] if row["gates"]["governing_seven_only_complete"]]
    require(len(candidates) == 1 and candidates[0]["birth"] == 107 and outcome["tally"]["governing_seven_only_complete"] == 1
            and outcome["prefixes"][-1]["governing_seven_paid"] and not outcome["prefixes"][-1]["all_eleven_paid"],
            "An otherwise complete governing-seven result was not tracked separately")
    return {"arm_injected_as_stopped": "omit_K", "classification": summarize_loss(candidates[0])}


def main():
    started = perf_counter()
    prefix = reading.archived_prefix()
    fork = reading.fork_certificate()
    fork["signed_originals_at_58"] = source_counts(prefix)
    (HERE / "fork.json").write_text(json.dumps(fork, indent=2) + "\n")
    archive = closed_after58(prefix)
    positive = closed_before114()
    fixture = synthetic_refusal()
    result = {"archived_fixed_prefixes_only": True, "new_draws": 0, "reader_sha256": sha256(CODE.read_bytes()).hexdigest(),
              "archived_after58": archive,
              "positive_through114": positive, "synthetic_classification_check": fixture,
              "elapsed_seconds": round(perf_counter() - started, 3)}
    (HERE / "calibration.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"stage_sha256": fork["fork_stage_sha256"], "archived_end": archive["end"],
                      "archived_tally": archive["tally"], "first_failures": archive["first_failures"],
                      "positive_births": [row["birth"] for row in positive["decisions"]],
                      "elapsed_seconds": result["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
