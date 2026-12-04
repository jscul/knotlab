"""Verify the actual endpoint's ineligibility for a post-determination intervention."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name
SOURCE = OUT / "growth/history.json"
SOURCE_SHA = "ca9c0afe2b35a5863daa1f0e220ac8347dcfe18c4c1316b323d3573dcd4e49f5"


def checked_status():
    raw = SOURCE.read_bytes()
    assert sha256(raw).hexdigest() == SOURCE_SHA
    data = json.loads(raw)
    base, births = data["base"], data["births"]
    laws = base + births
    assert len(base) == 32 and len(births) == 875 and {v for k in base for v in k} == set(range(27))
    assert not any(126 in law for law in base)
    appearances = [(i, law) for i, law in enumerate(births, 1) if 126 in law]
    assert appearances == [(275, [3, 27, 126]), (313, [27, 28, 126])]

    states = [int(h, 16) for h in data["decisive_stages"]["875"]["states_hex"]]
    assert len(states) == 2 and states[0] ^ states[1] == 1 << 126
    assert all(len({(state >> v) & 1 for v in law}) == 2 for state in states for law in laws)
    original = states[0] & ((1 << 27) - 1)
    assert original == states[1] & ((1 << 27) - 1)
    assert data["determined_at"] is None and data["use"] is None

    # Bracket the role of 27 in the local rule. Two copies of the prefix at 274
    # share all originals and have opposite values of 27. Later laws can only restrict it.
    prior = base + births[:274]
    width = max(map(max, prior)) + 1
    right = {v: v if v < 27 else width + v for v in range(width)}
    twin = prior + [[right[v] for v in law] for law in prior]
    clauses = [[sign * (v + 1) for v in law] for law in twin for sign in (1, -1)]
    with Minisat22(bootstrap_with=clauses) as solver:
        assert not solver.solve(assumptions=[-28, right[27] + 1])

    local = {}
    for a, b, c in product((0, 1), repeat=3):
        allowed = [h for h in (0, 1) if len({a, b, h}) == 2 and len({b, c, h}) == 2]
        expected = [0, 1] if a == c == 1 - b else [1 - b]
        assert allowed == expected
        local[f"{a}{b}{c}"] = allowed
    return {"source": str(SOURCE.relative_to(ROOT)), "source_sha256": SOURCE_SHA,
            "holder": 126, "births_observed_after_introduction": 600, "terminal_birth": 875,
            "appearances": [{"birth": step, "knot": knot} for step, knot in appearances],
            "terminal_proof": {"all_laws_checked_per_state": len(laws), "states_hex": list(map(hex, states)),
                               "same_original_word_hex": hex(original), "only_differing_name": 126,
                               "certified_undetermined_prefixes_inclusive": [275, 875]},
            "reason": "The same two states satisfy every earlier prefix by restriction. Birth 313 used 126 while it was still undetermined.",
            "first_determination": None, "first_later_use_of_a_determined_holder": None,
            "status_of_both_support_orders_and_birth275_lineage_check": "untested",
            "orders": {order: {"support": None, "actual_lower_releases": None, "registered_private_lower_releases": None,
                               "full_copy_private_lower_releases": None} for order in ("ascending", "descending")},
            "removal_of_birth275": {"effect_on_determined_reading": None, "effect_on_eligible_binding": None},
            "local_rule": {"conditional_on_a_state_of_all_905_remaining_laws": True, "input_order": [3, 27, 28],
                           "allowed_126_by_input": local, "every_remaining_state_extends_with_126_opposite_27": True,
                           "a_second_value_iff": "3 and 28 both differ from 27",
                           "27_already_determined_at_274": True,
                           "consequence": "For every ambiguous full original word, some pair of states differs only on 126."}}


if __name__ == "__main__":
    report = checked_status()
    path = OUT / "controls/eligibility.json"
    path.parent.mkdir(exist_ok=True)
    if path.exists():
        assert json.loads(path.read_bytes()) == report
    else:
        with path.open("x") as file:
            json.dump(report, file, indent=2)
            file.write("\n")
    print(path)
