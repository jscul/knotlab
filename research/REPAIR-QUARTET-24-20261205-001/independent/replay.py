"""Reconstruct and referee the registered prefix of the two fixed controls."""

import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from subprocess import run

from fidelity import CUT_13, PHASES, Q4, RAW_23, SHARED, fidelity, remap
from finite import chronological, names, need, table


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FAMILY = "REPAIR-QUARTET-24-20261205-001/REPAIR-QUARTET-24-20261205-001-E001_paired_controls"
FREEZE = "cbf21ce5eee372d2a2ec3c3bf207d9d2cfc8451e"
ACTUAL = (5, 22, 28)
ACTUAL_PAIR = (5, 22)
MENU = tuple(x for x in range(31) if x not in {*SHARED, *Q4, 30})
CELLS = {
    "private_intact_off": "B", "private_intact_on": "A",
    "private_lower_off": "L", "private_lower_on": "A",
}


def git_bytes(revision, path):
    return run(["git", "show", f"{revision}:{path}"], cwd=ROOT, capture_output=True, check=True).stdout


def stamp(stage):
    return sha256(json.dumps(stage, separators=(",", ":")).encode()).hexdigest()


def archive():
    """Read inputs from the frozen revision and recover the original tables."""
    contract = json.loads(git_bytes(FREEZE, f"experiments/{FAMILY}/contract.json"))
    blobs = {}
    for path, digest in contract["input_sha256"].items():
        data = git_bytes(contract["input_revision"], path)
        need(sha256(data).hexdigest() == digest, f"Frozen file digest differs: {path}")
        blobs[path] = data
    actual = json.loads(next(data for path, data in blobs.items() if path.endswith("/0001-rank-1206/actual.json")))
    old_private = json.loads(next(data for path, data in blobs.items() if path.endswith("/core-21-full.json")))
    base = tuple(tuple(k) for k in actual["base"])
    born = tuple(tuple(k) for k in actual["births"])
    need(len(base) == 32 and len(born) == 24 and base[13] == CUT_13 and born[-2:] == (RAW_23, ACTUAL),
         "The saved real rosters do not have the registered birth/cut identities")
    source = base + born[:21]
    raw = base + born[:22]
    lower = base[:13] + base[14:] + born[:22]
    need(names(raw) == list(range(31)) and names(source) == names(raw), "The archived held names changed")
    real = {
        "before_24": {"A": raw + (RAW_23,), "B": raw, "L": lower + (RAW_23,)},
        "after_24": {"A": raw + (RAW_23, ACTUAL), "B": raw + (ACTUAL,), "L": lower + (RAW_23, ACTUAL)},
    }
    return source, base, {"intact": raw, "lower": lower}, real, old_private, contract["input_sha256"]


def assemble(source, base, raw, extra, old_holder):
    shared = tuple(sorted((*SHARED, extra))) if extra is not None else SHARED
    copied_names = [v for v in names(source) if v not in shared]
    rename = {**dict(zip(copied_names, range(31, 31 + len(copied_names)), strict=True)), **{v: v for v in shared}}
    q, h = rename[old_holder], max(rename.values()) + 1
    copy = tuple(remap(k, rename) for k in source)
    need(set(names(copy)) & set(names(raw)) == set(shared) and q >= 31, "A copied identity aliases an unshared real name")
    nonshared_pairs = defaultdict(list)
    collisions = []
    for i, knot in enumerate(copy):
        for duo in combinations((v for v in knot if v >= 31), 2):
            nonshared_pairs[duo].append(i)
        if knot in raw or knot in base:
            collisions.append({"private_source_index": i, "knot": knot,
                               "real_starting_index": base.index(knot) if knot in base else None,
                               "real_pre23_index": raw.index(knot) if knot in raw else None})
    linked = {q}
    while neighbors := {v for duo in nonshared_pairs if linked.intersection(duo) for v in duo} - linked:
        linked.update(neighbors)
    repeated = [{"pair": pair, "source_indices": ix} for pair, ix in nonshared_pairs.items()
                if len(ix) >= 2 and set(pair) <= linked]
    paid = ((5, 24, h), (5, q, h), (5, 24, q))
    return shared, rename, q, h, copy, paid, collisions, repeated


def private_stages(raw, copy, paid):
    result = {}
    for label, stage in raw.items():
        result[f"private_{label}_off"] = stage + copy + paid[:-1]
        result[f"private_{label}_on"] = stage + copy + paid
    return {"before_24": result, "after_24": {label: stage + (ACTUAL,) for label, stage in result.items()}}


def projection(real, private):
    out = {}
    differences = []
    for phase in PHASES:
        witnesses = {key: table(stage, Q4) for key, stage in (real[phase] | private[phase]).items()}
        for private_name, actual in CELLS.items():
            for value in sorted(witnesses[private_name].keys() ^ witnesses[actual].keys()):
                side = private_name if value in witnesses[private_name] else actual
                differences.append({"phase": phase, "word": value, "actual": actual, "private": private_name,
                                    "present_in": side, "witness_hex": hex(witnesses[side][value])})
        out[phase] = {label: {w: hex(state) for w, state in rows.items()} for label, rows in witnesses.items()}
    differences.sort(key=lambda row: row["word"])
    return {"states": out, "first_difference": differences[0] if differences else None}


def gate_failures(gates):
    for context, stages in gates.items():
        end = stages[-1]
        if end.get("gate") is None or not end["gate"]["passes"]:
            yield {"context": context, **end}


def attempt(source, base, raw, real, extra, old_holder, *, calibration=False):
    shared, rename, q, h, copy, paid, collision, repeated = assemble(source, base, raw["intact"], extra, old_holder)
    target_ids = (58, 59) if calibration else ((43, 59) if extra is None else (57, 58))
    need((q, h) == target_ids, "The registered held identifier and next fresh name disagree")
    report = {"extra": extra, "old_holder": old_holder, "shared": shared, "rename": rename, "q": q, "helper": h,
              "copy": copy, "copy_sha256": stamp(copy), "paid": paid, "collisions": collision,
              "repeated_private_pairs_in_holder_component": repeated}
    if collision or not repeated:
        report["status"] = "structural_failure"
        return report
    pair_payment = ((5, 24), (5, h), (5, q))
    gates = {kind: chronological(stage, copy, paid, pair_payment, ACTUAL, ACTUAL_PAIR) for kind, stage in raw.items()}
    report["gross_gate_replay"] = gates
    if failures := list(gate_failures(gates)):
        report.update(status="gate_failure", first_failure_by_context=failures)
        return report
    stages = private_stages(raw, copy, paid)
    projected = projection(real, stages)
    profiles = fidelity(source, shared, rename, old_holder, h, real, stages, projected["first_difference"] is None)
    report.update(projection=projected, complete_state=profiles)
    if projected["first_difference"] is not None:
        report["status"] = "quartet_failure"
    elif not profiles["calibration_ok"]:
        report["status"] = "licensed_calibration_failure"
    elif extra is not None and not profiles["registered_state_fidelity"]:
        report["status"] = "state_fidelity_failure"
    else:
        report["status"] = "success"
    return report


def display(result):
    brief = {"rank": result.get("rank"), "extra": result["extra"], "status": result["status"]}
    if result["status"] == "structural_failure":
        brief["collisions"] = result["collisions"]
    if "first_failure_by_context" in result:
        brief["first_failure_by_context"] = result["first_failure_by_context"]
    if "projection" in result:
        brief["first_quartet_difference"] = result["projection"]["first_difference"]
        brief["complete_state_fidelity"] = result["complete_state"]["registered_state_fidelity"]
    return brief


def replay(rank_cap):
    git_bytes(FREEZE, "research/REPAIR-QUARTET-24-20261205-001/preregistration.md")
    source, base, raw, real, old_private, input_hashes = archive()
    pilot = attempt(source, base, raw, real, None, 30, calibration=True)
    need(pilot["status"] == "quartet_failure" and pilot["projection"]["first_difference"]["word"] == "0001"
         and pilot["projection"]["first_difference"]["phase"] == "after_24"
         and pilot["copy"] == tuple(tuple(k) for k in old_private["private_laws"]),
         "The independent calibration failed to recover the old mismatch and private copy")
    output = {"frozen_design": FREEZE, "verified_frozen_input_sha256": input_hashes, "raw_sha256": stamp(real["after_24"]["A"]),
              "pilot": pilot, "extra_name_menu": MENU}
    if rank_cap is None:
        return output
    need(0 <= rank_cap <= len(MENU), "Rank replay exceeds the registered menu")
    first = attempt(source, base, raw, real, None, 14)
    output["holder_swap"] = first
    sequence = []
    for rank, extra in enumerate(MENU[:rank_cap], 1):
        result = attempt(source, base, raw, real, extra, 30)
        result["rank"] = rank
        sequence.append(result)
        if result["status"] == "success":
            break
    output["requested_rank_cap"] = rank_cap
    output["actual_rank_count"] = len(sequence)
    output["extra_name_screen"] = sequence
    return output


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--ranks", type=int, help="Replay only the supplied scientific prefix. With no rank cap, replay only the archived negative.")
    opts = cli.parse_args()
    result = replay(opts.ranks)
    if opts.ranks is None:
        print(json.dumps(display(result["pilot"])))
    else:
        (HERE / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({"holder_swap": display(result["holder_swap"]), "extra_name_screen": [display(r) for r in result["extra_name_screen"]]}, indent=2))
