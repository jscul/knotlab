"""Run native K1–K3 on the nine already certified intermediate candidates."""

import gzip
import json

from donors381 import DONORS, path as record_path
from obstruction381 import SCIENCE
from paired_reader import complete_original_ids
from records381 import HERE, read_at, require, save
from replay379 import native


def collect():
    all_rows = []
    for group in (0, 1, 2):
        path = HERE / f"group-{group}-refereed.json.gz"
        report = json.loads(gzip.decompress(path.read_bytes()))
        for row in report["N"]["trials"]:
            panel, local = row["panel"], row["raw"]
            signed = local["cohorts"]
            witnesses = {}
            for tag, cut in local["cuts"].items():
                witnesses[tag] = {"both_restore": cut["both_restore"], "exclusive_via_Q": cut["exclusive_via_Q"],
                                  "signed": cut["signed"]}
            opportunity = report["N"]["prefixes"][row["birth"] - report["stop"]["marks"]["M"]["birth"] - 1]
            require(opportunity["birth"] == row["birth"], "The compact exact reading is joined to the wrong physical age")
            canonical = native(panel["axes"], panel["after"], panel["slot"])
            all_rows.append({"group": group, "birth": row["birth"], "knot": row["knot"], "payer": row["payer"],
                             "holder": panel["holder"], "replaced_slot": panel["slot"], "reading": panel["axes"],
                             "missing": panel["losses"], "native_K1_K3": canonical, "both_signs_complete_inputs": signed,
                             "all_actual_ancestor_payments": opportunity["common_actual_payment"],
                             "all_necessary_Q_cuts_open": opportunity["all_restoring_Q_cuts_live"], "signed_literal_cuts": witnesses})
    require(len(all_rows) == 9 and sum(all(c["all_supports_survive"] for c in w["both_signs_complete_inputs"].values()) for w in all_rows) == 7,
            "Nine confirmed shapes and seven successful intact sibling cohorts are required for this evidence")
    strongest, = (r for r in all_rows if r["group"] == 2 and r["birth"] == 121)
    base = tuple(map(tuple, read_at(DONORS, record_path("donors", 2))["base"]))
    ledger = read_at(SCIENCE, record_path("intermediate", 2))
    d = ledger["markers"]["M"]
    formation = read_at(SCIENCE, record_path("formation", 2))["decision"]
    require(formation["birth"] == d, "The fixed nearest reading belongs to another source")
    cut = formation["D_index"]
    born = tuple(map(tuple, ledger["births"][:strongest["birth"]]))
    before = base + born[:-1]
    omit_D = base[:cut] + base[cut + 1:] + born
    complete = {}
    for sign in strongest["missing"]:
        intact = complete_original_ids(before, strongest["reading"], sign)
        returned = complete_original_ids(omit_D, strongest["reading"], sign)
        require(len(intact) == 2 and signed_disjoint(strongest, sign) and not intact.intersection(returned),
                "The exact D-only nearest case no longer has its signed exclusive scope")
        complete[sign] = {"intact_supports": list(map(hex, sorted(intact))), "separately_D_omitted_returns": list(map(hex, sorted(returned)))}
    return {"exact_complementary_loss_pairs": len(all_rows), "literal_signs": 2 * len(all_rows), "calibrated_native_checks": all_rows,
            "D_only_near_case_complete_originals": complete}


def signed_disjoint(closest, sign):
    literal = closest["signed_literal_cuts"]
    return bool(literal["omit_D"]["exclusive_via_Q"] and literal["omit_D"]["signed"][sign]["possible"]
                and not literal["omit_M_K"]["signed"][sign]["possible"] and not literal["omit_J"]["signed"][sign]["possible"])


if __name__ == "__main__":
    print(save("nine_candidates.json.gz", collect(), compressed=True))
