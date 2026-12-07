"""Independently rebuild the registered offer prefixes and check their signed lower obstructions."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path

from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
D = RESEARCH / "ROUGH-JOINS-AND-CLOSINGS-20261206-001D/native"
TAPES = RESEARCH / "ROUGH-WEAVE-20261206-001A/samples"
DIRECT = "contained_original_knot"
HIDDEN = "opposite_demands_on_hidden_original"


def read(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def mask(names):
    return sum(1 << n for n in set(names))


def role(row, base):
    proof = row["proof"]
    axes = mask(v for v, _ in proof["signed_original_pins"])
    indices = [feed["lower_index"] for parent in proof["parents"] for part in parent["first_joins"] for feed in part["feeds"]]
    assert len(set(indices)) == len(indices) == 8
    assert all(0 <= i < len(base) for i in indices)
    assert set(indices) == {r["lower_index"] for r in proof["cut_originals_hex"]}
    return tuple(proof["physical_variant_indices"]), axes, mask(indices)


def check_projection(item, base, solver):
    axes = item["axes"]
    assert axes == sorted(set(axes))
    measured = set(axes)
    pins = dict(item["forbidden_pins"])
    assert len(pins) == len(item["forbidden_pins"]) and set(pins) <= measured
    word = dict(zip(axes, map(int, item["full_missing_word"]), strict=True))
    assert all(word[v] == bit for v, bit in pins.items())
    rows = [set(base[i]) for i in item["lower_indices"]]
    direct = any(set(t) <= measured for t in base)
    if direct:
        assert len(rows) == 1 and rows[0] == set(pins) and len(set(pins.values())) == 1
        cause = DIRECT
    else:
        assert len(rows) == 2
        hidden, = rows[0] & rows[1]
        assert hidden == item["hidden_original"] and hidden not in measured
        sides = [r - {hidden} for r in rows]
        assert sides[0] | sides[1] == set(pins)
        demands = [{1 - pins[v] for v in side} for side in sides]
        assert all(len(d) == 1 for d in demands) and demands[0].isdisjoint(demands[1])
        cause = HIDDEN
    assert item["status"] == "missing" and item["cause"] == cause
    for assignment in (pins, word):
        lits = [(1 if bit else -1) * (v + 1) for v, bit in assignment.items()]
        assert not solver.solve(assumptions=lits)
        assert not solver.solve(assumptions=[-v for v in lits])
    return mask(axes), cause


def check(tape_id):
    tapes_index = json.loads((TAPES / "index.json").read_bytes())
    tape_path = TAPES / f"seed_{tape_id:02d}.json.gz"
    bank_path = D / f"bank_{tape_id:02d}.json.gz"
    pairs_path = D / f"pairs_{tape_id:02d}.json.gz"
    assert digest(tape_path) == tapes_index[tape_id]["compressed_sha256"]
    tape = read(tape_path)["knots"]
    first = 1 + next(i for i, t in enumerate(tape) if 79 in t)
    base = tape[:first]
    assert set().union(*map(set, base)) == set(range(80))
    bank = read(bank_path)
    pairs = read(pairs_path)
    assert bank["base"] == base and bank["tape"] == pairs["tape"] == tape_id
    assert bank["base_sha256"] == pairs["base_sha256"] == sha256(json.dumps(base, separators=(",", ":")).encode()).hexdigest()
    assert not pairs["provisional_extra_anchors"] and pairs["old_diagnostic_undecided"] == []
    old = [role(r, base) for r in bank.pop("old_roles")]
    new = [role(r, base) for r in bank.pop("new_roles")]
    assert old == sorted(old) and new == sorted(new)
    del bank, tape
    paid = set(map(tuple, pairs["old_known_paid"]))
    pool = [("paid_old_new", [r for r in old if r[0] in paid], new, False),
            ("other_old_new", [r for r in old if r[0] not in paid], new, False),
            ("new_new", new, new, True)]
    certs = pairs["projection_results"]
    clauses = [[s * (v + 1) for v in t] for s in (1, -1) for t in base]
    with Cadical195(bootstrap_with=clauses) as solver:
        checked = [check_projection(p, base, solver) for p in certs]
    assert len(set(q[0] for q in checked)) == len(checked)
    eligible_rows = pairs["eligible_rows"]
    histogram = Counter()
    offered = qualified = 0
    used = set()
    for label, lefts, rights, triangular in pool:
        for i, (left_key, left_axes, left_cuts) in enumerate(lefts):
            start = i + 1 if triangular else 0
            stop = min(len(rights), start + 2_564_790 - offered)
            for j in range(start, stop):
                offered += 1
                right_key, right_axes, right_cuts = rights[j]
                common = left_axes & right_axes
                if common.bit_count() != 1 or left_cuts & right_cuts:
                    continue
                row = eligible_rows[qualified]
                rank, kind, a, b, shared, index = row[:6]
                assert (rank, kind, tuple(a), tuple(b), 1 << shared) == (offered, label, left_key, right_key, common)
                measured, cause = checked[index]
                assert left_axes | right_axes == measured
                histogram[cause] += 1
                used.add(index)
                qualified += 1
                if qualified == 53_529:
                    break
            if offered == 2_564_790 or qualified == 53_529:
                break
        if offered == 2_564_790 or qualified == 53_529:
            break
    assert used == set(range(len(checked)))
    assert qualified == len(eligible_rows) == pairs["registered_eligible_reached"]
    assert offered == pairs["registered_offers_reached"] and not pairs["whole_original_survivors_or_unresolved"]
    examples = {k: certs[next(i for i, (_, c) in enumerate(checked) if c == k)] for k in histogram}
    return {"tape": tape_id, "lower_knots": first, "originals": 80, "tape_sha256": digest(tape_path),
            "role_bank_sha256": digest(bank_path), "pair_receipt_sha256": digest(pairs_path),
            "offers_independently_regenerated": offered, "eligible_physical_pairs": qualified,
            "distinct_measured_sets": len(checked), "literal_solver_checks": 4 * len(checked),
            "contained": histogram[DIRECT], "opposite_hidden": histogram[HIDDEN], "all_words_live": 0,
            "first_verified_example_by_cause": examples}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tape", type=int, action="append")
    args = parser.parse_args()
    print(json.dumps([check(i) for i in (args.tape or range(4))], indent=2))
