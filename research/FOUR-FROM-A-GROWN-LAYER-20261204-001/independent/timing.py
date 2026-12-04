"""Retrospective audit of the same holder's birth and determination stages."""

from collections import Counter
import json
from time import perf_counter

from core import HERE, Projection, reading_disagreement, shortest, stamp
from replay import GROWTH, ORIGINAL_NAMES, SEALED_SHA, load_selection


def measure(base, births, holder, limit):
    stage = base + births
    with Projection(stage) as reader:
        rows = {name: shortest(reader, (holder, name), limit) for name in ORIGINAL_NAMES}
    distances = {name: row.get("bond_distance") for name, row in rows.items()}
    bounded = [name for name, distance in distances.items() if distance is None]
    if any(rows[name].get("no_bond_through_arity") != limit for name in bounded):
        raise ValueError("A bounded retrospective member did not exhaust the required arities")
    whole_four = [i for i, knot in enumerate(base) if all(distances[x] == 4 for x in knot)]
    return {"birth": len(births), "stage_sha256": stamp(stage),
            "counts_by_bond_distance": dict(sorted(Counter(d for d in distances.values() if d is not None).items())),
            "distance_at_least": {"value": limit, "members": bounded},
            "all_three_at_four": whole_four, "member_minima": rows}


def main():
    start = perf_counter()
    selected, base, births, _, _ = load_selection(GROWTH / "selection.json")
    holder = selected["holder"]
    occurrence = next(i for i, k in enumerate(births, 1) if holder in k)
    if occurrence != 9:
        raise ValueError("The closest early stage claim changes the raw first appearance")
    older = base + births[:363]
    changed = base + births[:364]
    selected_support = tuple(selected["support"])
    transitions = {}
    for label, support in (("all_starting", ORIGINAL_NAMES), ("selected_support", selected_support)):
        pair = reading_disagreement(older, support, holder)
        if pair is None or reading_disagreement(changed, support, holder) is not None:
            raise ValueError("The recorded 363 to 364 determination transition does not reproduce")
        transitions[label] = {"names": support, "before_disagreement": pair, "after_disagreement": "UNSAT"}
    onset = measure(base, births[:occurrence], holder, 5)
    at_reading = measure(base, births[:364], holder, 4)
    if (onset["counts_by_bond_distance"].get(4) != 13 or len(onset["all_three_at_four"]) != 6
            or at_reading["all_three_at_four"] or at_reading["distance_at_least"]["members"]):
        raise ValueError("The two measured stages disagree with the reported spacing counts")
    out = {"selection_sha256": SEALED_SHA, "holder": holder, "holder_first_appears": occurrence,
           "holder_first_determined": 364, "determining_knot": births[363], "transitions": transitions,
           "at_birth": onset, "at_first_determination": at_reading,
           "scope": "Two fixed stages of the preselected history. Only persistence of determination under additions is used in dating the reading.",
           "seconds": round(perf_counter() - start, 6)}
    (HERE / "timing.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({"first_appears": occurrence, "first_determined": 364, "birth_9_counts": onset["counts_by_bond_distance"],
                      "birth_9_whole_four": onset["all_three_at_four"], "birth_9_larger_lower_bounds": onset["distance_at_least"],
                      "birth_364_counts": at_reading["counts_by_bond_distance"],
                      "seconds": out["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
