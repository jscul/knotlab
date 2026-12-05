"""Read the effect each actual proposal would have had on the two pinned original inputs."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

from pysat.solvers import Glucose4

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name
SOURCE = ROOT / "artifacts/RELEASE-SHARED-27-20261204-001/RELEASE-SHARED-27-20261204-001-E001_endpoint_and_continuation/stream"
sys.path.insert(0, str(ROOT / "experiments/FIX-JOINT-126-20261204-001/FIX-JOINT-126-20261204-001-E001_one_birth"))
from projection_ports import clauses, pins

HOLDER = 126
WORDS = (0x000affd, 0x7ff5002)
ORIGINALS = tuple(range(27))
PATTERNS = ["".join(bits) for bits in product("01", repeat=3)]
MIXED = [p for p in PATTERNS if p not in ("000", "111")]
REFERENCE_OFFER = [126, 324, 514]


def read(path, revision=None):
    raw = path.read_bytes()
    if revision:
        committed = subprocess.check_output(["git", "show", f"{revision}:{path.relative_to(ROOT)}"], cwd=ROOT)
        if raw != committed:
            raise ValueError(f"Unsealed evidence at {path.name}")
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def original_pins(word):
    return [n + 1 if (word >> n) & 1 else -n - 1 for n in ORIGINALS]


def possible_signs(solver, fixed, port_pins=None):
    result = 0
    for sign in (0, 1):
        pin = [*fixed, HOLDER + 1 if sign else -HOLDER - 1]
        if port_pins is None:
            possible = solver.solve(assumptions=pin)
        else:
            possible = any(solver.solve(assumptions=pin + extra) for extra in port_pins)
        if possible:
            result |= 1 << sign
    return result


def classify(masks):
    if masks == [3, 3]:
        return "both_open"
    if masks == [0, 0]:
        return "both_original_inputs_erased"
    if masks in ([1, 2], [2, 1]):
        return "resolved_on_both_inputs"
    raise ValueError(f"Breaking complementation at fixed input: {masks}")


def conditional_words(solver, offer):
    by_input = {}
    for word in WORDS:
        fixed = original_pins(word)
        by_input[hex(word)] = {str(bit): [pattern for pattern in PATTERNS
                                         if solver.solve(assumptions=[*fixed, HOLDER + 1 if bit else -HOLDER - 1,
                                                                      *pins(offer, pattern)])] for bit in (0, 1)}
    return by_input


def attach_refusals(result, history, revision):
    certificates = read(ROOT / history["refusal_witnesses"]["file"], revision)["refusals"]
    lookup = {row["raw_draw"]: row for row in certificates}
    for row in result["condition_changing_proposals"]:
        if row["status"] == "rejected":
            cert = lookup[row["raw_draw"]]
            if (cert["offer"], cert["next_birth"]) != (row["offer"], row["next_birth"]):
                raise ValueError("The reported refusal does not belong to this proposal")
    for row in result["first_of_each_type"].values():
        if row["status"] != "rejected":
            continue
        cert = lookup[row["raw_draw"]]
        prefix = history["base"] + history["births"][:row["next_birth"] - 1]
        required = pins(cert["missing_triple"], cert["missing_word"])
        with Glucose4(bootstrap_with=clauses(prefix)) as solver:
            offered_words = [word for word in PATTERNS
                             if solver.solve(assumptions=required + pins(row["offer"], word))]
        if not offered_words or any(word in MIXED for word in offered_words):
            raise ValueError("The alleged loss of a required word is unsupported")
        row["example_gate_failure"] = {"older_triple": cert["missing_triple"], "required_word": cert["missing_word"],
                                       "offer_words_if_required_word_held": offered_words}


def trace(history, raw, start, rows):
    stage = history["base"] + history["births"][:start]
    width = 1 + max(map(max, stage))
    cursor = start
    fixed = [original_pins(w) for w in WORDS]
    outcomes = Counter()
    classifications = []
    earliest = {}
    reference_draws = []
    holder_raw = Counter()
    holder_births = []
    masks = [3, 3]
    with Glucose4(bootstrap_with=clauses(stage)) as solver:
        if [possible_signs(solver, p) for p in fixed] != masks:
            raise ValueError("Both target words must initially admit both holder signs")
        for offset, row in enumerate(rows, 1):
            index, next_birth, pair, third, offer, status, reason = row
            if (next_birth != cursor + 1 or raw["raw_offset"] + offset != index
                    or masks != [3, 3] or sorted([*pair, third]) != offer):
                raise ValueError("Raw clock, offer, or stopping condition disagrees")
            if status == "repeat":
                result = "repeat"
                after = masks.copy()
            elif max(offer) == width:
                # The new third always extends the old state by taking a value opposite one partner.
                after = masks.copy()
                result = classify(after)
            else:
                moves = [pins(offer, pattern) for pattern in MIXED]
                after = [possible_signs(solver, p, moves) for p in fixed]
                result = classify(after)
            outcomes[status, result] += 1
            if offer == REFERENCE_OFFER:
                reference_draws.append(row)
            if HOLDER in offer:
                holder_raw[status] += 1
                if status == "accepted":
                    holder_births.append({"birth": next_birth, "offer": offer})
            if result in ("resolved_on_both_inputs", "both_original_inputs_erased"):
                event = {"raw_draw": index, "next_birth": next_birth, "held_pair": pair, "third": third,
                         "offer": offer, "status": status, "gate_reason": reason, "effect": result,
                         "target_masks_after_hypothetical_addition": after}
                classifications.append(event)
                key = f"{status}_{result}"
                if key not in earliest:
                    earliest[key] = {**event, "conditional_words_before": conditional_words(solver, offer)}
            if status == "accepted":
                if history["births"][cursor] != offer:
                    raise ValueError("The accepted raw offer differs from the actual history")
                for clause in clauses([offer]):
                    solver.add_clause(clause)
                actual = [possible_signs(solver, p) for p in fixed]
                if after != actual:
                    raise ValueError("Hypothetical and actual target projections differ")
                cursor += 1
                width = max(width, max(offer) + 1)
                masks = after
    return {"start_birth": start, "last_birth": cursor, "number_of_draws": len(rows),
            "counts": {s: {e: n for (k,e),n in sorted(outcomes.items()) if k == s}
                       for s in sorted({k for k,e in outcomes})},
            "reference_offer": REFERENCE_OFFER, "reference_offer_appearances": reference_draws,
            "proposals_containing_126": dict(holder_raw), "accepted_births_containing_126": holder_births,
            "condition_changing_proposals": classifications, "first_of_each_type": earliest, "last_masks": masks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pilot", "sealed"))
    parser.add_argument("--revision")
    parser.add_argument("--offers", type=Path, default=OUT / "stream/offers.json.gz")
    args = parser.parse_args()
    if args.mode == "pilot":
        history = read(SOURCE / "followup.json")
        raw = read(SOURCE / "followup_offers.json.gz")
        started = perf_counter()
        result = trace(history, raw, raw["last_preceding_accepted_birth"], raw["rows"][:128])
        print("Archived pilot", result["number_of_draws"], "draws in", round(perf_counter() - started, 3), "seconds")
        return
    if not args.revision:
        parser.error("The produced history and raw trace need a committed revision")
    history_path = OUT / "stream/history.json"
    history = read(history_path, args.revision)
    raw_path = args.offers.resolve()
    raw = read(raw_path, args.revision)
    if raw["raw_offset"] != 2321 or raw["last_preceding_accepted_birth"] != 1476:
        raise ValueError("The new interval must begin after raw draw 2321 and accepted birth 1476")
    result = trace(history, raw, 1476, raw["rows"])
    if result["last_birth"] != history["terminal_birth"] or raw["rows"][-1][5] != "accepted":
        raise ValueError("Raw proposal window differs from the registered stop")
    attach_refusals(result, history, args.revision)
    result.update({"history_sha256": sha256(history_path.read_bytes()).hexdigest(),
                   "raw_trace_sha256": sha256(raw_path.read_bytes()).hexdigest(),
                   "convention": "Bit 0 permits 126=0; bit 1 permits 126=1. Refused proposals do not enter later stages."})
    (OUT / "offer_effects.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result["counts"], result["last_masks"])


if __name__ == "__main__":
    main()
