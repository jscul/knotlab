"""Independently replay each issued supplemental lower certificate in MiniSat."""

from argparse import ArgumentParser
from pathlib import Path

from pysat.solvers import Minisat22

from screen_supply import digest, require, write_output
from screen_validate import check_positive, load, witness_holds


def signed(pins):
    return [v+1 if b else -(v+1) for v, b in pins]


def flip(pins):
    return tuple((name, 1-bit) for name, bit in pins)


def verify(receipt):
    base = receipt["base"]
    require(digest(base) == receipt["base_sha256"], "The supplemental lower roster changed")
    proof = []
    clauses = [signed(((name, bit) for name in row)) for row in base for bit in (0, 1)]
    with Minisat22(bootstrap_with=clauses) as board:
        for row in receipt["passing_candidates"]:
            check_positive(receipt, row)
            projection = row["proper_original_projection_separate_diagnostic"]
            axes = tuple(projection["axes"])
            verdict = projection["status"]
            projected_words = 0
            if verdict == "complete_original_panel":
                for word in range(1 << len(axes)):
                    pins = tuple((v, word >> j & 1) for j, v in enumerate(axes))
                    require(board.solve(assumptions=signed(pins)), "The other solver found a forbidden original word")
                    projected_words += 1
            elif verdict == "incomplete_original_panel":
                forbidden = projection["forbidden_original_pins"]
                require({v for v, _ in forbidden} <= set(axes), "The indicated obstruction lies outside the original projection")
                require(all(not board.solve(assumptions=signed(x)) for x in (forbidden, flip(forbidden))),
                        "The other solver found an extension for the stated obstruction")
                projected_words = 2
            else:
                require(verdict == "unopened_full_projection", "Unrecognized supplemental projection status")
            physical = row["physical_A_context"]
            holds = tuple((p["replaced_original"], 1-dict(p["old_original_pins"])[p["replaced_original"]])
                          for p in row["parents"] if p["family"] == "A")
            require(tuple(map(tuple, physical["replaced_original_signs_required"])) == holds, "A feasibility test changed the replaced sign")
            actual = (*row["signed_original_pins"], *holds)
            for pins, model in zip((actual, flip(actual)), physical["complete_originals_hex"], strict=True):
                live = board.solve(assumptions=signed(pins))
                require(live == physical["both_signed_contexts_live"] == (model is not None), "The signed A context verdict disagrees")
                require(model is None or witness_holds(base, model, pins), "The signed A context full state fails its original law")
            proof.append({"case_id": row["case_id"], "family": row["family"], "physical_variant_indices": row["physical_variant_indices"],
                          "intact_and_cut_states_checked": 18, "projection": verdict, "projection_words_checked": projected_words,
                          "two_physical_contexts_live": physical["both_signed_contexts_live"]})
    return proof


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("paths", nargs="+", type=Path)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    reports = []
    for path in args.paths:
        doc, sha = load(path)
        reports.append({"source": path.name, "sha256": sha, "roster_id": doc["roster_id"], "verified": verify(doc)})
    print(write_output(args.output, {"backend": "Minisat22 signed original clauses and direct state evaluator", "receipts": reports}))
