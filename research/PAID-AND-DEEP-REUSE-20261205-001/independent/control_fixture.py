"""Calibrate the common-third neutral comparison on sealed and synthetic examples."""

from itertools import combinations, product
import json

from audit_readings import HERE
from chronology370 import native_pairs
from paid370 import gate
from relations370 import read_at, require


ARCHIVE = "8f568f215f42f27f21cfda89fc700beea1f885d2"
ARCHIVE_PATH = ("artifacts/REUSE-LOWER-QUARTET-20261205-001/"
                "REUSE-LOWER-QUARTET-20261205-001-E001_next_use/result.json")


def ordered(*values):
    return tuple(sorted(values))


def neutral(a, b, c, r, p, g):
    laws = (ordered(a, c, r), ordered(b, c, p), ordered(a, r, g), ordered(b, p, g))
    pairs = (ordered(a, c), ordered(b, c), ordered(a, r), ordered(b, p))
    return laws, pairs


def synthetic_gate(roster):
    known = sorted({v for law in roster for v in law})
    require(known == list(range(len(known))), "A synthetic distinction was skipped")
    states = [b for b in product((0, 1), repeat=len(known)) if all(len({b[v] for v in k}) == 2 for k in roster)]
    missed = []
    for q in combinations(known, 3):
        have = {tuple(b[v] for v in q) for b in states}
        wanted = {b for b in product((0, 1), repeat=3) if q not in roster or len(set(b)) == 2}
        for b in sorted(wanted - have):
            missed.append({"names": q, "word": "".join(map(str, b))})
    return missed


def verify_synthetic():
    donor = ((0, 1, 2),)
    patch, native = neutral(0, 1, 2, 3, 4, 5)
    positive = [synthetic_gate(donor + patch[:n]) for n in range(5)]
    require(not any(positive) and all(p in native_pairs(donor + patch[:i]) for i, p in enumerate(native)),
            "The common-third template fails on its single-law calibration")
    full_projection = set()
    for a, b, c, g in product((0, 1), repeat=4):
        if a == b == c:
            continue
        bits = a, b, c, 1 - a, 1 - b, g
        require(all(len({bits[v] for v in k}) == 2 for k in patch), "The promised universal lift fails on a full physical word")
        full_projection.add((a, b, c, g))
    one_private = donor + ((0, 1, 3), (0, 3, 4), (1, 3, 4))
    negative = synthetic_gate(one_private)
    require([r["word"] for r in negative if r["names"] == (2, 3, 4)] == ["011", "100"],
            "The one-name alternative no longer exhibits its required signed failure")
    return {"all_four_chronological_gates": True, "all_four_payers": True,
            "distinct_exact_physical_rows_with_lift": len(full_projection), "one_private_missed_words": negative}


def verify_archive():
    saved = read_at(ARCHIVE, ARCHIVE_PATH)["witness"]
    base, births = (tuple(map(tuple, saved[key])) for key in ("base", "births"))
    j = 4
    original = base + births[:j - 1]
    a, b, g = births[j - 1]
    payer = (a, b)
    c_ids = sorted({next(v for v in law if v not in payer) for law in original if set(payer) < set(law)})
    latest_real = set(native_pairs(original + (births[j - 1],)))
    renamed_pairs = {tuple(v if v < g else v + 2 for v in pair) for pair in latest_real}
    options = []
    for c in c_ids:
        patch, payers = neutral(a, b, c, g, g + 1, g + 2)
        steps = []
        for i, (law, native) in enumerate(zip(patch, payers, strict=True)):
            before = original + patch[:i]
            pay = [k for k, donor in enumerate(before) if set(native) < set(donor)]
            steps.append({"write": law, "payer": native, "donor_indices": pay, "gate": gate(before + (law,))})
        after_pairs = set(native_pairs(original + patch))
        physical = {pair for pair in after_pairs if not set(pair) & {g, g + 1}}
        require(physical == renamed_pairs, "The neutral archive adds or loses a physical paying pair at the J clock")
        options.append({"third": c, "writes": patch, "steps": steps,
                        "all_chronological_payers_and_gates": all(k["gate"]["passes"] and k["donor_indices"] for k in steps),
                        "exact_physical_pair_set_preserved": True})
    choice = next(t for t in options if t["all_chronological_payers_and_gates"])
    require(choice["third"] == 18, "The sealed common-third calibration chooses a different first template")
    checked = []
    before = original + tuple(choice["writes"])
    for age, law in enumerate(births[j:], j + 1):
        moved = tuple(v if v < g else v + 2 for v in law)
        common = sorted(set(combinations(moved, 2)) & native_pairs(before))
        before += (moved,)
        result = gate(before)
        require(common and result["passes"], "The historical neutral calibration does not support a retained write")
        checked.append({"real_birth": age, "mapped_write": moved, "payable_pairs": common, "stage_gate": result})
    return {"seal": ARCHIVE, "J": j, "literal_J": births[j - 1], "J_payer": payer, "physical_holder_map": [g, g + 2],
            "all_pre_J_source_thirds": options, "first_common_third": choice["third"], "retained_archived_writes": checked}


def main():
    result = {"scope": "Historical and synthetic calibration without a new scored proposal",
              "synthetic": verify_synthetic(), "archive": verify_archive()}
    (HERE / "control_fixture.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Calibrated the four neutral stages and {len(result['archive']['retained_archived_writes'])} retained historical writes")


if __name__ == "__main__":
    main()
