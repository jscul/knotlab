"""Independently certify the missing word in the released 39-name AA panel."""

from argparse import ArgumentParser
import gzip
import json
from pathlib import Path

from pysat.solvers import Glucose4, Minisat22

from readout import cnf, complete, units
from role_menu import FLIP, digest, enrollment, realizes, require, signed_word


def load(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def projected(solver, axes):
    width = len(axes)
    admitted = tuple(w for i in range(1 << (width - 1)) if solver.solve(assumptions=units(axes, w := f"{i:0{width}b}")))
    return admitted + tuple(w.translate(FLIP) for w in reversed(admitted))


def replay(source, production):
    n, base, passing = enrollment(source)
    candidate, = passing
    case, = production["results"]
    expected = case["original_projection_certificate"]
    require(n == 39 and candidate["case_id"] == case["case_id"] and candidate["family"] == "AA", "This is not the released AA certificate")
    axes = tuple(expected["original_axes"])
    names = tuple(source["source_receipt"]["physical_name_for_original_index"])
    named_base = tuple(tuple(names[v] for v in k) for k in base)
    require(digest(named_base) == source["source_receipt"]["physical_roster_sha256"], "Original namespace changed during verification")
    short = (1, 15, 16, 18, 27)
    subword = "00010"
    named_axes = tuple(names[v] for v in axes)
    require(signed_word(sum(int(b) << v for v, b in zip(axes, expected["missing"], strict=True)), short) == subword,
            "The shorter obstruction does not refine the production word")
    confirmations = []
    with Glucose4(bootstrap_with=cnf(base)) as compact, Minisat22(bootstrap_with=cnf(named_base)) as physical:
        first, second = projected(compact, axes), projected(physical, named_axes)
        require(first == second and len(first) == 572, "The two solvers do not reproduce the disputed projection")
        require(expected["missing"] not in first and expected["complement"] not in first, "The independently rebuilt panel permits the disputed pair")
        for orient in (subword, subword.translate(FLIP)):
            require(not compact.solve(assumptions=units(short, orient)) and not physical.solve(assumptions=units(tuple(names[v] for v in short), orient)),
                    "The short forbidden word is possible")
            for j, gone in enumerate(short):
                rest = short[:j] + short[j + 1:]
                w = orient[:j] + orient[j + 1:]
                require(compact.solve(assumptions=units(rest, w)), "The shorter word has no witness")
                state = complete(compact.get_model()) & ((1 << n) - 1)
                require(realizes(base, state) and signed_word(state, rest) == w, "The solver's shortened witness did not replay")
                confirmations.append({"word": orient, "forgotten_compact": gone, "forgotten_physical": names[gone],
                                      "remaining_word": w, "complete_original_compact_hex": hex(state)})
    indices = (8, 9, 13, 19, 35)
    require(tuple(named_base[i] for i in indices) == ((4, 35, 63), (1, 33, 65), (4, 34, 65), (1, 34, 63), (4, 32, 61)),
            "The physical five-row proof does not bind this exact lower")
    return {"source_base_sha256": source["base_sha256"], "case_id": case["case_id"], "upstream_status": candidate["proper_original_projection_separate_diagnostic"],
            "original_axes_compact": axes, "original_axes_physical": named_axes, "allowed_words": len(first), "possible_words": 1 << len(axes),
            "signed_words": (expected["missing"], expected["complement"]), "short_compact_axes": short,
            "short_physical_axes": tuple(names[v] for v in short), "short_signed_words": (subword, subword.translate(FLIP)),
            "short_word_source_rows_zero_based": indices, "source_rows_compact": tuple(base[i] for i in indices),
            "source_rows_physical": tuple(named_base[i] for i in indices), "every_one_letter_forgetting": confirmations,
            "two_solver_table_agreement": True, "verification_solvers": ("Glucose4", "MiniSat22"), "native_upper_spellings_opened": 0}


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--screen", type=Path, required=True)
    ap.add_argument("--receipt", type=Path, required=True)
    args = ap.parse_args()
    print(json.dumps(replay(load(args.screen), load(args.receipt)), indent=2))
