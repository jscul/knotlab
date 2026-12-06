"""Check the exact old-state supports and bind the finite input to the proof."""

from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import subprocess

import source


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FINITE = HERE.parent.relative_to(ROOT) / "finite"
SCREEN = "3ca1a2db8a65f1dc6d91cfe3adbc53e63217fc10"
TWENTY = "a91ecbde6af4de303c7931a7517f0e922d618ce2"


def certificate(seal, filename):
    path = FINITE / filename
    data = subprocess.check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    return json.loads(gzip.decompress(data)), {
        "seal": seal, "path": str(path), "sha256": sha256(data).hexdigest()
    }


def exact_older_support():
    data = (HERE / "source.json.gz").read_bytes()
    earlier = json.loads(gzip.decompress(data))
    base, events = source.sealed_input()
    writes, holder = source.actual(base, events, (55, 57))
    real, _, _, arms = source.replay(base, writes, holder)
    source.require(source.digest(real) == earlier["physical_sha256"], "Unexpected initial roster")
    rows = {}
    for t in "01":
        allowed = t * 3 + source.complement(t)
        rows[t] = {}
        for role, initial in earlier["signs"][t]["cuts"].items():
            stage = arms[role][0]
            checks = {}
            with source.solver(stage) as solver:
                for y in source.YS:
                    names = source.CURRENT + (source.A, y)
                    word = allowed + t * 2
                    feasible = solver.solve(assumptions=source.pins(names, word))
                    source.require(not feasible, "The normal old holder permits a first odd departure")
                    checks[str(y)] = {"names": names, "word": word, "satisfiable": feasible}
            rows[t][role] = {
                "normal_holder_queries": checks,
                "complete_originals_in_restoring_sector": len(initial["restored"]),
                "registered_complete_original_mates": len(initial["intact_mates"]),
            }
    return {
        "source_receipt_sha256": sha256(data).hexdigest(),
        "physical_sha256": source.digest(real),
        "retained_names": source.RETAINED,
        "rows": rows,
    }


def obstruction(stage, base_count):
    names = (23, 35, 36, 45, 46)
    knots = ((23, 35, 36), (36, 45, 46), (35, 45, 46))
    read = (23, 45, 46)
    source.require(list(knots[0]) in stage and list(read) not in stage, "Old obstruction does not match")
    tables = {}
    for omitted in (None, 0, 1, 2):
        cells = {}
        for bits in product("01", repeat=len(names)):
            assignment = dict(zip(names, bits, strict=True))
            if all(index == omitted or len({assignment[v] for v in law}) == 2
                   for index, law in enumerate(knots)):
                word = "".join(assignment[v] for v in read)
                cells.setdefault(word, "".join(bits))
        key = "intact" if omitted is None else "omit_" + str(omitted)
        expected = 6 if omitted is None else 8
        source.require(len(cells) == expected, "Wrong abstract three-law projection")
        source.require(("011" in cells) == (omitted is not None)
                       and ("100" in cells) == (omitted is not None), "Wrong lost sign")
        tables[key] = cells
    return {
        "full_assignment_order": names, "knots": knots, "projection": read,
        "old_knot_birth": stage.index(list(knots[0])) + 1 - base_count,
        "abstract_tables": tables,
    }


def finite_inputs():
    short, short_ref = certificate(SCREEN, "screen.json.gz")
    full, full_ref = certificate(TWENTY, "twenty.json.gz")
    rows = []
    for row in short["short_results"]:
        broken = row["first_break"]
        if row["rule"][1] == 35:
            source.require(broken["at"] == "closing" and broken["birth"] == 60, "Wrong first failure")
            source.require(broken["roles"]["physical"]["missing_triple"] == [23, 45, 46]
                           and broken["roles"]["physical"]["missing_word"] == "011", "Wrong obstruction")
        else:
            source.require(broken is None and row["completed_and_enrolled"] == 4, "Wrong finite short case")
        rows.append({"rule": row["rule"], "complete": row["completed_and_enrolled"],
                     "refused_compact_birth": None if broken is None else broken["birth"]})
    selected, = full["cases"]
    source.require(selected["rule"] == [40, 28] and selected["completed_and_enrolled"] == 20,
                   "The all-length claim needs a complete long inventory")
    checks = 0
    for j, step in enumerate(selected["steps"], 1):
        expected = 9 + 3 * (j - 1)
        for kind in ("introduction", "closing"):
            actual = step[kind]
            source.require(actual["passes"] and len(actual["checks"]) == expected, "Paid prefix missing")
            checks += len(actual["checks"])
        fork = step["newest_fork"]
        source.require(fork["eligible_anchors"] == 80 and fork["selection"]["rank"] == 1
                       and fork["selection"]["anchors"] == [0, 9], "Ranked enrollment changed")
        source.require(step["reading"]["strict_all_mates_pass"]
                       and step["enrolled_roles"] == expected + 3, "Incomplete final read or enrollment")
    return {
        "short_reference": short_ref, "full_reference": full_ref, "short": rows,
        "selected": selected["rule"], "paid_real_writes": checks,
        "terminal_roles": len(selected["endpoint"]["layouts"]), "final_compact_birth": selected["ending_birth"],
        "lawful_anchor_at_all_20": [0, 9],
        "obstruction": obstruction(short["source"]["stage"], len(short["source"]["base"])),
    }


if __name__ == "__main__":
    receipt = {"older_support": exact_older_support(), "finite_inputs": finite_inputs()}
    print(json.dumps(receipt, indent=2, sort_keys=True))
