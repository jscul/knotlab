"""Check the conditional intervention gate at actual occurrences on the sealed free branch."""

from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARTIFACTS = ROOT / "artifacts" / HERE.parent.name / HERE.name
SOURCE = ARTIFACTS / "stream/followup.json"
SEALED = "c3974655971c44566ab55394618161085b3f9a139b54730f3783c621421ec2e8"
HOLDER = 126


def valid(mask, laws):
    return all(len({(mask >> name) & 1 for name in knot}) == 2 for knot in laws)


def assess():
    raw = SOURCE.read_bytes()
    assert sha256(raw).hexdigest() == SEALED
    data = json.loads(raw)
    base, births = data["base"], data["births"]
    marked, last = data["milestone_birth"], data["terminal_birth"]
    assert marked == 876 and last == len(births) == 1476 and len(base) == 32
    assert data["determined_at"] is None and data["use"] is None
    occurrences = [(i, knot) for i, knot in enumerate(births, 1) if HOLDER in knot]
    assert [i for i, _ in occurrences] == [275, 313, 876, 1273]
    assert [knot for i, knot in occurrences if i >= marked] == [r["knot"] for r in data["incidences_from_milestone"]]
    laws = base + births
    saved_states = [int(s, 16) for s in data["milestone_and_endpoint"][str(last)]["states_hex"]]
    originals = (1 << 27) - 1
    assert len(saved_states) == 2 and all(valid(m, laws) for m in saved_states)
    assert saved_states[0] & originals == saved_states[1] & originals
    assert ((saved_states[0] ^ saved_states[1]) >> HOLDER) & 1
    # The producer's pair changes other names too. Fix them all to its first state
    # and replay the two resulting complete assignments law by law.
    first = saved_states[0] & ~(1 << HOLDER)
    proof = [first, first | (1 << HOLDER)]
    assert all(valid(m, laws) for m in proof)
    incidence_checks = []
    for i, knot in occurrences:
        if i < marked:
            continue
        for end in (i - 1, i):
            assert all(valid(m, base + births[:end]) for m in proof)
        incidence_checks.append({"birth": i, "knot": knot, "role": "marked birth" if i == marked else "later raw use",
                                 "opposite_values_on_same_originals_before": True,
                                 "opposite_values_on_same_originals_after": True, "eligible": False})
    return {"branch": data["branch"], "source": str(SOURCE.relative_to(ROOT)), "source_sha256": SEALED,
            "holder": HOLDER, "marked_birth": marked, "last_birth": last, "actual_occurrences_from_mark": incidence_checks,
            "terminal_certificate": {"laws_checked_per_state": len(laws), "states_hex": list(map(hex, proof)),
                                     "common_original_word_hex": hex(first & originals), "only_changed_name": HOLDER,
                                     "both_states_also_certify_all_prefixes_from_birth": occurrences[0][0]},
            "first_determination": None, "first_strictly_later_use_of_determined_holder": None,
            "reason": "Both terminal states satisfy every prior prefix by restriction, including both sides of the sole later occurrence at 1273.",
            "deletion_and_comparison_status": "untested; no post-determination use",
            "orders": {order: {"support": None, "actual_lower_releases": None, "registered_private_lower_releases": None,
                               "full_copy_private_lower_releases": None} for order in ("ascending", "descending")},
            "removal_of_introducing_birth_275": {"status": "untested; no controlled second reading",
                                                  "effect_on_determined_reading": None, "effect_on_measured_binding": None}}


if __name__ == "__main__":
    report = assess()
    dest = ARTIFACTS / "controls/eligibility.json"
    dest.parent.mkdir(exist_ok=True)
    if dest.exists():
        assert json.loads(dest.read_bytes()) == report
    else:
        with dest.open("x") as out:
            json.dump(report, out, indent=2)
            out.write("\n")
    print(dest)
