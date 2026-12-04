"""Test the one-input-word prediction frozen for both archived stages."""

import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import statistics
import sys
from time import perf_counter

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = "SECOND-BINDING-20261203-001"
FAMILY = f"{PREVIOUS}-E001_free_continuations"
DATA = ROOT / "artifacts" / PREVIOUS / FAMILY
sys.path.insert(0, str(ROOT / "experiments" / PREVIOUS / FAMILY))
import birth193_offers as first
import referee as verified


def sources():
    before, _ = first.source()
    branch = json.loads((DATA / "continuations/case-007.json").read_text())
    parent = verified.archived_parent()
    suffix = verified.triples(branch["suffix"])
    if (verified.digest(suffix) != branch["suffix_sha256"]
            or parent["parent_sha256"] != branch["parent_sha256"]):
        raise ValueError("The saved continuation failed its archive checks")
    nearest = json.loads((DATA / "independent/nearest.json").read_text())
    if nearest["suffix_sha256"] != branch["suffix_sha256"]:
        raise ValueError("The saved counterstates refer to a different suffix")
    endpoint = parent["stage"] + suffix
    fixed = tuple(range(92))
    pair = nearest["endpoint_minimum"]["states_hex"]
    checked = verified.verify_twin(endpoint, fixed, 92, pair)
    word = int(nearest["endpoint_minimum"]["shared_pre200_word_hex"], 16)
    if int(checked[0], 16) % (1 << 92) != word:
        raise ValueError("Incorrect archived older-input word")
    return {
        "calibration": (before, first.SUPPORT, (0, 0, 1, 1, 1), 37),
        "closest": (endpoint, fixed, tuple(word >> x & 1 for x in fixed), 92),
    }


def equality_classes(stage, fixed, values, output, bit):
    """Partition names by equality in every extension at this input/output."""
    names = sorted({x for law in stage for x in law})
    pins = [x + 1 if value else -x - 1 for x, value in zip(fixed, values)]
    pins.append(output + 1 if bit else -output - 1)
    active = [names]
    finished = []
    with Minisat22(bootstrap_with=list(first.clauses(stage)) + [[p] for p in pins]) as solver:
        if not solver.solve():
            raise ValueError("Both output values must be realized before the new offer")
        while active:
            group = active.pop()
            representative = group[0] + 1
            split = False
            for name in group[1:]:
                other = name + 1
                if (solver.solve(assumptions=[representative, -other])
                        or solver.solve(assumptions=[-representative, other])):
                    ones = {x - 1 for x in solver.get_model() if x > 0}
                    active.extend(([x for x in group if x in ones],
                                   [x for x in group if x not in ones]))
                    split = True
                    break
            if not split:
                finished.append(group)
    return sorted(finished)


def signature(stage, fixed, values, output):
    classes = [equality_classes(stage, fixed, values, output, b) for b in (0, 1)]
    labels = [{v: i for i, grp in enumerate(groups) for v in grp} for groups in classes]
    names = sorted(labels[0])
    held = {p for t in stage for p in combinations(sorted(t), 2)}
    laid = {tuple(sorted(t)) for t in stage}
    candidates = []
    counts = {"neither": 0, "drop_0_only": 0, "drop_1_only": 0, "both": 0}
    for a, b, c in combinations(names, 3):
        if ((a, b) not in held and (a, c) not in held and (b, c) not in held) or (a, b, c) in laid:
            continue
        zero, one = [lbl[a] == lbl[b] == lbl[c] for lbl in labels]
        key = ("neither", "drop_0_only", "drop_1_only", "both")[zero + 2 * one]
        counts[key] += 1
        if zero != one:
            candidates.append((a, b, c))
    # Each held pair has one distinct fresh offer. Every old state extends to it.
    counts["neither"] += len(held)
    digest = sha256(json.dumps(candidates, separators=(",", ":")).encode()).hexdigest()
    record = {"fixed": fixed, "input_word": "".join(map(str, values)), "output": output,
              "classes_by_output": classes, "all_offers_by_local_effect": counts,
              "fresh_third_offers": len(held), "predicted_completions": len(candidates),
              "candidate_list_sha256": digest}
    return candidates, record


def examine_offers(stage, fixed, values, output, candidates, limit):
    passes = []
    counterexample = None
    durations = []
    gate = first.fast_gate()
    for offer in candidates[:limit]:
        with_offer = (*stage, offer)
        started = perf_counter()
        admitted = gate(with_offer)
        durations.append(perf_counter() - started)
        if not admitted:
            continue
        passes.append(offer)
        if counterexample is None:
            twin = verified.exact_twin(with_offer, fixed, output)
            if twin:
                word = "".join(str(int(twin[0], 16) >> v & 1) for v in fixed)
                if tuple(map(int, word)) == tuple(values):
                    raise AssertionError("Local prediction failed on its own input word")
                counterexample = {"offer": offer, "other_input_word": word,
                                  "post_opposite_states_hex": twin}
    return {"gate_checked": len(durations), "gate_unread": len(candidates) - len(durations),
            "legal_predicted_count_in_checked": len(passes),
            "legal_predicted_offers_in_checked": passes,
            "first_legal_false_positive": counterexample}, durations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gate-limit", type=int, default=0,
                        help="Check this many closest-stage predicted offers in lexical order")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.gate_limit < 0:
        parser.error("use a nonnegative limit")
    reports = {}
    for name, source in sources().items():
        candidates, row = signature(*source)
        if name == "calibration":
            # The old study gated every offer that killed either output on this
            # input, a superset of the present signature. Others cannot determine.
            archived = json.loads((DATA / "birth193/offers.json").read_text())["all_held_pairs"]
            known = {tuple(x["offer"]) for x in archived["legal_determining"]}
            hits = sorted(known.intersection(candidates))
            row["known_legal_winners"] = sorted(known)
            row["predicted_legal_winners"] = hits
            row["missed_legal_winners"] = sorted(known.difference(candidates))
        else:
            row["gate_comparison"], times = examine_offers(*source, candidates, args.gate_limit)
            ticket = HERE.name + "A"
            census_path = ROOT / "artifacts" / ticket / (ticket + "-E001_next_offer") / "census.json"
            if census_path.is_file():
                census = json.loads(census_path.read_text())
                if census["stage_sha256"] != verified.digest(source[0]):
                    raise ValueError("Offer census and prediction read different stages")
                predicted = set(candidates)
                raw_winners = [tuple(x["offer"]) for x in census["determinations"]]
                row["raw_determining_offers_in_signature"] = [t for t in raw_winners if t in predicted]
                row["raw_determining_offers_outside_signature"] = [t for t in raw_winners if t not in predicted]
                row["joint_legal_determining_count"] = len(census["joint_winners"])
            if times:
                print(f"Gate sample mean {statistics.mean(times):.5f}s. "
                      f"Estimated serial full class {statistics.mean(times) * len(candidates):.1f}s.")
        reports[name] = row
        print(name, row["all_offers_by_local_effect"], "predicted", len(candidates))
    if args.output:
        args.output.write_text(json.dumps(reports, indent=2) + "\n")


if __name__ == "__main__":
    main()
