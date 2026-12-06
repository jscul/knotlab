"""Replay just the two named older multi-pair native precedents."""

from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from subprocess import check_output
from time import process_time

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
J_PATH = Path("artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json")
J_SEAL = "da460c2d9ee8286ef9a3f38826939674cb9eb4f8"
J_SHA = "95fa2e4840e10afc76158d7cd9f88467a3fe30242bfdb20663b45adb3fa0193b"
FOUR_PATH = Path("research/COMPOSE-GROWN-JOINS-20261206-001P/two_names/boundaries.json")
FOUR_SEAL = "47bc42a4c3"
BITS = (0, 1)


def sealed(ref, path):
    return check_output(["git", "show", f"{ref}:{path}"], cwd=ROOT)


def codes(width):
    return tuple("".join(map(str, w)) for w in product(BITS, repeat=width))


def projection(words, keep):
    return {"".join(w[i] for i in keep) for w in words}


def complement(word):
    return word.translate(str.maketrans("01", "10"))


def describe(words, width):
    assert set(words) == {complement(w) for w in words}
    absent = sorted(set(codes(width))-set(words))
    codes_without = [len(projection(words, keep)) for keep in combinations(range(width), width-1)]
    pair_dists = sorted({min(sum(a != b for a, b in zip(w, v)), sum(a == b for a, b in zip(w, v)))
                         for w, v in combinations([w for w in absent if w < complement(w)], 2)})
    return {"allowed": len(words), "missing_pairs": [(w, complement(w)) for w in absent if w < complement(w)],
            "proper_projection_sizes": codes_without, "disagreements_between_pairs_up_to_complement": pair_dists}


def small():
    old_bytes = sealed(FOUR_SEAL, FOUR_PATH)
    old = json.loads(old_bytes)["native_already_restricted"]
    rows = ("acx", "adx", "bcx", "bdx")
    payers = ("ax", "cx", "bx")
    states_by_birth = []
    for i in range(1, 5):
        stage = rows[:i]
        if i > 1:
            assert set(payers[i-2]) < set(stage[-1]) and any(set(payers[i-2]) <= set(r) for r in rows[:i-1])
        active = tuple(sorted(set("".join(stage))))
        emitted = [dict(zip(active, vals)) for vals in product(BITS, repeat=len(active))
                   if all(len({vals[active.index(v)] for v in r}) == 2 for r in stage)]
        for triple in combinations(active, 3):
            actual = {"".join(str(model[v]) for v in triple) for model in emitted}
            assert actual == set(codes(3))-({"000", "111"} if "".join(triple) in stage else set())
        assert len(emitted) == old["stage_gates"][i-1]["allowed_states"]
        states_by_birth.append(emitted)
    now = [{"".join(str(model[v]) for v in "abcd") for model in models} for models in states_by_birth[-2:]]
    assert now == [set(old["before"]), set(old["after"])]
    before, after = [describe(words, 4) for words in now]
    assert before["allowed"] == 14 and after["allowed"] == 12 and after["proper_projection_sizes"] == [8]*4
    return {"receipt": str(FOUR_PATH), "receipt_git": FOUR_SEAL, "receipt_sha256": sha256(old_bytes).hexdigest(),
            "ordered_writes": rows, "actual_paid_pairs": payers, "measured": "abcd", "before": before, "after": after}


def exact_cnf(rows):
    return [[s*(v+1) for v in row] for row in rows for s in (1, -1)]


def assumps(axes, word):
    return [(2*int(bit)-1)*(name+1) for name, bit in zip(axes, word, strict=True)]


def j_history():
    raw = sealed(J_SEAL, J_PATH)
    assert sha256(raw).hexdigest() == J_SHA and raw == (ROOT / J_PATH).read_bytes()
    source = json.loads(raw)
    assert source["settings"] == ["2", "P6", "0", "pair", "s", "k0", "20"]
    chosen = source["attempts"][0]
    assert chosen["qualified"] and chosen["record"]["finished"]
    rows = tuple(tuple(row) for row in chosen["record"]["knots list"])
    assert len(rows) == len(set(rows)) == 59 and rows[54] == (6, 17, 20)
    units = chosen["record"]["units"]
    assert [r["knots"] for r in units] == [20, 16, 23] and all(r["done"] for r in units)
    axes = (0, 2, 6, 12, 13, 15, 20, 22)
    assert set(axes) <= {v for r in rows[:54] for v in r}
    answers, timestamp, count = {}, process_time(), 0
    payer_free, payers_for_55 = [], []
    prior_pairs = set()
    for i, row in enumerate(rows, 1):
        old_payers = set(combinations(row, 2)) & prior_pairs
        if i > 1 and not old_payers:
            payer_free.append(i)
        if i == 55:
            payers_for_55 = sorted(old_payers)
        prior_pairs.update(combinations(row, 2))
        stage = set(rows[:i])
        names = sorted({n for r in stage for n in r})
        with Minisat22(bootstrap_with=exact_cnf(stage)) as board:
            for triple in combinations(names, 3):
                words = ("001", "010", "011") if triple in stage else ("000", "001", "010", "011")
                assert all(board.solve(assumptions=assumps(triple, w)) for w in words)
                count += 1
            if i in (54, 55, 59):
                answers[i] = {w for w in codes(8) if board.solve(assumptions=assumps(axes, w))}
    before, after, checkpoint = (describe(answers[i], 8) for i in (54, 55, 59))
    assert [x["allowed"] for x in (before, after, checkpoint)] == [252, 248, 248]
    assert answers[55] == answers[59]
    assert after["proper_projection_sizes"] == [128]*8
    assert answers[54]-answers[55] == {"01001001", "10110110", "01010001", "10101110"}
    return {"receipt": str(J_PATH), "receipt_git": J_SEAL, "receipt_sha256": J_SHA, "settings": source["settings"],
            "seed": source["seed"], "successful_unit_lengths": [r["knots"] for r in units],
            "measured": axes, "write_55": rows[54], "held_pairs_available_for_write_55": payers_for_55,
            "postfounder_retained_writes_without_held_pair": payer_free, "direct_ternary_projection_checks_across_59_prefixes": count,
            "allowed_54": sorted(answers[54]), "allowed_55": sorted(answers[55]),
            "at_54": before, "at_55": after, "at_59": checkpoint, "cpu_seconds": round(process_time()-timestamp, 4)}


def main():
    output = {"four_distinctions": small(), "eight_distinctions": j_history()}
    (HERE / "replay.json").write_text(json.dumps(output, indent=2) + "\n")
    for label, row in output.items():
        print(label, row.get("after", row.get("at_55")))
    j = output["eight_distinctions"]
    print("J complete ternary prefix checks", j["direct_ternary_projection_checks_across_59_prefixes"], "CPU seconds", j["cpu_seconds"])


if __name__ == "__main__":
    main()
