"""Verify the producer's saved certificate coverage against the independent replay."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

import numpy as np
from pysat.solvers import MinisatGH

import replay


PRODUCED = (replay.ROOT / "artifacts/TWO-FREE-BIRTHS-20261204-001"
            / "TWO-FREE-BIRTHS-20261204-001-E001_conditioned_pairs")


def state_in(stage, raw, target, value):
    ref = replay.previous()
    word = int(raw, 16)
    if (word < 0 or word.bit_length() > max(replay.occupied(stage)) + 1 or ref.bit(word, target) != value
            or any(not ref.holds(word, row) for row in stage)):
        raise ValueError("A reported output state violates the raw knots or output value")
    return word


def gate_certificate(before, second, gate):
    if gate["passes"]:
        return False
    ref = replay.previous()
    triple = tuple(gate["missing_triple"])
    word = gate["missing_word"]
    scope = set(replay.occupied(before)) | set(second)
    if (len(set(triple)) != 3 or not set(triple) <= scope or len(word) != 3 or not set(word) <= {"0", "1"}
            or (triple in before + (second,) and len(set(word)) == 1)):
        raise ValueError(f"The stated gate certificate uses an inadmissible test word on {triple}")
    pins = ref.pins(triple, word)
    with MinisatGH(bootstrap_with=list(ref.nae(before))) as solver:
        if not solver.solve(assumptions=pins):
            raise ValueError(f"The reported missing word on {triple} was already absent before the offer")
        for clause in ref.nae((second,)):
            solver.add_clause(clause)
        if solver.solve(assumptions=pins):
            raise ValueError(f"The reported missing word survives the offer on {triple}")
    return True


def certificate_cover(stage, offered, report, remaining_should_be):
    width = max(replay.occupied(stage)) + 1
    ref = replay.previous()
    pending = offered
    counts = []
    for twins in report["witness_pairs"]:
        first, second = ref.verify_disagreement(stage, replay.FIXED, replay.OUTPUT, twins)
        a, b, c = pending.T
        survives = np.ones(len(pending), dtype=np.bool_)
        for raw in (first, second):
            values = np.fromiter((ref.bit(raw, x) for x in range(width)), dtype=np.bool_, count=width)
            survives &= (values[a] != values[b]) | (values[a] != values[c])
        counts.append(int(survives.sum()))
        pending = pending[~survives]
    uncovered = [tuple(map(int, row)) for row in pending]
    if (counts != report["newly_covered_old_offers_per_pair"] or uncovered != remaining_should_be
            or sum(counts) != report["certified_ambiguous_old_offers"]):
        raise ValueError("The producer's concrete twins do not cover exactly its ambiguous old offers")
    return len(counts)


def compare_branch(index, result, report, endpoint, catalogue, word, permanent):
    ref = replay.previous()
    first = tuple(result["first"])
    if tuple(report["first"]) != first or report["index"] != index:
        raise ValueError("A reported first differs from the independently replayed branch")
    stage = endpoint + (first,)
    current = catalogue.after(first)
    kept = catalogue.old[:current.removed_root_index] + catalogue.old[current.removed_root_index + 1:]
    old = sorted(kept + [tuple(map(int, row)) for row in current.newly_supported])
    offered = replay.packed(old)
    old_sha, fresh_sha = replay.digest(old), replay.digest(current.fresh)
    approved = report["catalogue"]
    _, _, new_name = current.fresh[0]
    flags = np.zeros((new_name, new_name), dtype=np.uint8)
    for a, b in catalogue.pairs | set(current.added_pairs):
        flags[a, b] = 1
    a, b, c = offered.T
    way_counts = {str(i): int(n) for i, n in enumerate(np.bincount(flags[a, b] + flags[a, c] + flags[b, c])) if n}
    holding_first = [list(pair) for pair in replay.held_pairs((first,)) & catalogue.pairs]
    if (approved["old"] != {"count": result["old"], "sha256": old_sha}
            or approved["fresh"] != {"count": result["fresh"], "sha256": fresh_sha}
            or approved["held_pairs"] != len(current.fresh) or len(old) != result["old"]
            or approved["new_old_second_offers"] != result["newly_supported_old"]
            or approved["new_fresh_second_offers"] != len(result["new_pairs"])
            or approved["old_counts_by_eligible_pair_count"] != way_counts or "0" in way_counts
            or report["certified_ambiguous_fresh_offers"] != result["fresh"]
            or not report["first_gate"]["passes"] or report["first_gate"]["triple_projections"] != result["first_gate_triples"]
            or sorted(report["held_pairs_for_first"]) != sorted(holding_first)
            or report["stage_after_first_sha256"] != replay.digest(stage)):
        raise ValueError("A complete child-menu, gate or proposal-multiplicity receipt disagrees")
    reference = report["reference_outputs_after"]
    if len(reference) != 1:
        raise ValueError("The accepted first did not settle exactly one output on the fixed input")
    for outcome, raw in reference.items():
        state = state_in(stage, raw, replay.OUTPUT, int(outcome))
        if ref.projected(state, replay.FIXED) != word:
            raise ValueError("A reported reference state uses a different old-input word")
    determinations = [tuple(r["second"]) for r in result["raw_determining"]]
    actual = [tuple(r["offer"]) for r in report["determinations"]]
    if determinations != actual:
        raise ValueError(f"Exact child determination lists differ for first offer {first}")
    checked_certs = certificate_cover(stage, offered, report, actual)
    winners = [r["second"] for r in result["raw_determining"] if r["gate"]["passes"]]
    if winners != report["joint_winners"]:
        raise ValueError("An independently adjudicated joint-winner list differs")
    checked_refusals = 0
    counterfactuals = Counter()
    for expected, stated in zip(result["raw_determining"], report["determinations"], strict=True):
        second = tuple(stated["offer"])
        paid_by = replay.held_pairs((second,))
        presupport = sorted(list(p) for p in paid_by & catalogue.pairs)
        postsupport = sorted(list(p) for p in paid_by & (catalogue.pairs | set(current.added_pairs)))
        if (stated["gate"]["passes"] != expected["gate"]["passes"] or not postsupport
                or stated["held_pairs_before_first"] != presupport or stated["held_pairs_after_first"] != postsupport
                or stated["inherited_from_one_offer"] != (second in permanent)
                or expected["enabled_by_a_new_pair"] != (not presupport)):
            raise ValueError("A raw determiner was classified under the wrong support or gate")
        checked_refusals += gate_certificate(stage, second, stated["gate"])
        outcomes = stated["post_target_states_hex"]
        if set(outcomes) != {"0", "1"}:
            raise ValueError("A reported determination omitted one output value")
        for outcome, raw in outcomes.items():
            state_in(stage + (second,), raw, replay.OUTPUT, int(outcome))
        counter = stated["without_first"]
        if counter["determines"]:
            if second not in permanent:
                with ref.Disagreements(endpoint + (second,), replay.FIXED, replay.OUTPUT) as miter:
                    if miter.solver.solve():
                        raise ValueError("The second offer alone admits a common-input disagreement")
            counterfactuals["determining"] += 1
        else:
            ref.verify_disagreement(endpoint + (second,), replay.FIXED, replay.OUTPUT, counter["opposing_states_hex"])
            counterfactuals["ambiguous"] += 1
        counterfactuals["unsupported_without_first"] += not presupport
    return {"first": first, "old_menu_sha256": old_sha, "fresh_menu_sha256": fresh_sha,
            "disagreement_pairs": checked_certs, "gate_refusals": checked_refusals,
            "counterfactuals": dict(counterfactuals)}


def main():
    started = perf_counter()
    ref = replay.previous()
    path = replay.HERE / "receipt.json"
    summary = replay.read(path)
    endpoint, _, source_sha = ref.load_exceptional_stage()
    if summary["source_sha256"] != source_sha or summary["firsts_due"] != len(summary["rows"]):
        raise ValueError("Complete independent replay required before comparison")
    expected_paths = [PRODUCED / "branches" / f"{i:03}.json" for i in range(summary["firsts_due"])]
    if set(expected_paths) != set((PRODUCED / "branches").glob("*.json")):
        raise ValueError("The primary branch roster is missing a numbered file or contains an extra result")
    catalogue = replay.Catalogue(endpoint)
    word = replay.read(replay.PREDECESSOR / "prediction.json")["closest"]["input_word"]
    permanent = replay.permanent_obstructions()
    rows = []
    for i, (source, result) in enumerate(zip(expected_paths, summary["rows"], strict=True)):
        production = source.read_bytes()
        cross = compare_branch(i, result, json.loads(production), endpoint, catalogue, word, permanent)
        cross["branch_sha256"] = sha256(production).hexdigest()
        rows.append(cross)
        if len(rows) % 30 == 0:
            print(f"Compared {len(rows)} serialized branch receipts", flush=True)
    rollup = {"first_branches_compared": len(rows), "menu_hashes_matched": 2 * len(rows),
              "recorded_disagreement_pairs_verified": sum(row["disagreement_pairs"] for row in rows),
              "recorded_gate_refusals_replayed": sum(row["gate_refusals"] for row in rows),
              "counterfactuals": dict(sum((Counter(row["counterfactuals"]) for row in rows), Counter())),
              "independent_receipt_sha256": sha256(path.read_bytes()).hexdigest(),
              "seconds": round(perf_counter() - started, 6),
              "peak_rss_mib": round(getrusage(RUSAGE_SELF).ru_maxrss / 1024, 3)}
    out = replay.HERE / "comparison.json"
    pending = out.with_suffix(".tmp")
    pending.write_text(json.dumps(rollup | {"branches": rows}, indent=2) + "\n")
    pending.replace(out)
    print(json.dumps(rollup, indent=2))


if __name__ == "__main__":
    main()
