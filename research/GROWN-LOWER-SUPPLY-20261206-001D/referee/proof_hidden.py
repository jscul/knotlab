"""Check the one-row conservative extension against the archived two-copy transcripts."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
CALIBRATION = ROOT / "research/DEEPER-GROWN-JOINS-20261206-001/recursive"
J = ROOT / ("artifacts/GROWN-RECURSION-20261205-001J/"
            "GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json")
X, Y, NEW = 21, 47, 53


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def other_pairs(stage, name):
    return {tuple(v for v in row if v != name) for row in stage if name in row}


def knot(offer):
    pair, third, _ = offer
    return tuple(sorted((*pair, third)))


def check_stage(stage):
    pair_sets = other_pairs(stage, X), other_pairs(stage, Y)
    assert pair_sets[0].isdisjoint(pair_sets[1])
    assert all(not ({X, Y} <= set(row)) for row in stage)


def replay(stage, offers, counts, section):
    check_stage(stage)
    counts[section] += 1
    for row in offers:
        law = tuple(row["knot"])
        assert law == knot((row["payer"], row["third"], row["fresh"]))
        active = {v for old in stage for v in old}
        assert (row["third"] == max(active)+1 if row["fresh"] else row["third"] in active)
        assert law not in stage and any(set(row["payer"]) <= set(saved) for saved in stage)
        assert row.get("native", {"passes": True})["passes"]
        stage += (law,)
        check_stage(stage)
        counts[section] += 1
    return stage


def split_paid(starts, forks, counts, section):
    return {f"{role}_{kind}": replay(starts[role], (*fork["sponsors"], *arm["chronology"]), counts, section)
            for role, fork in forks.items() for kind, arm in fork["arms"].items()}


def bit_word(state, names):
    return tuple((state >> i) & 1 for i in names)


def signed_checks(original, literal, signed, cuts, hidden):
    result = []
    for sign, row in enumerate(signed):
        full = int(row["fixed_original"], 16)
        assert bit_word(full, hidden) == (1 ^ sign,) * len(hidden)
        proof = []
        for pos, cut in enumerate(cuts):
            returned, = row["repairs"][f"lower_{cut}"].values()
            state = int(returned, 16)
            assert [i for i, k in enumerate(original) if len(set(bit_word(state, k))) == 1] == [cut]
            assert bit_word(state, hidden) == tuple((i != pos) ^ sign for i in range(8))
            assert all(len(set(bit_word(state, k))) == 2 for k in literal[f"lower_{cut}"])
            # This logical value uses the original names.  Production upper names shift by one.
            proof.append({"erased": original[cut], "old_state_hex": returned, "fresh_original_bit": 1-(state >> X & 1)})
        result.append({"word": row["word"], "intact_original_hex": hex(full), "intact_fresh_original_bit": 1-(full >> X & 1),
                       "signed_lower_repairs": proof})
    return result


def main():
    real_path, paid_path = CALIBRATION / "two_copies.json", CALIBRATION / "paid.json"
    real, paid, j = (json.loads(path.read_bytes()) for path in (real_path, paid_path, J))
    assert paid["complete"] and paid["source_hashes"]["two_copy_real_receipt"]["sha256"] == digest(real_path)
    assert j["base_sha256"] == "36c75b7a716f018371c9a82fa8b70b19a7835ea1e72834b2850b2f1c0d20959e"
    left = tuple(map(tuple, j["base"]))
    right_names = dict(zip((v for v in range(27) if v != 11), range(27, 53), strict=True)) | {11: 11}
    right = tuple(tuple(sorted(right_names[v] for v in row)) for row in left)
    original = left + right
    assert right_names[X] == Y and original[5] == (0, 11, X) and original[36] == (11, 27, Y)
    assert all({v // 9 for v in row} == {0, 1, 2} for row in left)
    transposed = {right_names[v]: (2-v//9 if v//9 != 1 else 1) for v in range(27)}
    assert all({transposed[v] for v in row} == {0, 1, 2} for row in right)
    assert {X//9, transposed[Y], 1} == {0, 1, 2}
    assert len({v for row in original for v in row}) == 53 and all(NEW not in row for row in original)
    tape = tuple(map(knot, real["tape"]))
    cuts = real["cuts"]
    counts = Counter()
    literal = {}
    for role, authority in paid["real_literal_authorities"].items():
        deleted = int(role.removeprefix("lower_")) if role.startswith("lower_") else None
        base = tuple(k for i, k in enumerate(original) if i != deleted)
        literal[role] = replay(base, authority["offers"], counts, "literal_prefixes")
    assert literal["intact"] == original + tape
    assert real["projection_counts"] == [2048] * 12
    assert any(r["size"] == 4096 and r["width"] == 12 for r in paid["decoded_tables"].values())

    forks = paid["final_literal_forks"]
    final_starts = {role: literal[role][:-1] for role in forks}
    final = split_paid(final_starts, forks, counts, "final_paid_prefixes")
    forks = paid["earlier_paid_forks"]
    earlier_starts = {}
    for role, fork in forks.items():
        if role.startswith("lower_"):
            cut = int(role.removeprefix("lower_"))
            earlier_starts[role] = original[:cut] + original[cut+1:]
        else:
            earlier_starts[role] = original + tape[:fork["mark_age"]-1]
    earlier = split_paid(earlier_starts, forks, counts, "earlier_paid_prefixes")
    forks = paid["nested_final_forks"]
    nested_starts = {role: earlier[role][:-1] for role in forks}
    nested = split_paid(nested_starts, forks, counts, "nested_paid_prefixes")
    assert (len(final), len(earlier), len(nested)) == (22, 20, 40)

    hidden = (21, 19, 22, 18, 47, 45, 48, 44)
    signed = signed_checks(original, literal, real["signed"], cuts, hidden)
    result = {"archive_inputs_sha256": {str(p.relative_to(ROOT)): digest(p) for p in (real_path, paid_path, J)},
              "two_step_original_knots": [original[5], original[36]], "supplied_one_step_knot": (X, Y, NEW),
              "original_type_of_supplied_knot": [2, 0, 1], "literal_histories": len(literal), "paid_arms": 82,
              "checked_prefix_comparisons_including_start_and_repeats": counts,
              "archive_full_before_original_projection_count": 1 << (len(real["axes"])-1),
              "original_hidden_roles_in_cut_order": hidden, "signed_repairs": signed}
    (HERE / "proof_hidden.json").write_text(json.dumps(result, indent=2) + "\n")
    print(len(literal), "literal histories and", len(final)+len(earlier)+len(nested), "paid arms", dict(counts))


if __name__ == "__main__":
    main()
