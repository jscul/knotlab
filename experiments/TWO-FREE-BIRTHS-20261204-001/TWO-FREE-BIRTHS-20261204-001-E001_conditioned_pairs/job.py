"""Exhaust each registered second-offer menu after a fixed lawful first offer."""

from collections import Counter
from functools import cache
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter

import numpy as np
from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name
ONE = "READING-AND-SPACING-20261204-001A/READING-AND-SPACING-20261204-001A-E001_next_offer"
ONE_DATA = ROOT / "artifacts" / ONE / "census.json"
PREDICTION = ROOT / "research/READING-AND-SPACING-20261204-001/prediction.json"
MENU_SHA = "1b756695ccef121d5a007a9fc58d6dcf177e1aa9e690dece849b92fbef65277b"
PREDICTION_SHA = "ed9ce7eb7c6b6446e276bb6b084a3823a766979b7735dc306067f1a7ec65f593"
sys.path.insert(0, str(ROOT / "experiments" / ONE))
import census as previous

sys.path.insert(0, str(ROOT / "experiments" / previous.OLD))
from growth import Held, clauses


def pairs(laws):
    return {p for k in laws for p in combinations(k, 2)}


def save(path, record):
    text = json.dumps(record, separators=(",", ":")) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_text() != text:
            raise ValueError(f"different receipt already exists at {path}")
        return
    temp = path.with_suffix(".tmp")
    temp.write_text(text)
    temp.replace(path)


@cache
def source():
    original, width, _, raw_paths = previous.stored_stage("case-007")
    one = json.loads(ONE_DATA.read_bytes())
    prediction = json.loads(PREDICTION.read_bytes())["closest"]
    comparison = prediction["gate_comparison"]
    firsts = tuple(map(tuple, comparison["legal_predicted_offers_in_checked"]))
    if (previous.file_digest(PREDICTION) != PREDICTION_SHA or previous.digest(firsts) != MENU_SHA
            or firsts != tuple(sorted(set(firsts))) or len(firsts) != 124 or comparison["gate_unread"] != 0
            or tuple(map(tuple, one["stage"])) != original or one["stage_sha256"] != previous.digest(original)
            or one["joint_winners"] or one["weightings"] != [0.6, 0.9]):
        raise ValueError("the committed base stage, first-list identity or weighting differs")
    seeds = [previous.check_pair(tuple(int(s, 16) for s in twin), original, width) for twin in one["witness_pairs"]]
    inherited = {tuple(row["offer"]): row["gate"] for row in one["determinations"]}
    if set(inherited) != {(8, 53, 92), (37, 84, 92)}:
        raise ValueError("the inherited two raw determinations differ")
    frozen_word = prediction["input_word"]
    if len(frozen_word) != len(previous.OLDER) or set(frozen_word) != {"0", "1"}:
        raise ValueError("malformed predeclared earlier input")
    return {
        "original": original, "width": width, "firsts": firsts, "seeds": seeds, "inherited": inherited,
        "held_before": pairs(original), "frozen_word": frozen_word, "source_paths": raw_paths,
        "old_before": one["catalogue"]["old"]["count"],
    }


def states_for_target(laws, word=None):
    pins = [] if word is None else [v + 1 if bit == "1" else -v - 1 for v, bit in zip(previous.OLDER, word)]
    states = {}
    with Glucose4(bootstrap_with=clauses(laws)) as solver:
        for value in (0, 1):
            lit = previous.TARGET + 1 if value else -previous.TARGET - 1
            if solver.solve(assumptions=[*pins, lit]):
                state = sum(1 << (v - 1) for v in solver.get_model() if v > 0)
                if any((state >> a) & 1 == (state >> b) & 1 == (state >> c) & 1 for a, b, c in laws):
                    raise AssertionError("model does not satisfy the raw knots")
                states[str(value)] = hex(state)
    return states


def refusal_for_pair(p, w):
    triple = tuple(sorted((*p, w)))
    return {"passes": False, "missing_triple": triple,
            "missing_word": "".join("1" if n == w else "0" for n in triple)}


def fan_refusal(held, offered):
    """Two followers of a common equal pair must agree; a third knot then forces its other name."""
    for (x, y), z in (((offered[0], offered[1]), offered[2]),
                      ((offered[0], offered[2]), offered[1]),
                      ((offered[1], offered[2]), offered[0])):
        for v in sorted(held.fans.get((x, y), ())):
            for w in sorted(held.fans.get(tuple(sorted((v, z))), ())):
                if w not in (x, y):
                    return refusal_for_pair((x, y), w)
        for p in sorted(held.centres.get(x, set()) & held.centres.get(y, set())):
            if z not in p:
                return refusal_for_pair(p, z)
    return None


def check_missing(stage_before, offer, refusal):
    triple, word = refusal["missing_triple"], refusal["missing_word"]
    if (tuple(triple) in (*stage_before, offer) and len(set(word)) == 1) or len(triple) != len(set(triple)):
        raise AssertionError("a missing word is permitted to be absent on this triple")
    pins = [v + 1 if bit == "1" else -v - 1 for v, bit in zip(triple, word)]
    with Glucose4(bootstrap_with=clauses(stage_before)) as solver:
        if not solver.solve(assumptions=pins):
            raise AssertionError("the required gate word was absent before this offer")
        for clause in clauses((offer,)):
            solver.add_clause(clause)
        if solver.solve(assumptions=pins):
            raise AssertionError("the gate refusal word survives")


def accepts(state, offer):
    x, y, z = offer
    return not ((state >> x) & 1 == (state >> y) & 1 == (state >> z) & 1)


def screen(stage, width, menu, seeds):
    remaining = np.asarray(menu, dtype=np.int32)
    pairs_used = []
    cover_sizes = []
    for pair in seeds:
        if not all(accepts(s, stage[-1]) for s in pair):
            continue
        pair = previous.check_pair(pair, stage, width)
        covered = previous.survivor_mask(remaining, pair, width)
        removed = int(covered.sum())
        if removed:
            pairs_used.append(pair)
            cover_sizes.append(removed)
            remaining = remaining[~covered]
    generated = 0
    calls = 0
    raw_determiners = []
    solver = previous.Twins(stage, width)
    try:
        while len(remaining):
            offered = tuple(map(int, remaining[0]))
            calls += 1
            pair = solver.try_offer(offered)
            if pair is None:
                raw_determiners.append(offered)
                remaining = remaining[1:]
            else:
                pair = previous.check_pair(pair, (*stage, offered), width)
                covered = previous.survivor_mask(remaining, pair, width)
                if not covered[0]:
                    raise AssertionError("counterexample did not cover the pinned offer")
                pairs_used.append(pair)
                cover_sizes.append(int(covered.sum()))
                remaining = remaining[~covered]
                generated += 1
    finally:
        solver.close()
    if not pairs_used or sum(cover_sizes) + len(raw_determiners) != len(menu):
        raise AssertionError("second old menu was not partitioned or first stage had no ambiguity")
    return raw_determiners, [[hex(x), hex(y)] for x, y in pairs_used], cover_sizes, calls, generated


def original_counterfactual(context, second, supported, inherited):
    """Original stage plus the second law, without the first, for attribution."""
    original = context["original"]
    if inherited:
        return {"determines": True, "gate": context["inherited"][second]}
    for twin in context["seeds"]:
        if all(accepts(s, second) for s in twin):
            return {"determines": False, "opposing_states_hex": [hex(x) for x in twin]}
    # For an originally supported noninherited law this must reproduce the old certificate.
    solver = previous.Twins(original, context["width"])
    try:
        twin = solver.try_offer(second)
    finally:
        solver.close()
    if twin is None:
        if supported:
            raise AssertionError("previous complete census missed a raw determination")
        return {"determines": True}
    twin = previous.check_pair(twin, (*original, second), context["width"])
    return {"determines": False, "opposing_states_hex": [hex(x) for x in twin]}


def branch(context, first, index, *, pilot=False):
    original = context["original"]
    width = context["width"]
    before = context["held_before"]
    support = [p for p in combinations(first, 2) if p in before]
    if not support or first in original or first[-1] >= width:
        raise ValueError("first was not a supported nonrepeat old offer")
    stage = (*original, first)
    # The source used the packed full gate. Replay the first stage with the separate
    # exact, four-word-class MiniSat implementation used to verify its predecessor.
    sys.path.insert(0, str(ROOT / "experiments" / previous.PREVIOUS))
    from referee import endpoint_gate
    gate_first = endpoint_gate(stage)
    if not gate_first["passes"]:
        raise ValueError("first offer did not pass the independently replayed gate")
    reference = None
    if not pilot:
        reference = states_for_target(stage, context["frozen_word"])
        if len(reference) != 1:
            raise AssertionError("first did not resolve the frozen input")
    old, fresh, ways = previous.catalogue(stage, width)
    full_old = len(old)
    held = Held(stage)
    if pilot:
        # Endpoint shape and gate are real; no scientific branch is read in a pilot.
        old = old[:2048]
    raw, twins, counts, calls, new_pairs = screen(stage, width, old, context["seeds"])
    details = []
    all_second_pairs = set(held.pairs)
    for second in raw:
        is_inherited = second in context["inherited"]
        blocked = (context["inherited"].get(second) or fan_refusal(held, second)
                   or previous.gate((*stage, second)))
        if "missing_triple" in blocked:
            check_missing(stage, second, blocked)
        before_support = [p for p in combinations(second, 2) if p in before]
        after_support = [p for p in combinations(second, 2) if p in all_second_pairs]
        item = {"offer": second, "gate": blocked, "inherited_from_one_offer": is_inherited,
                "held_pairs_before_first": before_support, "held_pairs_after_first": after_support}
        if not pilot:
            item["without_first"] = original_counterfactual(context, second, bool(before_support), is_inherited)
        outcomes = states_for_target((*stage, second))
        if len(outcomes) != 2:
            raise AssertionError("a raw determining law did not preserve nonconstant output")
        item["post_target_states_hex"] = outcomes
        if blocked["passes"] and not pilot:
            item["without_first"]["gate"] = previous.gate((*original, second))
            save(OUT / "signals" / f"{index:03d}_{second[0]}_{second[1]}_{second[2]}.json",
                 {"first": first, "second": second, "detail": item})
        details.append(item)
    if not pilot and not set(context["inherited"]) <= set(raw):
        raise AssertionError("a formerly determining raw law lost its determination")
    winners = [row["offer"] for row in details if row["gate"]["passes"]]
    catalogue = {
        "old": {"count": full_old, "sha256": previous.digest(old)},
        "fresh": {"count": len(fresh), "sha256": previous.digest(fresh)}, "held_pairs": len(fresh),
        "new_old_second_offers": full_old - (context["old_before"] - 1),
        "new_fresh_second_offers": len(fresh) - len(before),
        "old_counts_by_eligible_pair_count": dict(sorted(Counter(ways.values()).items())),
    }
    return {
        "index": index, "first": first, "held_pairs_for_first": support, "first_gate": gate_first,
        "stage_after_first_sha256": previous.digest(stage), "reference_outputs_after": reference,
        "catalogue": catalogue, "witness_pairs": twins, "newly_covered_old_offers_per_pair": counts,
        "new_witness_pairs": new_pairs, "old_offer_twin_sat_queries": calls,
        "certified_ambiguous_old_offers": sum(counts), "certified_ambiguous_fresh_offers": len(fresh),
        "determinations": details, "joint_winners": winners,
    }


def cases():
    for i, first in enumerate(source()["firsts"]):
        yield f"{i:03d}", {"index": i, "first": first}


def run(case_id, payload):
    started = perf_counter()
    context = source()
    index = payload["index"]
    first = tuple(payload["first"])
    if context["firsts"][index] != first or case_id != f"{index:03d}":
        raise ValueError("case is outside the frozen ordered roster")
    row = branch(context, first, index)
    save(OUT / "branches" / f"{case_id}.json", row)
    return {"index": index, "first": first, "old": row["catalogue"]["old"]["count"],
            "fresh": row["catalogue"]["fresh"]["count"], "raw": len(row["determinations"]),
            "legal": row["joint_winners"], "seconds": perf_counter() - started}


def pilot():
    for case in ("case-009", "case-011"):
        original, _, witnesses, _ = previous.stored_stage(case)
        # Take an actual old accepted law near the end of a different saved history.
        stop = len(original) - 1
        while max(original[stop]) > max(map(max, original[:stop])):
            stop -= 1
        prefix, accepted = original[:stop], original[stop]
        width = 1 + max(map(max, prefix))
        old_before, _, _ = previous.catalogue(prefix, width)
        context = {"original": prefix, "width": width, "held_before": pairs(prefix), "inherited": {},
                   "old_before": len(old_before), "seeds": [tuple(s & ((1 << width) - 1) for s in pair)
                                                           for pair in witnesses]}
        started = perf_counter()
        record = branch(context, accepted, -1, pilot=True)
        print(case, "unscored sibling", len(prefix), "knots;", record["catalogue"]["old"]["count"],
              "full old menu; first gate, 2048-claim sample and fresh controls took", round(perf_counter() - started, 3), "s")


if __name__ == "__main__":
    if sys.argv[1:] != ["pilot"]:
        raise SystemExit("Use 'pilot' for timing, or the shared runner to run the frozen roster.")
    pilot()
