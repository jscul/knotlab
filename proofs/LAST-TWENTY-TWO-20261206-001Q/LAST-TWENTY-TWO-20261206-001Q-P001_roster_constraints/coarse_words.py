"""Extract and check small signed word exclusions from the seven coarse-only receipts."""

from argparse import ArgumentParser
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from time import perf_counter
import json

from pysat.solvers import Cadical153, Minisat22

from selector import System, inputs, read, write


def equiv_majorities(case):
    for coarse in range(27):
        mark = 82 + coarse
        for a, b in combinations(range(3*coarse+1, 3*coarse+4), 2):
            yield -a, -b, mark
            yield a, b, -mark


def exact_clauses(case):
    rows = [("physical_retained", i, tuple(v+1 for v in case.raw[i-1])) for i in case.protected]
    rows += [("mandatory_coarse", i, tuple(v+82 for v in row)) for i, row in enumerate(case.upper)]
    bank = {109+i: row for i, row in enumerate(rows)}
    return bank, list(equiv_majorities(case))


def find(case, record):
    bank, majority = exact_clauses(case)
    guarded = [(-g, *(sign*v for v in names)) for g, (_, _, names) in bank.items() for sign in (1, -1)]
    with Minisat22(bootstrap_with=[*majority, *guarded]) as check:
        for event in record["events"]:
            if "word" not in event:
                continue
            word = event["word"]
            named = tuple((v+1 if word >> i & 1 else -v-1) for i, v in enumerate(case.axes))
            if not check.solve(assumptions=[*bank, *named]):
                core = set(check.get_core())
                break
        else:
            raise AssertionError(f"No individual pure word for {case.rank}")
        for literal in sorted(core, key=lambda v: (abs(v), v)):
            prop = core - {literal}
            if not check.solve(assumptions=sorted(prop)):
                core = prop
    used_rows = [(tag, index, names) for flag, (tag, index, names) in bank.items() if flag in core]
    pins = tuple(sorted((abs(v)-1, int(v > 0)) for v in core if abs(v) <= case.n))
    checked = 0
    for omit in (None, *range(len(used_rows))):
        laws = [tuple(sign * v for v in row) for j, (_, _, row) in enumerate(used_rows) if j != omit for sign in (-1,1)]
        with Cadical153(bootstrap_with=[*majority, *laws]) as exact:
            for sign in (0, 1):
                assumptions = [(v+1 if b ^ sign else -v-1) for v, b in pins]
                assert exact.solve(assumptions=assumptions) == (omit is not None)
                checked += 1
            if omit is None:
                for hole in range(len(pins)):
                    for sign in (0,1):
                        assert exact.solve(assumptions=[(v+1 if b ^ sign else -v-1) for i, (v,b) in enumerate(pins) if i != hole])
                        checked += 1
    return {"rank": case.rank, "saved_original_word_integer": word, "physical_axes": case.axes, "signed_pins": pins,
            "complement_pins": tuple((v,1-b) for v,b in pins), "fine_rows": [{"position": i, "knot": case.raw[i-1]}
                        for tag,i,_ in used_rows if tag == "physical_retained"],
            "coarse_rows": [{"index": i, "knot": case.upper[i]} for tag,i,_ in used_rows if tag == "mandatory_coarse"],
            "both_signs_impossible": True, "every_single_used_law_or_measured_pin_removal_reopens_both_signs": True,
            "independent_literal_queries": checked}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("independent", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    started = perf_counter()
    frame, upper, target = inputs()
    a, b = read(args.receipt), read(args.independent)
    assert sha256(args.receipt.read_bytes()).hexdigest() == b["receipt_sha256"]
    keys = b["coarse_only_exclusions_on_same_transcript"]
    assert set(keys) <= set(target)
    cases = {case.structural_rank: case for case in frame.residual}
    proofs = {row["rank"]: row for row in a["results"]}
    examples = [find(System.from_case(frame, upper, cases[k]), proofs[k]) for k in keys]
    output = {"selector_receipt_sha256": b["receipt_sha256"], "pure_word_cases": examples,
              "verification_backend": "CaDiCaL153", "seconds": perf_counter()-started}
    print(json.dumps({"sha256": write(args.output, output), "results": len(examples),
                      "seconds": output["seconds"]}))


if __name__ == "__main__":
    main()
