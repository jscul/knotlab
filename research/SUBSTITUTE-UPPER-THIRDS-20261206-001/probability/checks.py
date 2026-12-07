"""Small deterministic whole-ternary checks and the actual prepared-payer receipt."""

import hashlib
import itertools
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MODULE = ROOT / (
    "artifacts/FIFTH-JOIN-TAIL-20261206-001C/"
    "FIFTH-JOIN-TAIL-20261206-001C-E001_native_modules/module.json"
)


def word(bits, names):
    return tuple((bits >> v) & 1 for v in names)


def mixed(bits, row):
    return len(set(word(bits, row))) > 1


def allowed(n, rows):
    return [v for v in range(1 << n) if all(mixed(v, r) for r in rows)]


def faithful(n, rows, states):
    written = {tuple(sorted(r)) for r in rows}
    return all(
        len({word(bits, row) for bits in states}) == (6 if row in written else 8)
        for row in itertools.combinations(range(n), 3)
    )


def held(rows):
    return {p for r in rows for p in itertools.combinations(sorted(r), 2)}


def prepared():
    doc = json.loads(MODULE.read_text())
    module = doc["source_module"]
    parent = module["physical_parent"]
    union = list(map(tuple, doc["local_control_union"]["union"]))
    pair = (35, 44)
    holders = [i for i, row in enumerate(module["base"]) if set(pair) <= set(row)]
    private = [
        {tuple(v for v in row if v != a) for row in union if a in row and b not in row}
        for a, b in (pair, pair[::-1])
    ]
    extra = [row for row in union if max(row) >= 47]
    assert holders == [51] and not set(holders).intersection(parent["cuts"])
    assert not private[0].intersection(private[1])
    assert not any(set(pair).intersection(row) for row in extra)
    assert parent["ancestors"] == [4, 8]
    assert parent["moves"][-2:] == [[[47, 49], 53, True], [[49, 53], 52, False]]
    return {
        "archive": str(MODULE.relative_to(ROOT)),
        "sha256": hashlib.sha256(MODULE.read_bytes()).hexdigest(),
        "source_names": 47,
        "preclosing_names": 54,
        "original_pair": pair,
        "held_at_original_zero_based_indices": holders,
        "original_cuts": parent["cuts"],
        "parent_births": parent["ancestors"],
        "final_two": parent["moves"][-2:],
        "whole_control_union_size": len(union),
        "upper_rows_in_union": len(extra),
        "upper_rows_touching_pair_endpoints": 0,
        "common_private_pairs_in_union": 0,
    }


def small_book():
    base = [(0, 1, 2), (1, 2, 3), (2, 3, 4)]
    additions = [(0, 1, z) for z in range(5, 8)]
    rows = base + additions
    states = allowed(8, rows)
    removals = [allowed(8, base + [row for row in additions if row != omit]) for omit in additions]
    assert faithful(8, rows, states)
    payers = held(rows)
    arm_count = 0
    legal = 0
    max_returns = 0
    for triple in itertools.combinations(range(8), 3):
        n_pay = len(set(itertools.combinations(triple, 2)).intersection(payers))
        if not n_pay or triple in rows:
            continue
        after = [bits for bits in states if mixed(bits, triple)]
        if not faithful(8, rows + [triple], after):
            continue
        legal += 1
        arm_count += n_pay
        for original in {bits & 31 for bits in states}:
            before_values = {word(bits, triple) for bits in states if bits & 31 == original}
            if not any(len(set(w)) == 1 for w in before_values):
                continue
            restored_count = sum(
                any(bits & 31 == original and mixed(bits, triple)
                    and word(bits, triple) not in before_values for bits in arm)
                for arm in removals
            )
            max_returns = max(max_returns, restored_count)
    assert max_returns <= 1
    example = (0, 5, 6)
    after = [bits for bits in states if mixed(bits, example)]
    assert faithful(8, rows + [example], after)
    original = next(bits & 31 for bits in states if word(bits, (0, 1)) == (0, 1))
    pair_counts = [len({word(bits, (5, 6)) for bits in pool if bits & 31 == original})
                   for pool in (states, after)]
    assert pair_counts == [4, 3]
    return {
        "original": base,
        "additions": additions,
        "accepted_distinct_old_rows": legal,
        "distinct_accepted_payer_third_spellings": arm_count,
        "max_individual_book_erasures_producing_new_nonviolating_closing_values_on_one_original": max_returns,
        "paid_four_to_three_alone_would_be_insufficient": {
            "actual_admitted_old": example, "original": word(original, range(5)),
            "grown_pair_before_after": pair_counts,
        },
    }


def companion():
    base = [(0, 1, 2), (1, 2, 3), (2, 3, 4)]
    stage = base + [(3, 4, y) for y in (5, 6, 7)] + [(0, 1, 8), (1, 8, 9), (8, 9, 10)]
    candidates = [y for y in range(5, 8) if (y, 8) not in held(stage)]
    states = allowed(11, stage)
    assert faithful(11, stage, states)
    for y in candidates:
        candidate = (y, 9, 10)
        assert faithful(11, stage + [candidate], [v for v in states if mixed(v, candidate)])
    assert candidates == [5, 6, 7]
    return {"before": stage, "payer": [9, 10], "all_tested_grown_old_thirds_passed": candidates}


if __name__ == "__main__":
    output = {"prepared_47": prepared(), "small_book": small_book(), "multi_third_companion": companion()}
    (HERE / "checks.json").write_text(json.dumps(output, indent=2) + "\n")
