"""Replay the issued unit contradictions and submit known good six-state assignments."""

import gzip
import hashlib
import json
import sys
from itertools import combinations
from pathlib import Path

from pysat.solvers import Glucose4


STUDY = Path(__file__).resolve().parents[1]
SUPPLEMENT = STUDY / "method" / "supplement"
sys.path.insert(0, str(SUPPLEMENT))
from run import load_case
from solve import Encoding, Tape


def read(path):
    with gzip.open(path, "rt") as stream:
        return json.load(stream)


def digest(obj):
    return hashlib.sha256(json.dumps(obj, separators=(",", ":")).encode()).hexdigest()


def unit_conflict(clauses):
    """Apply ordinary Boolean unit propagation, without using a SAT solver."""
    rows = [frozenset(clause) for clause in clauses]
    while True:
        if any(not row for row in rows):
            return True
        units = set().union(*(row for row in rows if len(row) == 1))
        if not units:
            return False
        opposite = {-v for v in units}
        if opposite & units:
            return True
        rows = [row - opposite for row in rows if not row & units]


def nae(roster):
    return [clause for knot in roster for clause in ([v + 1 for v in knot], [-v - 1 for v in knot])]


def pins(names, word):
    return [v + 1 if bit == "1" else -v - 1 for v, bit in zip(names, word, strict=True)]


def check_production():
    index_path = STUDY / "grading" / "unresolved.json.gz"
    result_path = SUPPLEMENT / "production.json.gz"
    assert hashlib.sha256(index_path.read_bytes()).hexdigest() == "34dfd5abc26b9f16299954e10440596ac1e84bab79ea72cffa412e23c27d6be9"
    assert hashlib.sha256(result_path.read_bytes()).hexdigest() == "649a770609e579741f0c3d49de099f7f31eefb6a622ae598a6a09607386efade"
    index = read(index_path)["evidence"]
    result = read(result_path)["evidence"]
    assert result["index_sha256"] == hashlib.sha256(index_path.read_bytes()).hexdigest()
    assert result["science_seal"] == index["science_seal"]
    assert index["cases"].keys() == result["cases"].keys()
    proof_count = 0
    for key, case in index["cases"].items():
        tape, requests = load_case(case, index["science_seal"])
        assert requests.keys() == result["cases"][key]["regimes"].keys()
        eligible = sorted(combinations(sorted(v for v in tape.closing if tape.born.get(v, tape.a0) < tape.a0), 2))
        assert len(eligible) == 1
        pair, = eligible
        third, = set(tape.closing) - set(pair)
        for word in case["missing"]:
            bits = [word[case["axes"].index(v)] for v in pair]
            assert bits[0] == bits[1]
            opposite = str(1 - int(bits[0]))
            anchor = pins(case["axes"], word)
            with Glucose4(bootstrap_with=nae(tape.before)) as before, Glucose4(bootstrap_with=nae(tape.stage)) as after:
                assert before.solve(assumptions=anchor)
                assert not before.solve(assumptions=anchor + pins((third,), opposite))
                assert not after.solve(assumptions=anchor)
        for regime, entry in result["cases"][key]["regimes"].items():
            assert requests[regime] == {pair}
            row, = entry["pair_results"]
            assert row["status"] == entry["grade"] == "exhausted"
            assert tuple(row["pair"]) == pair and row["lemmas"] == []
            encoded = Encoding(tape, pair, case["axes"], case["missing"], regime)
            neg = row["negative"]
            hashed = digest(encoded.clauses)
            assert hashed == row["initial_cnf_sha256"] == row["final_cnf_sha256"] == neg["formula_sha256"]
            assert len(encoded.clauses) == row["final_clause_count"] == neg["clause_count"]
            assert neg["proof_lines"] == ["0"] and neg["proof_sha256"] == digest(["0"])
            assert neg["proof_additions"] == 1 and unit_conflict(encoded.clauses)
            proof_count += 1
    assert len(index["cases"]) == 13 and proof_count == 39
    print("Verified 39 one-addition proofs on 13 sealed prefixes. Each case independently forbids "
          "the measured output pair and retained closing under either aligned withdrawal.")


def bit_word(value, axes):
    return "".join(str((value >> v) & 1) for v in axes)


def known_positives():
    source = read(STUDY.parent / "GROWN-RECURSION-20261205-001L" / "next_source" / "source.json.gz")["origin"]
    calibration = read(STUDY / "grading" / "calibration.json.gz")["evidence"]
    tested = 0
    for reading in calibration["calibrations"]:
        if reading["birth"] not in (68, 80):
            continue
        tape = Tape(source["base"], source["events"][:reading["birth"]])
        primary = reading["part_search"]["primary_output_binding"]["pair_searches"][0]
        original_pair = primary["outputs"]
        witness = primary["witness"]
        details = witness["aligned_output_join"]
        for reverse_sides in (False, True):
            for reverse_sign in (False, True):
                pair = original_pair[::-1] if reverse_sides else original_pair
                parts = witness["parts"][::-1] if reverse_sides else witness["parts"]
                missing = reading["missing"][::-1] if reverse_sign else reading["missing"]
                name = "complement_hex" if reverse_sign else "full_state_hex"
                before = [int(row[name], 16) for row in details["before_witnesses_by_output"].values()]
                before.sort(key=lambda state: bit_word(state, pair))
                cuts = [int(row[name], 16) for row in details["withdrawal_witnesses_at_same_interface"]]
                if reverse_sides:
                    cuts.reverse()
                encoding = Encoding(tape, pair, reading["axes"], missing, "primary_output_binding")
                assignment = {}
                for side, ages in enumerate(parts):
                    names = {v for age in ages for v in tape.knots[age]}
                    assignment.update({literal: age in ages for age, literal in enumerate(encoding.select[side], 1)})
                    assignment.update({literal: v in names for v, literal in enumerate(encoding.names[side])})
                for row, state in zip(encoding.states, before + cuts, strict=True):
                    assignment.update({literal: bool((state >> v) & 1) for v, literal in enumerate(row)})
                assert len(assignment) == encoding.variables
                assert all(any(assignment[abs(lit)] == (lit > 0) for lit in clause) for clause in encoding.clauses)
                tested += 1
    assert tested == 8
    print("Two archived positives satisfy all primary clauses directly for both output orderings and "
          "both global signs, including the six jointly aligned concrete states in each certificate.")


if __name__ == "__main__":
    known_positives()
    check_production()
