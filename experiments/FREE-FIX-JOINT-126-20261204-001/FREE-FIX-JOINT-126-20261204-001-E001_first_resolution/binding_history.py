"""Explain when the actual resolving knot's signed words became possible on the free history."""

from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys

from pysat.solvers import Minisat22

from offers_on_pair import OUT, ROOT, WORDS, HOLDER, conditional_words, original_pins, read

sys.path.insert(0, str(ROOT / "experiments/RELEASE-SHARED-27-20261204-001/RELEASE-SHARED-27-20261204-001-E001_endpoint_and_continuation"))
from companion_changes import paired_states
from projection_ports import clauses, model_state, pins, word_at

SEAL = "5729c8be9c59a04b05dce5b01c655d8208f34942"


def parent_rows(laws, names):
    with Minisat22(bootstrap_with=clauses(laws)) as solver:
        return {hex(w): ["".join(bits) for bits in product("01", repeat=len(names))
                         if solver.solve(assumptions=original_pins(w) + pins(names, bits))] for w in WORDS}


def two_births(base, births, prepare, resolve, after_masks):
    """Keep all other terminal knots and test the two observed births singly and together."""
    ports = births[resolve - 1]
    width = 1 + max(max(t) for t in base + births)
    rows = []
    for keep_preparing, keep_resolving in product((False, True), repeat=2):
        omitted = {b for b, keep in ((prepare, keep_preparing), (resolve, keep_resolving)) if not keep}
        laws = base + [t for b,t in enumerate(births, 1) if b not in omitted]
        masks = [sum(1 << n for n in law) for law in laws]
        with Minisat22(bootstrap_with=clauses(laws)) as solver:
            panels = conditional_words(solver, ports)
            recovered = {}
            for original, actual_mask in zip(WORDS, after_masks):
                lost_sign = int(actual_mask == 1)
                for word in panels[hex(original)][str(lost_sign)]:
                    fixed = original_pins(original) + [HOLDER + 1 if lost_sign else -HOLDER - 1] + pins(ports, word)
                    if not solver.solve(assumptions=fixed):
                        raise ValueError("Could not reconstruct the restored signed word")
                    state = model_state(solver, width)
                    if any(state & mask in (0, mask) for mask in masks):
                        raise ValueError("A restored complete state violates a retained knot")
                    violated = [b for b in sorted(omitted) if word_at(state, births[b - 1]) in ("000", "111")]
                    if not violated:
                        raise ValueError("The formerly lost sign satisfies the actual terminal roster")
                    recovered.setdefault(hex(original), {})[word] = {"full_state": hex(state),
                                                                     "omitted_births_violated": violated}
            rows.append({"omitted_births": sorted(omitted), "signed_ending_words": panels,
                         "formerly_lost_sign_witnesses": recovered})
    prep = births[prepare - 1]
    shared = set(prep) & set(ports)
    if len(shared) != 1:
        raise ValueError("The two observed knots must have a single shared distinction for this explanation")
    shared_name, = shared
    pair_at_resolution = [n for n in ports if n != shared_name]
    pair_at_preparation = [n for n in prep if n != shared_name]
    order = [HOLDER, *pair_at_resolution, *pair_at_preparation, shared_name]
    without_both = base + [t for b,t in enumerate(births, 1) if b not in (prepare, resolve)]
    words_without_both = parent_rows(without_both, order)
    return {"preparing_birth": prepare, "resolving_birth": resolve, "cases": rows,
            "without_either_law": {"shared_name": shared_name, "names_in_word_order": order,
                                   "allowed_words_on_each_original": words_without_both},
            "interpretation": "Delete laws from the one observed terminal roster, with every other law and each original word held fixed."}


def explain():
    source = OUT / "stream/history.json"
    h = read(source, SEAL)
    if h["outcome"] != "resolved" or h["first_resolution"] != h["terminal_birth"]:
        raise ValueError("This retrospective check requires a resolving last birth")
    end = h["terminal_birth"]
    base, births = h["base"], h["births"]
    knot = h["stopping_knot"]
    pre = base + births[:-1]
    names = {*knot, HOLDER}
    introduced, pairs = {}, {}
    holder_contacts = []
    for b, law in [(0, t) for t in base] + list(enumerate(births[:-1], 1)):
        for n in names.intersection(law):
            introduced.setdefault(n, {"birth": b, "law": law})
        for pair in combinations(knot, 2):
            if set(pair) <= set(law):
                pairs.setdefault(pair, []).append({"birth": b, "law": law})
        if HOLDER in law and set(law).intersection(knot):
            holder_contacts.append({"birth": b, "law": law})
    start = max(x["birth"] for x in introduced.values())
    latest_law = births[start - 1]
    all_before_last_name = base + births[:start - 1]
    existing = {n for t in all_before_last_name for n in t}
    parent_names = sorted((names | set(latest_law)) & existing)
    events = []
    current = None
    losing_masks = h["target_masks_after"]
    first_equal = {}
    with Minisat22(bootstrap_with=clauses(base + births[:start])) as solver:
        for b in range(start, end):
            if b != start:
                for clause in clauses([births[b - 1]]):
                    solver.add_clause(clause)
            panels = conditional_words(solver, knot)
            for w, mask in zip(WORDS, losing_masks):
                lost = "1" if mask == 1 else "0"
                values = panels[hex(w)][lost]
                if not values:
                    raise ValueError("A target sign was already absent before the registered stop")
                if all(x in ("000", "111") for x in values):
                    first_equal.setdefault(hex(w), b)
            if panels != current:
                events.append({"birth": b, "actual_knot": births[b - 1], "signed_words": panels})
                current = panels
    if set(first_equal) != {hex(w) for w in WORDS}:
        raise ValueError("The resolving birth did not erase precisely the expected uniform words")
    if len(set(first_equal.values())) != 1:
        raise ValueError("The two complementary words disagree on the first uniform stage")
    prepare = next(iter(first_equal.values()))
    bounds = {hex(w): paired_states(pre, w) for w in WORDS}
    return {"source_sha256": sha256(source.read_bytes()).hexdigest(), "stage_before_trigger": end - 1,
            "resolving_knot": knot, "first_birth_of_each_name": introduced,
            "earlier_occurrences_of_sponsoring_pairs": [{"pair": pair, "occurrences": v} for pair,v in pairs.items()],
            "all_earlier_knots_naming_holder_and_one_resolving_name": holder_contacts,
            "first_stage_with_all_names": start, "actual_prefixes_examined": end - start,
            "earliest_all_equal_for_lost_sign": first_equal, "all_conditional_changes": events,
            "before_last_resolving_name_appeared": {"birth": start - 1, "old_names": parent_names,
                                                  "target_words": parent_rows(all_before_last_name, parent_names)},
            "minimum_other_changes_while_still_open": bounds,
            "two_observed_births": two_births(base, births, prepare, end, losing_masks),
            "measurement": "Least number of names other than 126 differing in two complete states with 126 opposite on a common target original input immediately before its resolution."}


if __name__ == "__main__":
    result = explain()
    (OUT / "binding_history.json").write_text(json.dumps(result, indent=2) + "\n")
    print("Changes", [event["birth"] for event in result["all_conditional_changes"]])
    print("First forced equal", result["earliest_all_equal_for_lost_sign"])
    print("Fewest other names", {k:r["minimum_other_changes"] for k,r in result["minimum_other_changes_while_still_open"].items()})
