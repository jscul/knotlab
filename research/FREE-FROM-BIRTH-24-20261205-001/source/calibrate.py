"""Replay the archived repeat and source-to-transfer checks without new offers."""

from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
path = ROOT / "experiments" / TICKET / f"{TICKET}-E001_free" / "reading.py"
spec = spec_from_file_location("b383_calibrated_reader", path)
reading = module_from_spec(spec)
spec.loader.exec_module(reading)


def repeat_checks():
    donor, prefix, refs = reading._closed_prefix()
    state = reading.start(donor["base"], prefix["births"], prefix["accepted_events"])
    source_proof = reading.source_checks(state)
    prior = reading.sealed_module("b383_closed_static", f"research/{reading.PRIOR}/same_pair/check.py")
    arms, raw, lower = prior.frozen_references(state)
    static = prior.audit_step("static", prior.CHOSEN["static"], state.stage, arms, raw, reading.source.old_gates.GateBook())
    require = reading.require
    require(state.K is None and len(state.births) == 24 and static["all_required_same_payer_gates_pass"],
            "The static alternate changed or advanced the production reader")
    path = f"{reading.ARCHIVE}/repeat/group-{reading.GROUP}.json"
    observed, observed_ref = reading.source.request.recorded(reading.CLOSURE, path)
    event = observed["accepted_events"][-1]
    age, knot = event["birth"], tuple(event["knot"])
    marker = state.observe(age, knot, state.stage + (knot,), offer={**event, "absolute_birth": age, "local_birth": 1})
    result = state.receipt()
    require(json.loads(json.dumps(marker)) == observed["decision"] and age == 25 and marker["phase"] == "K"
            and result["first_Q_closures"]["omit_J"]["birth"] == 25 and state.N is None
            and result["first_D_request"] is None, "The archived first K or its J closure does not replay")
    later = result["K_source_readings"]["after"]
    availability = {name: [word for word in reading.Q_WORDS if word in words] for name, words in later.items()}
    counts = {name: {word: (cell["before"]["count"], cell["after"]["count"])
                     for word, cell in row["signs"].items()}
              for name, row in static["controls"].items()}
    require(list(counts["omit_J"].values()) == [(2, 2), (2, 2)] and list(counts["omit_D"].values()) == [(29, 29), (29, 29)]
            and list(counts["omit_M"].values()) == [(2, 0), (2, 0)] and list(counts["omit_M_K"].values()) == [(2, 2), (2, 2)],
            "The closed alternate's signed original counts differ")
    return {"source_references": (*refs, observed_ref), "source": source_proof,
            "observed_K": marker, "observed_Q_after": availability, "observed_first_closures": result["first_Q_closures"],
            "static_diagnostic": {"knot": static["knot"], "payer": static["actual_payer"], "paid": static["all_required_same_payer_gates_pass"],
                                  "originals_before_after": counts, "lower_route": lower, "read_by_production_observer": False}}


def historical_source(ticket, family, seal, group, ages, counts, route):
    archive = f"artifacts/{ticket}/{ticket}-E001_{family}"
    record = reading.source.request.recorded
    donor, donor_ref = record(seal, f"{archive}/donors/group-{group}.json")
    tape, tape_ref = record(seal, f"{archive}/later/group-{group}.json")
    cutoff = ages[-1]
    reader = reading.source.Source.replay(donor["base"], tape["births"][:cutoff], tape["accepted_events"][:cutoff],
                                          prepare_local=reading.transfer.prepare_local)
    bundle, report = reader.origin(), reader.receipt()
    first = next(item for item in report["N_attempts"] if item["passes"])
    signed = [(item["before_lost"], item["after_sibling_on_same_original"]) for item in first["original_supports"]]
    reading.require(tuple(report[role]["birth"] for role in ("M", "K", "N")) == ages and signed == [counts, counts]
                    and bundle["frozen_D_route"]["kind"] == route, "The previously qualified N failed replay")
    details = {"references": (donor_ref, tape_ref), "marks": [report[role] for role in ("M", "K", "N")],
               "signed_originals": signed, "D_route": bundle["frozen_D_route"],
               "fresh_pair": first["matched_local"]["selection"]}
    return bundle, details


def historical_transfer(bundle):
    previous = "FREE-TWO-GENERATION-20261205-001"
    seal = "893320812319eeeca43a27f781730c11c1330d80"
    key = f"artifacts/{previous}/{previous}-E001_free"
    branch, ref = reading.source.request.recorded(seal, f"{key}/physical/group-1.json")
    expected, expected_ref = reading.source.request.recorded(seal, f"{key}/readings/group-1.json.gz")
    observer = reading.continuation(bundle)
    stage = tuple(map(tuple, bundle["stage"]))
    for law, event in zip(branch["births"], branch["new_accepted_events"], strict=True):
        age = event["absolute_birth"]
        stage += (tuple(law),)
        stop = observer.observe(age, law, stage, offer={**event, "birth": age, "absolute_birth": age})
        reading.require(bool(stop) == (age == 114), "The closed transfer stopped at a different birth")
    result = observer.receipts()
    retained = observer.controls.receipts()
    winner = next(row for row in result["losses"] if row["primary"])
    survivor_counts = [row["cohort"] for row in winner["intact_originals"]]
    reading.require(json.loads(json.dumps(result["decision"])) == expected["decision"] and result["tally"] == expected["tally"]
                    and survivor_counts == [24, 24] and winner["paid_check"]["paid_both"]
                    and retained["last_birth"] == result["end"] == 114 and len(retained["steps"]) == 15
                    and not any(retained["first_failures"].values()), "The closed signed transfer or payment replay differs")
    return {"references": (ref, expected_ref), "decision": result["decision"], "signed_originals": survivor_counts,
            "exact_payer_steps": len(retained["steps"]), "tally": result["tally"]}


def run():
    start = perf_counter()
    smoke = repeat_checks()
    _, b51 = historical_source("PAIRED-SOURCE-GROWTH-20261205-001", "free", "55734fa180593362cf7ee8ef0c31ce4f3a72f5ad", 1,
                               (22, 30, 51), (14, 14), "first_request_shadow")
    origin, b99 = historical_source("DIRECT-DEEP-REUSE-20261205-001", "direct", "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f", 6,
                                    (18, 22, 99), (34, 34), "baseline_lower")
    transfer = historical_transfer(origin)
    return {"archived_only": True, "fresh_draws": 0, "fixed_prefix": smoke, "historical_sources": (b51, b99),
            "historical_transfer": transfer, "seconds": round(perf_counter() - start, 3)}


if __name__ == "__main__":
    report = run()
    (HERE / "calibration.json").write_text(json.dumps(report, indent=2) + "\n")
    print("Checked sealed birth 24, observed K25 and one static alternate, historical N51/N99 and transfer 114.", report["seconds"])
