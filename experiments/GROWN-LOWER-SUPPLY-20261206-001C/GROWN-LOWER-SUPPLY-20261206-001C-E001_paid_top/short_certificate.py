"""Audit the four-original obstruction nominated on the sealed 51-name roster."""

from argparse import ArgumentParser
import gzip
import json
from pathlib import Path

from pysat.solvers import Glucose4

from readout import cnf, complete, units
from role_menu import FLIP, digest, enrollment, realizes, require, signed_word


def load(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def audit(screen, coded):
    n, base, _ = enrollment(screen)
    indices = (69, 86)
    physical = tuple(screen["source_receipt"]["physical_name_for_original_index"])
    require(digest(tuple(tuple(physical[v] for v in k) for k in base)) == screen["source_receipt"]["physical_roster_sha256"],
            "The compact-to-original map changes the source roster")
    rows = tuple(tuple(physical[v] for v in base[i]) for i in indices)
    require(rows == ((7, 34, 67), (6, 27, 67)), "The frozen original knots differ from the nominated obstruction")
    axes = tuple(physical.index(v) for v in (6, 7, 27, 34))
    hidden = physical.index(67)
    word = "1010"
    require(all(set(axes) <= set(row["original_projection_certificate"]["original_axes"]) for row in coded["results"]),
            "A tested original panel does not contain the shorter subword")
    mask = (1 << n) - 1
    witnesses = []
    with Glucose4(bootstrap_with=cnf(base)) as solver:
        for signed in (word, word.translate(FLIP)):
            require(not solver.solve(assumptions=units(axes, signed)), "The nominated signed subword is possible on the native lower")
            for i, dropped in enumerate(axes):
                remain = axes[:i] + axes[i + 1:]
                shortened = signed[:i] + signed[i + 1:]
                require(solver.solve(assumptions=units(remain, shortened)), "One shorter subword is also absent")
                witness = complete(solver.get_model()) & mask
                require(realizes(base, witness) and signed_word(witness, remain) == shortened, "The shorter subword witness did not replay")
                witnesses.append({"sign": signed, "forgotten_compact": dropped, "forgotten_physical": physical[dropped],
                                  "surviving_subword": shortened, "complete_original_compact_hex": hex(witness)})
    return {"lower_roster": screen["base_sha256"], "all_tested_panels_covered": len(coded["results"]),
            "original_axes_physical": (6, 7, 27, 34), "original_axes_compact": axes, "words": (word, word.translate(FLIP)),
            "original_knots_zero_based": indices, "knots_physical": rows, "knots_compact": tuple(base[i] for i in indices),
            "oppositely_forced_name_physical": 67, "oppositely_forced_name_compact": hidden,
            "all_one_name_forgettings_have_witnesses": witnesses, "verification_solver": "Glucose4", "new_growth_draws": 0}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--screen", required=True, type=Path)
    parser.add_argument("--receipt", required=True, type=Path)
    ns = parser.parse_args()
    print(json.dumps(audit(load(ns.screen), load(ns.receipt)), indent=2))
