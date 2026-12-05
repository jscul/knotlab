"""Explain only the sealed second suffix through its winning birth 114."""

import argparse
from itertools import combinations, product
import json

from pysat.solvers import Minisat22

from source import (HERE, O, ORIGINAL_MASK, Q, Q_BAD, R, R_BAD, WORDS, archived, cnf,
                    complement, cut_indices, digest, forbid, full_table, pins, projected,
                    require, rosters, sibling, source_inputs, state, valid, word)


TICKET = "FREE-TWO-GENERATION-20261205-001"
SEAL = "893320812319eeeca43a27f781730c11c1330d80"
T = (60, 1, 45, 10)
N = (17, 58, 60)
SIGNS = ("0000", "1111")
RESTORING = ("immediate", "MK", "D", "J")
ANCESTRAL = ("MK", "D", "J")
PORTS = tuple("".join(p) for p in product("01", repeat=3))


def inspect_cell(stage, w):
    fixed = pins(T, w)
    models = projected(stage, fixed)
    table = {}
    for name, axes, words in (("operands", N, PORTS), ("R", R, WORDS), ("Q", Q, WORDS)):
        cells = {}
        with Minisat22(bootstrap_with=cnf(stage)) as solver:
            for candidate in words:
                if (s := state(solver, fixed + pins(axes, candidate), stage)) is not None:
                    cells[candidate] = hex(s)
        table[name] = cells
    support = {}
    for label in table["operands"]:
        us = projected(stage, fixed + pins(N, label))
        support[label] = [hex(u) for u in sorted(us)]
    require(set(models) == {int(u, 16) for us in support.values() for u in us},
            "the operand cells fail to partition the original support by union")
    return models, {"examples_by_word": table, "originals_per_operand_word": support}


def original_loss(base, births, indices, arm, original, r, t):
    """Track one omitted source input only. A new holder has meaning starting at 104."""
    units = pins(O, word(original, O))
    first = {}
    last_models = {}
    for age in range(99, 115):
        stage = rosters(base, births[:age], indices)[arm]
        queries = {"entire_original": units, "forbidden_R_word": units + pins(R, r)}
        if age >= 104:
            queries["target_word"] = units + pins(T, t)
        with Minisat22(bootstrap_with=cnf(stage)) as solver:
            for name, query in queries.items():
                s = state(solver, query, stage)
                if s is None:
                    if name not in first:
                        last = last_models.get(name)
                        lost_word = None if last is None else word(last, births[age - 1])
                        require(last is None or lost_word in ("000", "111"), "a witness extended an allegedly lost input")
                        first[name] = {"birth": age, "knot": births[age - 1],
                                       "last_state": None if last is None else hex(last), "last_state_on_knot": lost_word}
                else:
                    require(name not in first, "unavailable old cell returned under appended laws")
                    last_models[name] = s
    require(first["entire_original"]["birth"] == first["forbidden_R_word"]["birth"] == 102,
            "source input no longer expires at the certified birth")
    previous = rosters(base, births[:101], indices)[arm]
    law = births[101]
    with Minisat22(bootstrap_with=cnf(previous)) as solver:
        seen = [w for w in PORTS if state(solver, units + pins(law, w), previous) is not None]
    require(seen == [complement(t[0]) * 3], "erased original did not force a single equal operand word")
    first["entire_original"]["operand_words_at_last_prefix"] = seen
    return first


def single_flip(before, after, w):
    """For every full losing state test a counterexample to a 60-only flip law by law."""
    fixed = pins(T, w)
    touched = [(i - 29, k) for i, k in enumerate(after) if 60 in k]
    require(touched == [(104, (17, 19, 60)), (114, N)], "wrong incidences for 60")
    forbidden = complement(w[0]) * 2
    with Minisat22(bootstrap_with=cnf(before)) as solver:
        for birth, k in touched:
            mates = tuple(v for v in k if v != 60)
            require(state(solver, fixed + pins(mates, forbidden), before) is None,
                    f"birth {birth} could reject the 60-only flip")
    rows = []
    for u, old in sorted(projected(before, fixed).items()):
        new = old ^ (1 << 60)
        require(valid(new, after) and word(new, T) == sibling(w, 0) and new & ORIGINAL_MASK == u,
                "an original failed its constructive sole-name flip")
        rows.append({"original": hex(u), "before": hex(old), "after": hex(new)})
    return {"incident_births": dict(touched), "no_counterexample": True, "all_originals": rows}


def run():
    refs = {}
    base, parent, _ = source_inputs(refs)
    tape = archived(TICKET, "-E001_free", "physical/group-1.json", SEAL, refs)
    require(tape["group"] == 1 and tape["seed"] == 202612052379001 and tape["birth_offset"] == 99
            and tape["terminal_absolute_birth"] == 114 and len(tape["births"]) == len(tape["accepted_events"]) == 15
            and tape["whole_source_stage"] == digest(base + parent), "wrong or overlong released suffix")
    expected = dict(birth=114, holder=60, slot=0, axes=list(T), words=list(SIGNS),
                    knot=list(N), payer=[17, 60])
    require(tape["decision"] == expected, "selected physical target does not match the seal")
    births = parent + tuple(map(tuple, tape["births"]))
    for i, e in enumerate(tape["accepted_events"], 100):
        require(e["birth"] == e["absolute_birth"] == i and e["knot"] == list(births[i - 1])
                and e["stage_sha256"] == digest(base + births[:i]), "wrong released event or prefix")
    payer = {17, 60}
    donors = [(i - 29, k) for i, k in enumerate(base + births[:-1]) if payer <= set(k)]
    require(donors == [(104, (17, 19, 60))] and tape["accepted_events"][-1]["held_pair"] == sorted(payer),
            "different winner payer or sources")
    indices = cut_indices(base, 99, 18, 22, 4, 13)
    histories = [rosters(base, b, indices) for b in (parent, births[:-1], births)]
    source, before, after = histories
    old_table, new_table = full_table(before["intact"], T), full_table(after["intact"], T)
    require(old_table == list(WORDS) and sorted(set(WORDS) - set(new_table)) == list(SIGNS)
            and all(len({w[:j] + w[j + 1:] for w in new_table}) == 8 for j in range(4)), "intact target mask differs")
    result, domains = {}, {}
    for arm in indices:
        signed = {}
        domains[arm] = {}
        for w in SIGNS:
            # The other three T coordinates select exactly one compatible forbidden R word.
            r, = (x for x in R_BAD if x[1:] == w[1:])
            old, old_cells = inspect_cell(before[arm], w)
            new, new_cells = inspect_cell(after[arm], w)
            if arm in RESTORING:
                require(new and set(new_cells["examples_by_word"]["R"]) == {r}, "a restoration bypasses the source R")
            source_set = set(projected(source[arm], pins(R, r)))
            remaining_source = set(projected(after[arm], pins(R, r)))
            require(set(new) <= remaining_source <= source_set, "original lineage breaks its source constraint")
            missing = {hex(u): original_loss(base, births, indices, arm, u, r, w)
                       for u in sorted(source_set - new.keys())}
            with Minisat22(bootstrap_with=cnf(after[arm])) as solver:
                still_real = {u for u in source_set if state(solver, pins(O, word(u, O)), after[arm]) is not None}
            require(still_real == remaining_source == new.keys(), "a living source original failed to restore this final target")
            resets = {}
            for name, extra in (("R", forbid(R, R_BAD)), ("Q", forbid(Q, Q_BAD))):
                resets[name] = [hex(u) for u in sorted(projected(after[arm], pins(T, w), extra))]
            require(not resets["R"] and (arm not in ANCESTRAL or not resets["Q"]), "reimposition was bypassed")
            domains[arm][w] = set(new)
            signed[w] = {"compatible_forbidden_R": r, "all_pre_target_originals": len(old),
                         "before": old_cells, "after": new_cells,
                         "source_99_originals": [hex(u) for u in sorted(source_set)],
                         "final_target_originals": [hex(u) for u in sorted(new)],
                         "source_originals_still_present_with_any_state": len(still_real),
                         "source_exceptions": missing, "originals_after_reimposing": resets,
                         "one_complete_restoration_per_original": {hex(u): hex(new[u]) for u in sorted(new)}}
        low, high = (signed[w] for w in SIGNS)
        for stage in ("before", "after"):
            for name in ("operands", "R", "Q"):
                require({complement(v) for v in low[stage]["examples_by_word"][name]}
                        == high[stage]["examples_by_word"][name].keys(), "complement table mismatch")
            for cell, us in low[stage]["originals_per_operand_word"].items():
                peers = high[stage]["originals_per_operand_word"][complement(cell)]
                require({int(u, 16) ^ ORIGINAL_MASK for u in us} == {int(u, 16) for u in peers},
                        "complement input sets differ")
        require({u ^ ORIGINAL_MASK for u in domains[arm][SIGNS[0]]} == domains[arm][SIGNS[1]],
                "complement restoring originals differ")
        result[arm] = signed
    flips = {w: single_flip(before["intact"], after["intact"], w) for w in SIGNS}
    require(all(len(m["all_originals"]) == 24 for m in flips.values()), "wrong physical sibling cohort")
    intersections = {}
    for w in SIGNS:
        cohorts = {label: domains[label][w] for label in RESTORING}
        cohorts["intact_lost"] = {int(r["original"], 16) for r in flips[w]["all_originals"]}
        intersections[w] = {f"{a}/{b}": len(cohorts[a] & cohorts[b]) for a, b in combinations(cohorts, 2)}
    return {"source_seal": SEAL, "source_receipts": refs, "endpoint": expected,
            "source_sha256": digest(source["intact"]), "before_sha256": digest(before["intact"]),
            "after_sha256": digest(after["intact"]), "lower": len(base), "births_sampled_after_99": 15,
            "paid_by": donors, "operand_order": N, "intact_target_before": old_table, "intact_target_after": new_table,
            "arms": result, "restoring_input_intersections": intersections, "every_losing_state_can_flip_60_alone": flips}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = run()
    payload = json.dumps(data, separators=(",", ":"), sort_keys=True) + "\n"
    if args.write:
        path = HERE / "winner.json"
        if path.exists():
            require(path.read_text() == payload, "saved winner receipt disagrees")
        else:
            path.write_text(payload)
    for label, signs in data["arms"].items():
        a = signs["0000"]
        print(label, sorted(a["after"]["examples_by_word"]["operands"]),
              len(a["final_target_originals"]), "of", len(a["source_99_originals"]))
