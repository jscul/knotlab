"""In the already generated sample, can the first fresh distinction change alone?

Exploratory after the primary census. This does not rerun or select histories.
A flip with every other name fixed obeys both signs of the holder exactly when
the other two values in every written knot containing it are opposite.
"""

from hashlib import sha256
from itertools import combinations
import json
from time import perf_counter

from pysat.solvers import Minisat22

from first_holder import DATA, HERE, ROOT, read_history


def single_flip(laws, holder):
    clauses = []
    incident = []
    for law in laws:
        lits = [v + 1 for v in law]
        clauses.extend((lits, [-v for v in lits]))
        if holder in law:
            other = [v for v in law if v != holder]
            incident.append(other)
            pair = [v + 1 for v in other]
            clauses.extend((pair, [-v for v in pair]))
    with Minisat22(bootstrap_with=clauses) as solver:
        if not solver.solve(assumptions=[-holder - 1]):
            return {"incident_pairs": incident, "single_flip_exists": False}
        zero = sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0)
    one = zero ^ (1 << holder)
    if not all(any(((mask >> a) ^ (mask >> b)) & 1 for a, b in combinations(law, 2))
               for mask in (zero, one) for law in laws):
        raise ValueError("returned single flip violates a law")
    return {"incident_pairs": incident, "single_flip_exists": True,
            "states": [hex(zero), hex(one)]}


def main():
    ledger_path = DATA / "growth/eligibility.json"
    ledger = json.loads(ledger_path.read_bytes())
    if len(ledger["histories"]) != 100:
        raise ValueError("expected all sealed histories")
    # Calibrate both possibilities using the earlier fixed controlled holder,
    # whose first and only occurrence at birth 9 and later reading are archived.
    old = "FOUR-FROM-A-GROWN-LAYER-20261204-001"
    source = ROOT / "artifacts" / old / (old + "-E001_independent_start") / "growth/selection.json"
    known = json.loads(source.read_bytes())
    control = {str(stage): single_flip(known["base"] + known["births"][:stage], known["holder"])
               for stage in (9, 378)}
    if not control["9"]["single_flip_exists"] or control["378"]["single_flip_exists"]:
        raise ValueError("the earlier controls failed")
    started = perf_counter()
    rows = []
    for relative, file_hash in sorted(ledger["histories"].items()):
        history, births = read_history(ROOT / relative, file_hash)
        if not any(27 in k for k in births):
            raise ValueError("the first fresh distinction is missing")
        result = single_flip(ledger["base"] + births, 27)
        rows.append({"case": history["case"], "holder": 27, **result})
    early_path = HERE / "early_reuse.json"
    early = json.loads(early_path.read_bytes())
    if early["winner"] != "h0000":
        raise ValueError("unexpected early-reuse example")
    key, file_hash = next(iter(sorted(ledger["histories"].items())))
    _, births = read_history(ROOT / key, file_hash)
    matching_laws = ledger["base"] + births[:14]
    if births[14] != [1,9,27]:
        raise ValueError("the next join in the recorded history differs")
    example = single_flip(matching_laws, 27)
    if not example["single_flip_exists"] or len(example["incident_pairs"]) != 1:
        raise ValueError("the first-reuse control failed")
    out = {"scope": "Post-census diagnostic on all 100 first fresh holders at birth 600 and one separately selected raw reuse. A failed single flip only excludes a change with every other distinction held fixed.",
           "ledger_sha256": sha256(ledger_path.read_bytes()).hexdigest(),
           "early_reuse_sha256": sha256(early_path.read_bytes()).hexdigest(),
           "first_holders": len(rows), "flippable_alone": sum(r["single_flip_exists"] for r in rows),
           "ambiguity_requires_another_fresh_name": sum(not r["single_flip_exists"] for r in rows),
           "calibration": control, "before_h0000_birth15": example, "rows": rows}
    (HERE / "first_holder_flips.json").write_text(json.dumps(out, indent=2) + "\n")
    print(out["flippable_alone"], out["ambiguity_requires_another_fresh_name"], round(perf_counter() - started, 3))


if __name__ == "__main__":
    main()
