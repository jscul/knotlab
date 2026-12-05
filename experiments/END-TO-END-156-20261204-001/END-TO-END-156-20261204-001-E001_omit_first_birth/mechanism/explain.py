"""Read the retained source laws and minimize the change between the two 446 states."""
from hashlib import sha256
from pathlib import Path
import sys

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195, Minicard

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / "mechanism"
OLD = next((ROOT / "experiments/SAME-INPUT-397-20261204-001").glob("*/mechanism"))
sys.path.insert(0, str(OLD))
from source import ALL_ORIGINAL, keep, pin, read, satisfies, val
sys.path.pop(0)
PAIR = next((ROOT / "experiments/LAST-HOLDER-CHANGE-20261204-001").glob("*-E001*/changes_words.py"))
sys.path.insert(0, str(PAIR.parent))
from changes_words import Case, Twins, law_clauses
sys.path.pop(0)

HISTORY = next((ROOT / "artifacts/FOLLOW-HOLDER-30-20261204-001").glob("*/stream/terminal.json"))
HISTORY_SHA = "a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350"
SELECTION = next((ROOT / "artifacts/CARRY-157-20261204-001").glob("*/replay/primary.json"))
SELECTION_SHA = "bb1677e51e5432fad510d57c95806804555677e04c63d1e9360eab7f8ef1c09b"
CASES = [(0x003e73f, 1), (0x7fc18c0, 0)]
PORTS = (21, 30, 55, 58, 75, 156, 157, 172)
FOUR = [30, 55, 156, 157]


def deduce(births, fixed, steps):
    values = fixed.copy()
    for birth, output in steps:
        a, b = [v for v in births[birth - 1] if v != output]
        assert values[a] == values[b] and output not in values
        values[output] = 1 - values[a]
    return values


def local_proof(births, word, t):
    s = 1 - t
    start = {j: (word >> j) & 1 for j in range(27)}
    # Both arms preserve these six earlier laws and their original inputs.
    steps_75 = [(33, 33), (35, 28), (63, 36), (160, 73), (175, 90), (234, 75)]
    fixed = deduce(births, start, steps_75)
    assert fixed[75] == t
    # Trying 58=t forces the forbidden all-t state in earlier birth 50.
    false_58 = deduce(births, {**start, 58: t}, [(107, 48), (67, 41), (89, 37)])
    bad = "".join(str(false_58[v]) for v in births[49])
    assert births[49] == (10, 37, 41) and bad == str(t) * 3
    fixed[58] = s
    actual = deduce(births, fixed, [(198, 55), (104, 30), (397, 157), (446, 156)])
    recovered = deduce(births, {**fixed, 156: t}, [(446, 157), (397, 30), (442, 172), (104, 55)])
    assert [n for n in sorted(actual.keys() & recovered.keys()) if actual[n] != recovered[n]] == FOUR
    assert all(recovered[v] == s for v in births[197])
    observed = [j for j in PORTS if j in actual]
    return {
        "both_arms_fix": {j: fixed[j] for j in (75, 58)},
        "assuming_opposite_58": {"58": t, "48": false_58[48], "41": false_58[41],
                                 "37": false_58[37], "forbidden_at_birth_50": bad},
        "intact_implications": {v: actual[v] for v in observed},
        "omit_198_with_regained_156_implications": {v: recovered[v] for v in PORTS},
        "unavoidable_differences": FOUR,
    }


def minimum(twins, word, t, intact, omitted, law_198, proof):
    # The shared two-copy implementation puts holder=0 on the left and 1 on
    # the right. Give just the intact arm the missing law in either orientation.
    sides = (twins.left, twins.right) if t else (twins.right, twins.left)
    formula = [*twins.cnf, *law_clauses([law_198], sides[0])]
    changed = list(twins.changed.values())
    fixed = pin(word)
    with Minicard(bootstrap_with=formula) as sat:
        sat.add_atmost(changed, 3)
        assert not sat.solve(assumptions=fixed)
    with Minicard(bootstrap_with=formula) as sat:
        sat.add_atmost(changed, 4)
        assert sat.solve(assumptions=fixed)
        model = set(sat.get_model())
    smaller = CardEnc.atmost(changed, bound=3, top_id=twins.last, encoding=EncType.seqcounter)
    with Cadical195(bootstrap_with=formula + smaller.clauses) as independent:
        assert not independent.solve(assumptions=fixed)
    a, b = (sum(1 << j for j, v in enumerate(side) if v in model) for side in sides)
    diff = [j for j in range(twins.case.width) if (a ^ b) >> j & 1]
    assert diff == [j for j, v in twins.changed.items() if v in model] == FOUR
    assert a & ALL_ORIGINAL == b & ALL_ORIGINAL == word
    assert satisfies(a, intact) and satisfies(b, omitted)
    assert [i for i, law in enumerate(intact[-446:], 1) if not satisfies(b, [law])] == [198]
    for raw, signs in ((a, proof["intact_implications"]), (b, proof["omit_198_with_regained_156_implications"])):
        assert all(((raw >> name) & 1) == sign for name, sign in signs.items())
    return {
        "intact_446_hex": hex(a), "without_only_198_hex": hex(b),
        "port_words_intact_recovered": [val(q, PORTS) for q in (a, b)],
        "exact_changed_names": diff, "minimum_grown_names": len(diff),
        "at_most_three": {"Minicard_native": "UNSAT", "Cadical195_sequential_counter": "UNSAT"},
        "at_most_four": "SAT", "recovered_state_violates_only_birth": 198,
    }


def main():
    assert sha256(SELECTION.read_bytes()).hexdigest() == SELECTION_SHA
    data = read(HISTORY, HISTORY_SHA)
    base, births = list(map(tuple, data["base"])), list(map(tuple, data["births"][:446]))
    assert len(base) == 33 and len(births) == 446
    required = {104: (5, 30, 55), 198: (11, 55, 58), 397: (21, 30, 157),
                442: (21, 157, 172), 446: (75, 156, 157)}
    assert all(births[i - 1] == k for i, k in required.items())
    actual = base + births
    omitted = base + births[:197] + births[198:]
    assert len(set(actual)) == len(actual) and set(actual) - set(omitted) == {required[198]}
    twins = Twins(Case(tuple(omitted), 27, 156, births[-1]), shared_variables=True)
    rows = []
    for word, t in CASES:
        proof = local_proof(births, word, t)
        rows.append({"original": f"0x{word:07x}", "regained_156": t, "local_proof": proof,
                     "closest_complete_pair": minimum(twins, word, t, actual, omitted, required[198], proof)})
    read_laws = (33, 35, 50, 63, 67, 89, 104, 107, 160, 175, 198, 234, 397, 442, 446)
    return {"history_sha256": HISTORY_SHA, "selection_sha256": SELECTION_SHA,
            "original_names": 27, "active_names": twins.case.width, "intact_laws": len(actual),
            "remaining_laws": len(omitted), "port_order": PORTS,
            "cited_births": {k: births[k - 1] for k in read_laws}, "rows": rows}


if __name__ == "__main__":
    keep(OUT / "explanation.json", main())
