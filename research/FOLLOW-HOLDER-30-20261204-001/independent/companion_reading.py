"""Project the fixed-original reading of 30 and its two companions at the saved stages."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json

from pysat.solvers import Minisat22

from issued import TERMINAL
from replay_core import (ANCHOR, FOLLOWUP_SEAL, FOLLOWUP_SHA, FULL_INPUT_MASK, HERE, HOLDER, INPUTS, OLD_ARTIFACT,
                         admitted, atomic_record, clauses, exact, git_bytes, model, names, pins, require)


TERMINAL_SEAL = "17e9be5d001fd974c0f25c1cc2fbe09a75c11e4d"
TERMINAL_SHA = "a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350"
COLS = (HOLDER, 37, 55)
ORIGINAL_PINS = (5, 22, 10)
DATES = (23, 73, 59, 88, 104)
FIVE = ((5,22,30), (10,22,30), (10,30,37), (30,37,55), (5,30,55))
NORMALIZED = frozenset(("011", "100", "101", "110"))


def local_relation():
    """Brute force the five small local laws with their original pins held."""
    projection = {}
    for bits in product("01", repeat=len(ORIGINAL_PINS)):
        original = "".join(bits)
        raw = sum(1 << x for x, v in zip(ORIGINAL_PINS, bits, strict=True) if v == "1")
        row = []
        for out in product("01", repeat=len(COLS)):
            state = raw | sum(1 << x for x,v in zip(COLS,out,strict=True) if v == "1")
            if all(admitted(state, law) for law in FIVE):
                row.append("".join(out))
        projection[original] = row
    expected = {"010": sorted(NORMALIZED), "101": sorted(w.translate(str.maketrans("01", "10")) for w in NORMALIZED)}
    direct = {key: row for key,row in projection.items() if {w[0] for w in row} == {"0","1"}}
    require(direct == expected, "The five-law truth table gives a different conditional reading")
    return projection


def projected_rows(stage):
    """Enumerate realized (27 original inputs, 30, 37, 55) via model-derived blockers."""
    projected = {}
    cols = INPUTS + COLS
    width = max(names(stage)) + 1
    raw_models = 0
    with Minisat22(bootstrap_with=list(clauses(stage))) as solver:
        while solver.solve():
            state = model(solver)
            raw = state & FULL_INPUT_MASK
            triple = exact.as_word(state, COLS)
            words = projected.setdefault(raw, {})
            require(0 <= state < 1 << width and triple not in words and all(admitted(state, law) for law in stage),
                    "A projected word repeated or its witness violates a saved law")
            words[triple] = hex(state)
            solver.add_clause(tuple(-literal for literal in pins(cols, exact.as_word(state, cols))))
            raw_models += 1
    return projected, raw_models


def adequate(words, columns):
    outputs = {}
    for word in words:
        index = tuple(word[j] for j in columns)
        outputs.setdefault(index,set()).add(word[0])
    return all(len(s) == 1 for s in outputs.values())


def inspect(stage, age, local, expected_domain):
    projection, models = projected_rows(stage)
    direct_domain = {raw: sum(1 << int(x) for x in {w[0] for w in ps}) for raw,ps in projection.items()}
    require(direct_domain == expected_domain, "The model-blocked enumeration disagrees with the independent signed input census")
    rows = {}
    counts, patterns = Counter(), Counter()
    exemplars = {}
    for raw, words in sorted(projection.items()):
        small = exact.as_word(raw, ORIGINAL_PINS)
        require(set(words) <= set(local[small]), "A model fails the five-law boundary table")
        if direct_domain[raw] != 3:
            continue
        require(small in {"010", "101"}, "Open 30 does not have the required original pins")
        norm = tuple(sorted("".join(str(int(bit) ^ int(small[0])) for bit in w) for w in words))
        require(set(norm) <= NORMALIZED and adequate(words,(1,2)), "The conditional formula fails on a fully pinned open original input")
        first, second = adequate(words,(1,)), adequate(words,(2,))
        classification = {(True,False):"37_only", (False,True):"55_only", (True,True):"either_separately", (False,False):"both_required"}[first,second]
        empty = not adequate(words,())
        require(empty and first == ("110" not in norm) and second == ("101" not in norm), "A projected companion has an inconsistent opposite-sign witness")
        rows[raw] = [sorted(words), list(norm), classification]
        counts[classification] += 1
        patterns[norm] += 1
        exemplars.setdefault(classification, {"full_original_hex":hex(raw), "complete_model_per_projected_word":words})
    for a, row in rows.items():
        b = rows[a ^ FULL_INPUT_MASK]
        require(row[1:] == b[1:] and sorted(w.translate(str.maketrans("01", "10")) for w in row[0]) == b[0],
                "Complementary original inputs do not preserve normalized patterns and support")
    result = {"birth": age, "stage_sha256": exact.stamp(stage), "complete_projected_words": models,
              "feasible_original_inputs": len(projection), "open_original_inputs": len(rows),
              "determination_support_counts": {label: counts[label] for label in ("37_only","55_only","either_separately","both_required")},
              "normalized_table_counts": [[list(w), n] for w,n in sorted(patterns.items())],
              "open_rows": [[hex(raw),*row] for raw,row in rows.items()], "example_exact_states": exemplars}
    return result, rows


def compare_report(local, staged):
    path = TERMINAL.parent.parent / "five_knot_reading.json"
    blob = path.read_bytes()
    report = json.loads(blob)
    require((report["terminal_sha256"],tuple(report["births"]),exact.raw_knots(report["knots"])) == (TERMINAL_SHA,DATES,FIVE),
            "The separate five-law calculation points to a different saved case")
    small = report["local_reading"]
    flat = [[p + "".join(tail), sorted(int(w[0]) for w in allowed if w[1:] == "".join(tail))]
            for p,allowed in sorted(local.items()) for tail in product("01",repeat=2)]
    require(small["names"] == [*ORIGINAL_PINS,37,55] and small["truth_table"] == flat, "A local five-law truth entry differs")
    counts = {}
    for stage, rows in staged:
        found = report["stages"][str(stage["birth"])]
        exact_rows = [[raw, (raw >> ORIGINAL_PINS[0]) & 1, [[int(bit) for bit in w] for w in table],
                       [name for index,name in zip((1,2),(37,55),strict=True) if adequate(table,(index,))]]
                      for raw,(table,_,_) in rows.items()]
        require(found["open_original_inputs"] == len(exact_rows) and found["words"] == exact_rows
                and found["normalized_patterns"] == {",".join(w):n for w,n in stage["normalized_table_counts"]},
                "The separate stage census has a differing input identity, allowed triple, or name sufficiency")
        counts[stage["birth"]] = len(exact_rows)
    return {"source":str(path), "sha256":sha256(blob).hexdigest(), "local_five_law_truth_entries_matched":len(flat),
            "open_original_tables_and_support_classes_matched":counts}


def run():
    start = json.loads(git_bytes(OLD_ARTIFACT / "replication/followup.json", FOLLOWUP_SEAL, FOLLOWUP_SHA))
    terminal = json.loads(git_bytes(TERMINAL, TERMINAL_SEAL, TERMINAL_SHA))
    base, births = exact.raw_knots(terminal["base"]), exact.raw_knots(terminal["births"])
    require(exact.raw_knots(start["base"]) == base and exact.raw_knots(start["births"]) == births[:ANCHOR]
            and len(births) == terminal["terminal_birth"] == 798 and tuple(births[i-1] for i in DATES) == FIVE,
            "Five-law selection or saved stage identity differs from its frozen history")
    prior = json.loads((HERE / "terminal_receipt.json").read_text())
    require(prior["source_sha256"] == TERMINAL_SHA, "Expected the independent anchor and endpoint word ledger")
    ledger = prior["original_word_census"]["exact_first_sign_loss_ledger"]["rows"]
    local = local_relation()
    initial, previous_open = inspect(base + births[:ANCHOR], ANCHOR, local, {r[0]:r[1] for r in ledger})
    final, later_open = inspect(base + births, len(births), local, {r[0]:r[-1] for r in ledger if r[-1]})
    changes = Counter()
    for word, now in later_open.items():
        earlier = previous_open[word]
        require(set(now[0]) <= set(earlier[0]), "A terminal projected triplet is absent from its exact earlier stage")
        changes[(earlier[2],now[2])] += 1
    receipt = {"archives": [[ANCHOR, FOLLOWUP_SEAL, FOLLOWUP_SHA], [len(births), TERMINAL_SEAL, TERMINAL_SHA]],
               "original_triple_order": ORIGINAL_PINS, "read_tuple_order": COLS, "knots_in_five_law_relation": list(zip(DATES,FIVE,strict=True)),
               "unconditioned_original_pins_to_read_tuple_words": local,
               "normalized_rule": "30 xor 5 = NAND(37 xor 5, 55 xor 5) when (5,22,10) is 010 or 101",
               "stages": [initial,final], "surviving_open_support_transitions": [[a,b,n] for (a,b),n in sorted(changes.items())],
               "producer_comparison": compare_report(local, ((initial,previous_open),(final,later_open)))}
    atomic_record(HERE / "companion_reading.json", receipt)
    print(json.dumps({"stages":[{k:v for k,v in row.items() if k not in ("open_rows", "example_exact_states")} for row in receipt["stages"]],
                      "surviving_open_support_transitions":receipt["surviving_open_support_transitions"]},indent=2))


if __name__ == "__main__":
    run()
