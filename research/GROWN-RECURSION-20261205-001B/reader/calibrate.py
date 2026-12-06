"""Replay the supplied 65 then 99 chain and its prospectively computed menus."""

import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from time import perf_counter
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
CODE = ROOT / "experiments" / TICKET / f"{TICKET}-E001_free"


def load(name):
    spec = spec_from_file_location(f"b392_calibration_{name}", CODE / f"{name}.py")
    item = module_from_spec(spec)
    spec.loader.exec_module(item)
    return item


receiving, menu, physical = load("receiving"), load("menu"), load("physical")
read, require = receiving.read, receiving.require


def matches_actual(menu_result, event):
    offer = (tuple(event["knot"]), tuple(event["held_pair"]))
    return any((tuple(row["knot"]), tuple(row["payer"])) == offer for row in menu_result["qualified"])


def compare_chosen(before, decision):
    keys = receiving.menu_keys(before, decision["birth"])
    require(keys == (receiving.comparison_key(decision),), "The normalized menu and chronological primary differ")
    return keys


def stage_one():
    fixed = physical.fixed()
    archived = receiving.previous.archived_prefix()
    reader = receiving.first_start(fixed["base"], fixed["births"], fixed["events"])
    stage = fixed["stage"]
    require(stage == archived["stage"][:len(stage)] and len(fixed["births"]) == 58, "The production and archived first forks differ")
    for age, law in enumerate(archived["births"][58:64], 59):
        stage += (law,)
        require(reader.observe(age, law, stage, offer=archived["events"][age - 1]) is None, "The archived fixture has an earlier first mark")
    started = perf_counter()
    full_menu = menu.on_reader(reader, menu.first())
    elapsed = perf_counter() - started
    marked = archived["events"][-1]
    choice = reader.observe(65, tuple(marked["knot"]), stage + (tuple(marked["knot"]),), offer=marked)
    require(choice and choice["birth"] == 65 and tuple(choice["axes"]) == (46, 4, 44, 25), "The known first licensed primary does not replay")
    normalized = compare_chosen(full_menu, choice)
    actual_blob, contrast = receiving.archived(
        "artifacts/FREE-READING-FROM-58-20261205-001/FREE-READING-FROM-58-20261205-001-E001_free/streams/stream-3/physical.json")
    actual_at_65 = json.loads(actual_blob)["accepted_events"][6]
    require(not matches_actual(full_menu, actual_at_65), "The different actual third was offered as a qualified first transfer")
    # The chronological reader may score this archive fixture, but production enrollment must reject it.
    try:
        receiving.prepare(archived["base"], archived["births"], archived["events"], reader, choice)
    except ValueError as exc:
        require("unoffered" in str(exc), "The observed-only enrollment refused the fixture for the wrong reason")
    else:
        raise ValueError("The production enrollment accepted an unoffered archive write")
    refused = {"passes": False, "selection": None, "status": "synthetic_local_refusal",
               "attempts": [{"rank": 1, "anchors": (0, 2)}], "eligible_count": 1}
    with patch.object(receiving.transfer, "prepare_local", return_value=refused):
        locked = receiving._prepare(archived["base"], archived["births"], archived["events"], reader, choice, archived_fixture=True)
    require(not locked["passes"] and locked["reader"] is None and locked["enrollment"]["mark"]["birth"] == 65,
            "A local refusal switched the receiving mark")
    enrollment = receiving._prepare(archived["base"], archived["births"], archived["events"], reader, choice, archived_fixture=True)
    require(enrollment["passes"] and enrollment["status"] == "enrolled" and enrollment["enrollment"]["observed_mark"] is False,
            "The known local source preparation did not succeed")
    return archived, enrollment, {"observed_archival_knot": actual_at_65["knot"], "actual_reference": contrast,
                                  "supplied_decision": choice, "normalized_menu_identity": normalized,
                                  "raw_mass": full_menu["exact_raw_mass"], "menu_seconds": round(elapsed, 4),
                                  "synthetic_local_refusal_locked_same_mark": True}


def stage_two(archived, prepared):
    reader = prepared["reader"]
    fork = reader.menu_state()
    raw, sealed_fork_ref = receiving.archived(f"research/{receiving.PREDECESSOR}/reader/fork.json")
    sealed_fork = json.loads(raw)
    expected_labels = {"omit_mark": "omit_65", "fresh_true_mark": "fresh_true_65", "fresh_null_mark": "fresh_null_65"}
    for role, row in fork["paid"].items():
        expected = expected_labels.get(role, role)
        require(receiving.previous.canonical(row) == receiving.previous.canonical(
            {key: sealed_fork["paid"][expected][key] for key in row})
            and tuple(fork["cuts"][role]) == tuple(sealed_fork["cuts"][expected]),
            "The dynamic source creates a different paid layout from the already checked archived source")
    require(fork["configuration"]["slots"] == (1, 3) and fork["configuration"]["h1"] == 46,
            "The archive fixture selected the wrong receiving slots")
    for slot in fork["configuration"]["slots"]:
        axes = (46, 58, 44, 25) if slot == 1 else (46, 4, 44, 58)
        for sign in ("0001", "1110"):
            for bit in "01":
                word = sign[:slot] + bit + sign[slot + 1:]
                require(receiving.aligned_sign(axes, word, slot, fork["configuration"]) == sign, "The orientation depends on the new holder")
                wrong = word[0].translate(read.FLIP) + word[1:]
                require(receiving.aligned_sign(axes, wrong, slot, fork["configuration"]) is None, "A mixed old orientation passed")
    path = f"artifacts/{receiving.PARENT_FAMILY}/streams/stream-7/physical.json"
    tape_blob, tape_ref = receiving.archived(path)
    tape = tape_blob.decode("ascii")
    take = receiving.transfer.prior.array_prefix
    before_99, events = read.laws_of(take(tape, "births", 33)), take(tape, "accepted_events", 33)
    stage = archived["stage"]
    for age, (law, event) in enumerate(zip(before_99, events, strict=True), 66):
        stage += (law,)
        require(reader.observe(age, law, stage, offer=event) is None, "The archival second branch has an earlier primary")
    started = perf_counter()
    full_menu = menu.for_receiving(reader)
    elapsed = perf_counter() - started
    actual = take(tape, "accepted_events", 34)[-1]
    require(not matches_actual(full_menu, actual), "The different actual third was offered as the qualified second transfer")
    tip, tip_ref = receiving.archived(f"research/{receiving.PREDECESSOR}/next_payment/result.json")
    choice = {**json.loads(tip)["evidence"]["licensed_tip"], "gate_reason": "licensed_whole_stage"}
    law = tuple(choice["knot"])
    target = reader.observe(99, law, stage + (law,), offer=choice)
    require(target and target["birth"] == 99 and target["stronger_older"] and tuple(target["axes"]) == (46, 4, 44, 58),
            "The known second licensed primary or its stronger older mate does not replay")
    normalized = compare_chosen(full_menu, target)
    detail = next(row for row in reader.losses if row["primary"])
    for info in detail["signed"].values():
        require(info["intact_siblings"]["cohort"] == 91 and info["intact_siblings"]["all_survive"]
                and [info["restorations"][r]["count"] for r in ("omit_mark", "bare_K", "omit_D", "omit_J")] == [104, 12, 1, 1]
                and info["immediate_fixed_originals"]["counts"]["fixed_h_admits_reversal"] == 104
                and info["older_58_fixed_originals"]["counts"]["fixed_h_admits_reversal"] == 12,
                "The archived second signed cohorts differ")
    return {"fork": fork, "recorded_references": (sealed_fork_ref, tape_ref, tip_ref), "observed_archival_knot": actual["knot"],
            "supplied_decision": target, "normalized_menu_identity": normalized, "raw_mass": full_menu["exact_raw_mass"],
            "menu_seconds": round(elapsed, 4), "receipts": reader.receipts()}


def main():
    started = perf_counter()
    archived, first, first_summary = stage_one()
    first_done = perf_counter()
    second = stage_two(archived, first)
    detail = second.pop("receipts")
    fork = second.pop("fork")
    report = next(row for row in detail["losses"] if row["primary"])
    signed = {word: {"siblings": row["intact_siblings"]["signed_counts"], "gates": row["gates"],
                     "return_counts": {name: case["count"] for name, case in row["restorations"].items()},
                     "newest_fixed_originals": row["immediate_fixed_originals"]["counts"],
                     "older_fixed_originals": row["older_58_fixed_originals"]["counts"]} for word, row in report["signed"].items()}
    full = gzip.compress(json.dumps({"fork": fork, "complete_signed_receipts": detail}, separators=(",", ":")).encode(), mtime=0)
    full_path = HERE / "calibration_evidence.json.gz"
    full_path.write_bytes(full)
    evidence = {"new_draws": 0, "supplementary_fixture_only": True,
                "receiving_sha256": sha256((CODE / "receiving.py").read_bytes()).hexdigest(),
                "menu_sha256": sha256((CODE / "menu.py").read_bytes()).hexdigest(),
                "first": first_summary, "enrollment": first["enrollment"], "second": second, "signed_second": signed,
                "complete_evidence": {"path": full_path.name, "sha256": sha256(full).hexdigest()},
                "seconds": {"first": round(first_done - started, 4), "total": round(perf_counter() - started, 4)}}
    (HERE / "calibration.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(json.dumps({"first": first_summary["normalized_menu_identity"], "second": second["normalized_menu_identity"],
                      "roles": len(detail["primary_paid_roles"]), "seconds": evidence["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
