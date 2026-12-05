"""Explain the selected birth from its historical values and the freedoms left afterward."""

from hashlib import sha256
from itertools import combinations, product
import gzip
import json
from pathlib import Path

from pysat.solvers import Glucose4

from projection_ports import clauses, model_state, pins


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name
SELECTION_SHA = "9e10100db2a59bbd43604bfb5d62418d8ce4faa717e70b937a2c400b9c5eca1e"
HOLDER = 126
ORIGINALS = tuple(range(27))


def load_pinned(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"File changed: {path.name}")
    return json.loads(raw)


def remaining_solo_pairs(laws, projection):
    """Check each open input by holding every other value fixed in a pair of states."""
    raw = gzip.decompress((OUT / "projection/word_masks.json.gz").read_bytes())
    if sha256(raw).hexdigest() != projection["word_masks_sha256_uncompressed"]:
        raise ValueError("The ledger of original words has changed")
    rows = json.loads(raw)
    width = 1 + max(map(max, laws))
    masks = [sum(1 << n for n in law) for law in laws]
    states = {}
    with Glucose4(bootstrap_with=clauses(laws)) as solver:
        for law in laws:
            if HOLDER in law:
                a, b = [n + 1 for n in law if n != HOLDER]
                solver.add_clause([a, b])
                solver.add_clause([-a, -b])
        for word, _, post_mask in rows:
            if post_mask != 3:
                continue
            fixed_input = [n + 1 if (word >> n) & 1 else -n - 1 for n in ORIGINALS]
            if not solver.solve(assumptions=[*fixed_input, -HOLDER - 1]):
                states[hex(word)] = None
                continue
            zero = model_state(solver, width)
            one = zero ^ (1 << HOLDER)
            if ((zero >> HOLDER) & 1 or zero & ((1 << len(ORIGINALS)) - 1) != word
                    or any(state & mask in (0, mask) for state in (zero, one) for mask in masks)):
                raise ValueError("The recorded solo pair failed a full knot or its original input")
            states[hex(word)] = hex(zero)
    return {"open_inputs": len(states), "inputs_with_a_solo_pair": sum(x is not None for x in states.values()),
            "witness_encoding": "State with 126 zero. Its partner differs only at bit 126.",
            "witness_per_open_input": states}


def read():
    sel = load_pinned(OUT / "search/selection.json", SELECTION_SHA)
    h = load_pinned(ROOT / sel["source"], sel["source_sha256"])
    target_rows = sel["fixed_original_input_checks"]
    ports = sel["knot"]
    named = set(ports) | {HOLDER}
    born = {n: 0 for law in h["base"] for n in law}
    first_sponsor = {}
    for step, law in [(0, law) for law in h["base"]] + list(enumerate(h["births"], 1)):
        for name in law:
            born.setdefault(name, step)
        for a, b in combinations(ports, 2):
            if a in law and b in law:
                first_sponsor.setdefault((a, b), (step, law))
    start = max(born[n] for n in named)
    end = len(h["births"])
    panels = {}
    transitions = []
    earliest_no_mixed_on_lost_sign = {}
    raw_words = ["".join(bits) for bits in product("01", repeat=3)]
    with Glucose4(bootstrap_with=clauses(h["base"] + h["births"][:start])) as solver:
        for birth in range(start, end + 1):
            if birth > start:
                for clause in clauses([h["births"][birth - 1]]):
                    solver.add_clause(clause)
            new_panels = {}
            for word, reference in target_rows.items():
                origin = int(word, 16)
                orig_pins = [n + 1 if (origin >> n) & 1 else -n - 1 for n in ORIGINALS]
                new_panels[word] = {}
                for bit in (0, 1):
                    key = str(bit)
                    remaining = panels[word][key] if panels else raw_words
                    fixed = [*orig_pins, HOLDER + 1 if bit else -HOLDER - 1]
                    words = [v for v in remaining if solver.solve(assumptions=[*fixed, *pins(ports, v)])]
                    if not words:
                        raise ValueError("A signed original input disappeared before the observed endpoint")
                    new_panels[word][key] = words
                    if bit == reference["killed_126"] and all(v in ("000", "111") for v in words):
                        earliest_no_mixed_on_lost_sign.setdefault(word, birth)
            if new_panels != panels:
                transitions.append({"birth": birth, "actual_knot": h["births"][birth - 1],
                                    "conditional_tables": new_panels})
                panels = new_panels
    for word, reference in target_rows.items():
        for bit, r in reference["by_sign"].items():
            if set(panels[word][bit]) != set(r["before"]):
                raise ValueError("Historical endpoint differs from the sealed pre-offer table")
    original_birth = h["births"][start - 1]
    earlier_names = sorted(n for n in named | set(original_birth) if born[n] < start)
    earlier_panels = {}
    with Glucose4(bootstrap_with=clauses(h["base"] + h["births"][:start - 1])) as solver:
        for word in target_rows:
            original_pins = [n + 1 if (int(word, 16) >> n) & 1 else -n - 1 for n in ORIGINALS]
            earlier_panels[word] = ["".join(bits) for bits in product("01", repeat=len(earlier_names))
                                    if solver.solve(assumptions=[*original_pins, *pins(earlier_names, bits)])]
    projection = load_pinned(OUT / "projection/summary.json",
                             "c2c4a01f74de9ff6b31d00a8029acffe7d7deeb6466ad74db77d25242b2d5b46")
    if projection["offer"] != ports:
        raise ValueError("The original-input ledger is for a different offer")
    return {"scope": "Read the selected names on the actual prefixes. Check solo changes after the one selected offer.",
            "source_history_sha256": sel["source_sha256"], "selection_sha256": SELECTION_SHA,
            "ports": ports, "birth_of_each_name": {str(n): born[n] for n in sorted(named)},
            "first_actual_knots_sponsoring_offer": [{"pair": p, "birth": a, "actual_knot": law}
                                                    for p, (a, law) in sorted(first_sponsor.items())],
            "first_stage_with_all_names": start, "last_stage": end, "checked_prefixes": end - start + 1,
            "immediately_before_last_name_arrived": {"birth": start - 1, "old_names": earlier_names,
                                                      "conditional_words": earlier_panels},
            "all_conditional_table_changes": transitions,
            "earliest_all_equal_on_lost_sign_while_all_names_present": earliest_no_mixed_on_lost_sign,
            "remaining_freedom": remaining_solo_pairs(h["base"] + h["births"] + [ports], projection)}


if __name__ == "__main__":
    result = read()
    (OUT / "history_of_offer.json").write_text(json.dumps(result, indent=2) + "\n")
    for event in result["all_conditional_table_changes"]:
        print(event["birth"], event["actual_knot"], event["conditional_tables"]["0xaffd"])
