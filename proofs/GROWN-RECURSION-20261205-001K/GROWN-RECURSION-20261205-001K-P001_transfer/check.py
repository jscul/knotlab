"""Check the small Boolean controls and reconstruct the exact archived transfer witnesses."""

import gzip
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
from subprocess import check_output
import sys

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
H = "GROWN-RECURSION-20261205-001H"
I = "GROWN-RECURSION-20261205-001I"
E = "GROWN-RECURSION-20261205-001E"
H_PATH = f"research/{H}/calibration/fork.json.gz"
I_PATH = f"artifacts/{I}/{I}-E001_next_grown/census.json.gz"
E_PATH = f"research/{E}/calibration/logic.json"
ARCHIVES = {
    H_PATH: ("ec3aea5c0ea58d8fd3afae83da7ff7229ae88aa0", "dcbb60d4a406c02716cd5ddbe6787e794d9a1346280d7b72401cc38c6ab2c5a7"),
    I_PATH: ("f65c305929f2dd6817129c06769202d6f6cff8ac", "2d386077d7f8b74acdaf6acd31e20198f6d6f8c4498f3c9856ea2c341f6a7d0c"),
    E_PATH: ("4605b02a6563c327ec794da38647d3f912d1f107", "d178661c6b2c0a81dcf838708d6fae97796a939be3052f041309db41d122d6a2"),
}
INDEPENDENT_PATH = "research/GROWN-RECURSION-20261205-001K/independent/receipt.json"
INDEPENDENT_SHA = "5a0b5a826b32df000d7c25ff3fbd2844c6bee71faba1dfcacbd74dde6eb2d220"
OLD = (45, 47, 44, 46)
NEW = (45, 48, 44, 46)
ROLES = ("omit_64", "omit_second", "omit_mark", "bare_K", "omit_D", "omit_J")
ORIGINAL = (1 << 27) - 1
OLD_MASK = (1 << 48) - 1


def archived(path):
    commit, digest = ARCHIVES[path]
    raw = check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)
    assert sha256(raw).hexdigest() == digest
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw)


def nae(*bits):
    return min(bits) != max(bits)


def bit(model, name):
    return (model >> name) & 1


def word(model, axes):
    return "".join(str(bit(model, n)) for n in axes)


def holds(model, laws):
    return all(nae(*(bit(model, n) for n in row)) for row in laws)


def pins(axes, values):
    return [i + 1 if b == "1" else -(i + 1) for i, b in zip(axes, values, strict=True)]


def solver(laws):
    return Minisat22(bootstrap_with=[pins(law, digit * 3) for law in laws for digit in "01"])


def finite_controls():
    shared, general = [], []
    for a, u, x, v in product((0, 1), repeat=4):
        hit = nae(a, u, v) and nae(x, u, v)
        assert hit == (u != v or (a != u and x != u))
        if v == x:
            assert hit == (u != x)
        shared.append((a, u, x, v, hit))
    for a, b, x, y in product((0, 1), repeat=4):
        exists = any(nae(a, b, v) and nae(x, y, v) for v in (0, 1))
        assert exists == (not (a == b and x == y and a != x))
        general.append((a, b, x, y, exists))

    old = [(x, y, z, u) for x, y, z, u in product((0, 1), repeat=4) if not x == y == z != u]
    projected = {}
    for lock_anchor in (False, True):
        pre, after = set(), set()
        for x, y, z, u in old:
            for a, v in product((0, 1), repeat=2):
                if (not lock_anchor or a == x) and nae(a, u, v):
                    pre.add((x, y, z, v))
                    if nae(x, u, v):
                        after.add((x, y, z, v))
        assert len(after) == 14
        assert len(pre) == (14 if lock_anchor else 16)
        projected["anchor_fixed_to_x" if lock_anchor else "anchor_free"] = [len(pre), len(after)]

    outside = [(t, 1 - t, t, 1 - t, 1 - t) for t in (0, 1)]  # x, v, b, y, w
    for x, v, b, y, w in outside:
        assert nae(b, v, w) and nae(x, v, w) and not nae(y, v, w)
        assert nae(1 - x, x, x) and nae(y, x, x)  # Replacing x by y breaks the fixed-value transfer identity.
    return {"shared_truth_table": shared, "general_elimination_table": general, "intro_projection_control": projected,
            "outside_partner_examples": outside}


def knot_verdict():
    env = {**os.environ, "PYTHONPATH": str(ROOT / "tools")}
    out = check_output([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "A B C V; ~A ~B ~C ~V",
                        "--loops", "A", "B", "C", "--contact", "V", "--json"], cwd=ROOT, env=env)
    data = json.loads(out)
    assert data["is_knot"] and len(data["allowed"]) == 14 and "0000" not in data["allowed"] and "1111" not in data["allowed"]
    return data


def witness_summary(fork, census):
    origin = fork["origin"]
    before = origin["stage"]
    cuts = {role: [law for i, law in enumerate(before) if i not in origin["cuts"][role]] for role in ROLES}
    for pair in ((4, 47), (26, 47)):
        assert any(set(pair) < set(law) for law in before)
        assert not any(set(pair) < set(law) for law in cuts["omit_64"])

    verified = []
    for donor in census["all_donors"]:
        intro = donor["introduction"]["offer"]["knot"]
        for witness in donor["witnesses"]:
            close = witness["offer"]["knot"]
            anchor, = [name for name in intro if name < 47]
            assert intro == [anchor, 47, 48] and close in [[x, 47, 48] for x in (44, 45, 46)]
            assert len(witness["earlier_full_gates"]) == len(witness["closing_payments"]) == 20
            assert all(row["passes"] for row in witness["earlier_full_gates"].values())
            assert all(row["passes"] and row["specified_payer_used"] for row in witness["closing_payments"].values())
            final = before + [intro, close]
            row, = witness["signed_readings"]
            assert row["axes"] == list(NEW) and row["strongest"] and row["words"] == ["0000", "1111"]
            after = {}
            for sign, sample in row["signed"].items():
                t = int(sign[0])
                old_sign = sample["source_sign"]
                assert old_sign == f"{t}{1-t}{t}{t}"
                by_role = []
                for role in ROLES:
                    literal = sample["restorations"][role]
                    old_states = fork["source_originals"][old_sign][role]
                    assert literal["only_aligned"] and literal["originals"].keys() == old_states.keys()
                    for original, model in old_states.items():
                        value = int(model, 16)
                        assert word(value, OLD) == old_sign and (value & ORIGINAL) == int(original, 16)
                        lifted = value | (t << 48)
                        assert holds(value, cuts[role]) and holds(lifted, cuts[role] + [intro, close]) and word(lifted, NEW) == sign
                        returned = int(literal["originals"][original]["state"], 16)
                        assert (returned & ORIGINAL) == int(original, 16) and holds(returned, cuts[role] + [intro, close])
                        assert word(returned, NEW) == sign and word(returned & OLD_MASK, OLD) == old_sign
                    by_role.append(len(old_states))
                siblings = sample["intact_siblings"]
                assert siblings["all_survive"] and siblings["cohort"] == (37 if anchor == 1 else 23)
                for original in siblings["rows"]:
                    value = int(original["before"], 16)
                    assert word(value, NEW) == sign and holds(value, before + [intro])
                    assert (value & ORIGINAL) == int(original["original_input"], 16)
                    assert holds(value ^ (1 << 48), final)
                newest = sample["fixed_mates"]["omit_64"]
                expect_pre = sum(bit(int(u, 16), anchor) != t for u in fork["source_originals"][old_sign]["omit_64"])
                assert newest["post_dual_reversal_count"] == 26 and newest["pre_same_h_count"] == expect_pre
                for original, pair in newest["rows"].items():
                    restored, intact = int(pair["restored"], 16), int(pair["post_both_reversed"], 16)
                    assert (restored & ORIGINAL) == (intact & ORIGINAL) == int(original, 16)
                    assert holds(intact, final) and holds(restored, cuts["omit_64"] + [intro, close])
                    assert word(restored, OLD) == old_sign and word(intact, OLD) == str(t) * 4
                    assert word(restored, NEW) == sign and word(intact, NEW) == old_sign
                after[sign] = {"returns": by_role, "siblings": siblings["cohort"], "newest": 26, "pre_same_new": expect_pre}
            verified.append({"intro": intro, "close": close, "signs": after})
    assert len(verified) == 6 and census["summary"]["new_draws"] == 0

    first = next(donor for donor in census["all_donors"] if donor["introduction"]["offer"]["knot"] == [1, 47, 48])
    refused = next(row for row in first["menu"]["raw_signed_but_unpaid"] if row["knot"] == [13, 47, 48])
    assert all(row["raw_strongest"] for row in refused["panels"])
    with solver(before + [[1, 47, 48]]) as pre, solver(before + [[1, 47, 48], refused["knot"]]) as post:
        check = pins((4, 26, 48), "001")
        assert pre.solve(assumptions=check) and not post.solve(assumptions=check)
    return verified


def main():
    fixtures = finite_controls()
    e = archived(E_PATH)
    assert e["abstract_truth_checks"]["two_write_elimination_input_rows"] == len(fixtures["general_elimination_table"]) == 16
    assert e["fixed_closing_old_pair"] == [4, 68] and e["fresh_mediator"] == 70 and e["new_offers_scored"] == 0
    ref = (ROOT / INDEPENDENT_PATH).read_bytes()
    assert sha256(ref).hexdigest() == INDEPENDENT_SHA and json.loads(ref)["old_relation_count"] == 65536
    result = {"bound_archives": ARCHIVES, "independent_receipt": {"path": INDEPENDENT_PATH, "sha256": INDEPENDENT_SHA},
              "finite_controls": fixtures, "knotlab": knot_verdict(), "six_archived_witnesses": witness_summary(archived(H_PATH), archived(I_PATH)),
              "payment_counterexamples": [[4, 47], [26, 47]], "whole_stage_counterexample": {"triple": [4, 26, 48], "lost_word": "001"},
              "proof_authority": "Uniform argument is given in proof.md. These are finite checks and archive reconstruction.", "new_growth_offers": 0}
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print("Verified two truth tables, boundary controls, K1–K3, six archived witnesses, and the payment and whole-stage counterexamples.")


if __name__ == "__main__":
    main()
