"""Verify the group 5, birth 56 worked example from the sealed records."""

import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parents[3]
SEAL = "205ebdbc6c475c4e595f9eeefed7f463042c886f"
TICKET = "PROSPECTIVE-LOWER-REUSE-20261205-001"
ARCHIVE = Path("artifacts") / TICKET / f"{TICKET}-E001_fresh_growth"
ORIGINALS = tuple(range(27))
Q = (3, 16, 23, 26)
TARGET = (3, 16, 42, 26)
MISSING_Q = ("0110", "1001")
MISSING_TARGET = ("0100", "1011")
SURVIVOR_PRE = 0x125A80565D7
REMOVED_PRE = 0x3BB5823E683


def read(path):
    raw = subprocess.check_output(["git", "show", f"{SEAL}:{ARCHIVE / path}"], cwd=ROOT)
    body = gzip.decompress(raw) if path.endswith(".gz") else raw
    return json.loads(body), sha256(raw).hexdigest()


def pins(names, word):
    return [(name + 1) if bit == "1" else -(name + 1) for name, bit in zip(names, word, strict=True)]


def word(state, names):
    return "".join(str((state >> name) & 1) for name in names)


def clauses(stage):
    return [[sign * (name + 1) for name in knot] for knot in stage for sign in (1, -1)]


def table(formula, names):
    allowed = []
    with Minisat22(bootstrap_with=formula) as solver:
        for letters in product("01", repeat=len(names)):
            values = "".join(letters)
            if solver.solve(assumptions=pins(names, values)):
                allowed.append(values)
    return allowed


def miniature(knots, names, *, forbid_q=False):
    rows = set()
    universe = set(names).union(*knots)
    if forbid_q:
        universe.update(Q)
    ordered_names = sorted(universe)
    for letters in product((0, 1), repeat=len(universe)):
        state = sum(letter << v for v, letter in zip(ordered_names, letters, strict=True))
        if forbid_q and word(state, Q) in MISSING_Q:
            continue
        if all(word(state, knot) not in ("000", "111") for knot in knots):
            rows.add(word(state, names))
    return sorted(rows)


def supports(pre, post, target_word):
    # Evaluate the post clauses at the same state with just physical 42 flipped.
    flipped_post = [[-lit if abs(lit) == 43 else lit for lit in clause] for clause in post]
    target_pins = pins(TARGET, target_word)
    counts = {"before": 0, "survives": 0, "survives_by_flipping_only_42": 0}
    with (Minisat22(bootstrap_with=pre) as prior, Minisat22(bootstrap_with=post) as later,
          Minisat22(bootstrap_with=pre + flipped_post) as only_42):
        while prior.solve(assumptions=target_pins):
            original = [lit for lit in prior.get_model() if abs(lit) <= 27]
            assert len(original) == 27
            counts["before"] += 1
            counts["survives"] += later.solve(assumptions=original)
            counts["survives_by_flipping_only_42"] += only_42.solve(assumptions=original + target_pins)
            prior.add_clause([-lit for lit in original])
    return counts


def check_example(pre, post, full, survives):
    original = word(full, ORIGINALS)
    assert word(full, TARGET) == MISSING_TARGET[0]
    post_state = full ^ (1 << 42) if survives else None
    with Minisat22(bootstrap_with=pre) as prior, Minisat22(bootstrap_with=post) as later:
        assert prior.solve(assumptions=pins(range(43), word(full, range(43))))
        assert not later.solve(assumptions=pins(ORIGINALS, original) + [-(42 + 1)])
        assert later.solve(assumptions=pins(ORIGINALS, original)) == survives
        if survives:
            assert word(post_state, TARGET) == "0110"
            assert later.solve(assumptions=pins(range(43), word(post_state, range(43))))
    return {
        "complete_original_word_in_order_0_through_26": original,
        "before_full_state_hex": hex(full),
        "after_full_state_hex": hex(post_state) if survives else None,
        "values_before": {name: (full >> name) & 1 for name in (3, 4, 7, 12, 16, 23, 26, 35, 42)},
    }


def verify():
    readings, readings_sha = read("later-readings/group-5.json.gz")
    growth, growth_sha = read("later/group-5.json")
    at_56 = next(row for row in readings["readings"] if row["birth"] == 56)
    candidate = next(row for row in at_56["candidates"]
                     if tuple(row["axes"]) == TARGET and tuple(row["lost_by_bin"]) == MISSING_TARGET)
    paid = next(row for row in readings["private_receipts"]["uses"]
                if row["birth"] == 56 and tuple(row["axes"]) == TARGET)
    base = tuple(map(tuple, candidate["base"]))
    births = tuple(map(tuple, candidate["births"]))
    assert len(base) == 32 and len(births) == 56 and growth["births"][:56] == candidate["births"]
    assert candidate["source_birth"] == 1 and candidate["starting_index"] == 18
    assert candidate["exact_16_to_14"] and candidate["offer_contains_holder"] and paid["passes"]
    source, removed, final = births[0], base[18], births[55]
    assert source == (13, 16, 23) and removed == (3, 13, 26) and final == (3, 23, 42)
    assert births[39] == (4, 12, 35) and births[54] == (7, 35, 42)
    prior = base + births[:-1]
    assert set().union(*prior) == set(range(43))
    assert [knot for knot in prior if 42 in knot] == [births[54]]
    before, after = clauses(prior), clauses(base + births)
    actual_source = table(clauses(base + (source,)), Q)
    actual_before, actual_after = table(before, TARGET), table(after, TARGET)
    assert len(table(clauses(base), Q)) == 16 and len(actual_source) == 14
    assert all(w not in actual_source for w in MISSING_Q)
    assert len(actual_before) == 16 and len(actual_after) == 14
    assert miniature((removed, source), Q) == actual_source
    assert miniature((final,), TARGET, forbid_q=True) == actual_after
    assert [w for w in actual_before if w not in actual_after] == list(MISSING_TARGET)
    q_blocks = [[-lit for lit in pins(Q, forbidden)] for forbidden in MISSING_Q]
    cut_checks = {}
    for label, index in (("omit_M", len(base)), ("omit_starting", 18)):
        roster = base + births
        cut_formula = clauses(roster[:index] + roster[index + 1:])
        restored = set(table(cut_formula, TARGET)) & set(MISSING_TARGET)
        bypass = set(table(cut_formula + q_blocks, TARGET)) & set(MISSING_TARGET)
        assert restored == set(MISSING_TARGET) and not bypass
        cut_checks[label] = {"restored": sorted(restored), "still_possible_with_Q_reimposed": sorted(bypass)}
    census = {w: supports(before, after, w) for w in MISSING_TARGET}
    for values in census.values():
        assert values == {"before": 326, "survives": 282, "survives_by_flipping_only_42": 282}
    pairs = {event["birth"]: event for event in growth["accepted_events"] if event["birth"] in (1, 56)}
    assert pairs[1]["held_pair"] == [13, 23] and pairs[56]["held_pair"] == paid["common_payer"] == [3, 23]
    assert paid["drawn_payer_worked"] and pairs[1]["payer_roster_indices"] == pairs[56]["payer_roster_indices"] == [21]
    assert base[21] == (3, 13, 23)
    return {
        "seal": SEAL, "readings_sha256": readings_sha, "growth_sha256": growth_sha,
        "source_axes": Q, "source_forbidden": MISSING_Q, "later_axes": TARGET,
        "later_before": actual_before, "later_after": actual_after, "later_forbidden": MISSING_TARGET,
        "both_cuts": cut_checks, "original_input_counts": census,
        "surviving_positive_sign_example": check_example(before, after, SURVIVOR_PRE, True),
        "removed_positive_sign_example": check_example(before, after, REMOVED_PRE, False),
        "payment": {"drawn_at_birth_1": pairs[1]["held_pair"], "drawn_at_birth_56": pairs[56]["held_pair"],
                    "common_at_birth_56": paid["common_payer"], "previously_written_knot": base[21]},
    }


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
