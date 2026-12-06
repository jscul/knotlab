"""Replay only the immutable old fibres and existing payer incidence through birth 129."""

import argparse
import gzip
import hashlib
import json
import subprocess
from itertools import combinations, product
from pathlib import Path

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
A = "GROWN-RECURSION-20261205-001A"
C = "GROWN-RECURSION-20261205-001C"
SEAL_A = "47e9b9bc00743268ea4eabe4e521611ef6acf05d"
SEAL_C = "d18b33d693108e15ca4c3eb80ff57fdabecdbb76"
WIDTH = 70
ORIGINALS = 27
ORIGINAL_MASK = (1 << ORIGINALS) - 1
BASE = 34
OLD_LAST_BIRTH = 129
P, H = 4, 68
TARGET = (46, H, 44, 58)
LOST = ("0100", "1011")
FLIP = str.maketrans("01", "10")
ROLES = {
    "omit_99": ((46, 4, 44, 58), "0000", 58),
    "omit_65": ((46, 4, 44, 25), "0001", 46),
    "bare_K": ((3, 4, 44, 25), "1001", 44),
    "omit_D": ((3, 4, 18, 25), "1001", None),
    "omit_J": ((3, 4, 18, 25), "1001", None),
}


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def stamp(value):
    return sha(json.dumps(value, separators=(",", ":")).encode("ascii"))


def sealed(seal, path, refs):
    raw = subprocess.check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    refs[path] = {"seal": seal, "sha256": sha(raw)}
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw)


def literal(name, bit, shift=0):
    variable = name + 1 + (shift if name >= ORIGINALS else 0)
    return variable if int(bit) else -variable


def pins(names, word, shift=0):
    return [literal(name, bit, shift) for name, bit in zip(names, word, strict=True)]


def cnf(roster, shift=0):
    return [pins(knot, b * 3, shift) for knot in roster for b in ("0", "1")]


def model(solver, units):
    if solver.solve(assumptions=units):
        return sum(1 << (index - 1) for index in solver.get_model() if index > 0)
    return None


def word(state, names):
    return "".join(str((state >> name) & 1) for name in names)


def originals(roster, units, extra=()):
    found = set()
    with Minisat22(bootstrap_with=cnf(roster) + list(extra)) as solver:
        while (example := model(solver, units)) is not None:
            original = example & ORIGINAL_MASK
            assert original not in found
            found.add(original)
            solver.add_clause([-literal(name, (original >> name) & 1) for name in range(ORIGINALS)])
    return found


def forced_columns(solver, units, bit):
    first = model(solver, units)
    assert first is not None
    return {name for name in range(WIDTH) if ((first >> name) & 1) == bit
            and not solver.solve(assumptions=units + [-literal(name, bit)])}


def projected_evidence(cohort):
    return {"count": len(cohort), "sha256_sorted_originals": stamp(sorted(cohort))}


def read_source():
    refs = {}
    fork = sealed(SEAL_A, f"research/{A}/reader/fork.json", refs)
    tape = sealed(SEAL_A, f"artifacts/{A}/{A}-E001_free/streams/stream-0/physical.json", refs)
    census = sealed(SEAL_C, f"artifacts/{C}/{C}-E001_allholders/census.json.gz", refs)
    assert tape["group"] == 0 and tape["birth_offset"] == fork["birth"] == 99
    assert census["a_science_seal"] == SEAL_A and census["new_draws"] == census["new_histories"] == 0
    stage = list(fork["stage"])
    assert stamp(stage) == tape["whole_source_stage"] == fork["fork_stage_sha256"]
    suffix = OLD_LAST_BIRTH - fork["birth"]
    for birth, (knot, event) in enumerate(zip(tape["births"][:suffix], tape["new_accepted_events"][:suffix], strict=True), 100):
        assert birth == event["absolute_birth"] and knot == event["knot"] and event["verdict"] == "accepted"
        stage.append(knot)
        assert stamp(stage) == event["stage_sha256"]
    prior, = [row for row in census["rows"] if row["stream"] == 0 and row["before_birth"] == 130]
    later, = [row for row in census["rows"] if row["stream"] == 0 and row["before_birth"] == 131]
    assert stamp(stage) == prior["stage_sha256"] and len(stage) == BASE + OLD_LAST_BIRTH
    assert WIDTH == prior["width"] == 1 + max(map(max, stage)) and prior["prior_paid_stops"] == []
    known = prior["next_actual_offer"]
    assert known["knot"] == [44, 46, 70] and known["held_pair"] == [44, 46]
    assert later["stage_sha256"] == known["stage_sha256"]
    comparison, = [row for row in later["exact_comparisons"] if row["knot"] == [P, H, WIDTH]]
    signed, = comparison["panels"]
    assert signed["axes"] == list(TARGET) and signed["words"] == list(LOST)
    closing, = [row for row in comparison["spellings"] if row["payer"] == [P, H]]
    assert closing["physical"] and set(later["prior_paid_stops"]) == {"omit_65", "fresh_null_65"}
    expected_cuts = ((25, 46, 58), (3, 44, 46), (6, 15, 44), (4, 13, 21), (14, 23, 28))
    for role, law in zip(ROLES, expected_cuts, strict=True):
        assert [stage[i] for i in fork["cuts"][role]] == [list(law)]
    return refs, stage, fork["cuts"], prior, signed


def mates(stage, cut, axes_word, target_units, moved, bit):
    target_word = LOST[bit]
    right_pins = [literal(name, (int(value) ^ (name == moved)), WIDTH)
                  for name, value in zip(TARGET, target_word, strict=True)]
    units = target_units + axes_word + right_pins
    with Minisat22(bootstrap_with=cnf(cut) + cnf(stage, WIDTH)) as twin:
        answer = model(twin, units)
        assert answer is not None and not twin.solve(assumptions=units + [literal(P, 1 - bit)])
    left = answer & ((1 << WIDTH) - 1)
    right = (answer & ORIGINAL_MASK) | ((answer >> WIDTH) & (((1 << WIDTH) - 1) ^ ORIGINAL_MASK))
    assert word(left, TARGET) == target_word
    assert word(right, TARGET) == "".join(str(int(value) ^ (name == moved))
                                          for name, value in zip(TARGET, target_word, strict=True))
    for candidate, roster in ((left, cut), (right, stage)):
        assert all(word(candidate, knot) not in ("000", "111") for knot in roster)
        assert (candidate >> P) & 1 == bit and (candidate >> H) & 1 != bit
    return {"original": hex(answer & ORIGINAL_MASK), "deletion_old_state": hex(left), "intact_old_state": hex(right)}


def signed_fibre(stage, cut_indices, issued, bit):
    lost = LOST[bit]
    sibling = str(bit) * 4
    units = pins(TARGET, lost)
    supporting = originals(stage, units)
    sibling_inputs = originals(stage, pins(TARGET, sibling))
    assert supporting <= sibling_inputs and len(supporting) == issued["pre_originals"] == issued["sibling_originals"]
    with Minisat22(bootstrap_with=cnf(stage)) as intact:
        assert not intact.solve(assumptions=units + [literal(P, bit)])
        assert not intact.solve(assumptions=pins(TARGET, sibling) + [literal(P, bit)])
        physical_columns = forced_columns(intact, units, bit)

    columns = set(physical_columns)
    summaries = {}
    sets = {"intact_lost": supporting, "intact_sibling": sibling_inputs}
    for role, (axes, low, moved) in ROLES.items():
        aligned = low if bit == 0 else low.translate(FLIP)
        assert int(aligned[axes.index(P)]) == bit
        needed = pins(axes, aligned)
        forbids = [-value for value in needed]
        cut = [law for i, law in enumerate(stage) if i not in cut_indices[role]]
        proper = originals(cut, units + needed)
        bypass = originals(cut, units, [forbids])
        assert proper.isdisjoint(bypass)
        assert len(proper) == issued["cuts"][role]["returning_original_count"]
        assert stamp(sorted(proper)) == issued["cuts"][role]["returning_originals_sha256"]
        assert issued["cuts"][role]["bypass_witness"] is None
        with Minisat22(bootstrap_with=cnf(cut) + [forbids]) as wrong:
            assert not wrong.solve(assumptions=units + [literal(P, bit)])
            bypass_columns = forced_columns(wrong, units, bit)
        columns &= bypass_columns
        sets[f"{role}_proper"], sets[f"{role}_bypass"] = proper, bypass
        summary = {"aligned_word": aligned, "proper": projected_evidence(proper), "bypass": projected_evidence(bypass),
                   "bypass_with_4_opposing_68": False, "bypass_forced_endpoint_columns": sorted(bypass_columns)}
        if moved is not None:
            summary["donor_independent_same_U_and_68_mate"] = mates(stage, cut, needed, units, moved, bit)
        summaries[role] = summary
    return {"lost_word": lost, "other_68_word": sibling,
            "supporting_originals": projected_evidence(supporting), "sibling_originals": projected_evidence(sibling_inputs),
            "intact_forced_endpoint_columns": sorted(physical_columns),
            "donor_endpoint_columns_for_all_cuts": sorted(columns), "cuts": summaries}, sets


def written_incidence(stage, cut_indices, columns):
    support = []
    existing = {role: set() for role in ("physical", *ROLES)}
    for i, law in enumerate(stage):
        endpoints = sorted(set(law) & columns)
        if len(endpoints) < 2:
            continue
        pairs = set(combinations(endpoints, 2))
        omitted = [role for role in ROLES if i in cut_indices[role]]
        support.append({"ordered_index": i, "birth": None if i < BASE else i - BASE + 1,
                        "knot": law, "held_pairs_in_columns": sorted(pairs), "omitted_in": omitted})
        for role in existing:
            if role not in omitted:
                existing[role].update(pairs)
    common = set.intersection(*existing.values())
    old_closing_sponsors = [{"birth": i - BASE + 1, "knot": law,
                            "third": next(name for name in law if name not in (P, H))}
                           for i, law in enumerate(stage) if {P, H} <= set(law)]
    thirds = {row["third"] for row in old_closing_sponsors}
    assert common and all(set(pair) & thirds for pair in common)
    return {"existing_knots_with_two_forced_columns": support,
            "existing_pairs_by_raw_role": {role: sorted(pairs) for role, pairs in existing.items()},
            "intersection_of_existing_pairs": sorted(common),
            "old_sponsors_of_fixed_closing_payer": old_closing_sponsors,
            "every_common_pair_contains_a_fixed_closing_sponsor_third": True}


def abstract_truth_checks():
    """Check the two algebraic identities on Boolean values alone."""
    def equal(u, v, w):
        return u == v == w

    for a, b, p, h in product((0, 1), repeat=4):
        extends = any(not equal(a, b, z) and not equal(p, h, z) for z in (0, 1))
        assert extends == (not (a == b and p == h and a != p))

    for s in (0, 1):
        for a, z in product((0, 1), repeat=2):
            p = h = s
            b = 1 - s
            assert equal(p, h, a) or equal(a, b, z) or equal(p, h, z)
    return {"two_write_elimination_input_rows": 16,
            "inherited_sponsor_obstruction_input_rows": 8,
            "forbidden_mixed_words_on_p_h_b": ["001", "110"]}


def run():
    refs, stage, cut_indices, prior, known = read_source()
    safe = {}
    with Minisat22(bootstrap_with=cnf(stage)) as solver:
        for bits in product("01", repeat=4):
            reading = "".join(bits)
            units = pins(TARGET, reading)
            assert solver.solve(assumptions=units)
            example = model(solver, units + [literal(P, 1 - int(reading[1]))])
            if example is not None:
                safe[reading] = hex(example)
    assert set(safe) == {f"{i:04b}" for i in range(16)} - set(LOST)
    low, low_sets = signed_fibre(stage, cut_indices, known["signed"][LOST[0]], 0)
    high, high_sets = signed_fibre(stage, cut_indices, known["signed"][LOST[1]], 1)
    assert low_sets.keys() == high_sets.keys()
    assert all({u ^ ORIGINAL_MASK for u in found} == high_sets[role] for role, found in low_sets.items())
    assert low["donor_endpoint_columns_for_all_cuts"] == high["donor_endpoint_columns_for_all_cuts"]
    columns = set(low["donor_endpoint_columns_for_all_cuts"])
    assert {44, 46} <= columns
    assert len({pair for knot in stage for pair in combinations(knot, 2)}) == prior["held_pairs"]
    return {"sealed_references": refs, "old_stage_sha256": stamp(stage), "through_birth": OLD_LAST_BIRTH,
            "width": WIDTH, "held_pairs": prior["held_pairs"], "known_actual_donor": [44, 46],
            "target": TARGET, "fixed_closing_old_pair": [P, H], "fresh_mediator": WIDTH,
            "donor_independent_preserved_other_words": safe, "signed_old_fibres": [low, high],
            "written_source_incidence_only": written_incidence(stage, cut_indices, columns),
            "abstract_truth_checks": abstract_truth_checks(),
            "new_offers_scored": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write the adjacent source-only receipt")
    args = parser.parse_args()
    output = (json.dumps(run(), indent=2) + "\n").encode("ascii")
    receipt = Path(__file__).with_suffix(".json")
    if args.write:
        receipt.write_bytes(output)
    else:
        assert receipt.read_bytes() == output
    print(sha(output))


if __name__ == "__main__":
    main()
