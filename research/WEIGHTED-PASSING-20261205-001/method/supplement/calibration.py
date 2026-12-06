"""Archived positive controls and a direct signed obstruction for each issued unknown."""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import gzip
import json

from pysat.solvers import Minisat22

from run import MAIN, load_case
from solve import Encoding, HERE, REGIMES, Tape, cnf, pins, require, supplemental_pair
from verify import verify, verify_pair
from grade import MARK_SOURCE, at
from parts import witness, word


def controls():
    original, ref = at(MARK_SOURCE, "research/GROWN-RECURSION-20261205-001L/next_source/source.json.gz")
    origin = original["origin"]
    path = HERE.parents[1] / "grading/calibration.json.gz"
    frozen = json.loads(gzip.decompress(path.read_bytes()))["evidence"]["calibrations"]
    results = {}
    for sample in (m for m in frozen if m["birth"] in (68, 80)):
        age, axes, missing = sample["birth"], sample["axes"], sample["missing"]
        tape = Tape(origin["base"], origin["events"][:age])
        old = next(row for row in sample["part_search"][MAIN]["pair_searches"] if row["status"] == "verified_new")
        pair, proper = old["outputs"], old["witness"]["parts"]
        fixed = {}
        for regime in REGIMES:
            enc = Encoding(tape, pair, axes, missing, regime)
            color_pins = [var if i in part else -var for side, part in zip(enc.select, proper, strict=True)
                          for i, var in enumerate(side, 1)]
            with Minisat22(bootstrap_with=enc.clauses) as board:
                fixed[regime] = board.solve(assumptions=color_pins)
        require(fixed == {regime: regime == MAIN for regime in REGIMES},
                "A previously registered witness changes grade")
        free = supplemental_pair(tape, pair, axes, missing, MAIN, 20)
        require(free["status"] == "verified_new" and verify_pair(tape, pair, axes, missing, MAIN, free) == "signed_positive",
                "Independent positive-state replay failed")
        common = sorted(set(axes) & set(pair))
        require(common == ([39] if age == 68 else []), "Unexpected measured inputs on the controls")
        results[age] = {"axes": axes, "measured_graded_outputs": common, "pair": pair, "actual_closing": tape.closing,
                        "missing": missing, "frozen_parts": proper, "fixed_frozen_coloring": fixed, "unrestricted_primary": free}
    require(set(results) == {68, 80}, "An archival positive is absent")
    return {"archive": ref, "frozen_grading_calibration_sha256": sha256(path.read_bytes()).hexdigest(), "controls": results}


def pinned_closing(tape, pair, axes, missing):
    if not set(pair) <= set(axes):
        return None
    other, = set(tape.closing) - set(pair)
    result = []
    with Minisat22(bootstrap_with=cnf(tape.before)) as before, Minisat22(bootstrap_with=cnf(tape.stage)) as after:
        for lost in missing:
            projected = "".join(lost[axes.index(name)] for name in pair)
            require(len(set(projected)) == 1, "A genuine newly lost word measures unequal closing inputs")
            t = projected[0]
            requested = pins(axes, lost)
            require(before.solve(assumptions=requested + pins((other,), t)), "The real loss lacks a preclose witness")
            state = witness(before, tape.width)
            require(word(state, axes) == lost and all(word(state, law) not in ("000", "111") for law in tape.before)
                    and word(state, tape.closing) == t * 3, "The literal source witness disagrees")
            require(not before.solve(assumptions=requested + pins((other,), str(1 - int(t))))
                    and not after.solve(assumptions=requested), "An intact state bypasses the claimed new loss")
            with Minisat22(bootstrap_with=cnf((tape.closing,))) as only_closing:
                require(not only_closing.solve(assumptions=requested + pins((other,), t)),
                        "The retained closing alone permits the claimed aligned return")
            result.append({"lost": lost, "measured_outputs": projected, "fixed_third": t,
                           "retained_closing_word": t * 3, "preclose_full_state_hex": hex(state),
                           "before_with_opposite_third": False, "intact_after": False,
                           "closing_alone_with_same_third_and_lost_word": False})
    return {"pair": pair, "third": other, "closing": tape.closing, "signed_checks": result}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--production", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(not args.output.exists(), "Choose an unused calibration output path")
    report = {"proof_replay": verify(args.index, args.production), **controls()}
    source = json.loads(gzip.decompress(args.index.read_bytes()))["evidence"]
    results = {}
    for case_id, case in source["cases"].items():
        tape, requests = load_case(case, source["science_seal"])
        pairs = sorted(set().union(*requests.values()))
        results[case_id] = {"birth": tape.a0, "axes": case["axes"], "stage_sha256": case["stage_sha256"],
                            "cuts": [pinned_closing(tape, pair, case["axes"], case["missing"]) for pair in pairs]}
    report["direct_obstruction"] = results
    report["new_growth_draws"] = 0
    raw = json.dumps(report, separators=(",", ":"), allow_nan=False).encode() + b"\n"
    args.output.write_bytes(gzip.compress(raw, mtime=0))
    print(json.dumps({"cases_with_direct_two_signed_obstruction": sum(all(r["cuts"]) for r in results.values()),
                      "archive_primary_positive": list(report["controls"]),
                      "sha256": sha256(args.output.read_bytes()).hexdigest()}, separators=(",", ":")))


if __name__ == "__main__":
    main()
