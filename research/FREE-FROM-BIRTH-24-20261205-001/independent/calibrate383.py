"""Exercise the new readers only on the closed predecessor and archived positives."""

from fixed383 import GROUP, MARK, PARENT_SEAL, ancestral_path, fixed, read_at, require, save
from calibrate381 import archived_transfer, checked_example, example_51, example_99
from intermediate381 import first_N
from mechanism383 import through_K
from payment381 import Ancestry
from read383 import proof_K
from relations370 import Project


def old_observed(root):
    actual = read_at(PARENT_SEAL, ancestral_path("intermediate", GROUP))
    born = tuple(map(tuple, actual["births"]))
    payers = tuple(tuple(a["held_pair"]) for a in actual["accepted_events"])
    repeated, proof = proof_K(born[:25], payers[:25])
    require(repeated["knot"] == (0, 21, 22) and not proof["first_K"]["complete_D_and_J_liveness"], "The archived group-2 K should close the J omission")
    observed = proof["first_K"]
    mechanistic = through_K(born[:25], repeated)
    first, _, census = first_N(root["base"], born, payers, root["source"], repeated, root["roots"])
    require(first is None and census["totals"]["canonical_panels"] == 5 and census["totals"]["Q_live_prefixes"] == 0,
            "The known original group-2 N exhaustion changes under replay")
    return {"K": observed, "mechanism": mechanistic, "N_counts": census["totals"]}


def same_pair_static(root):
    alternative = (0, 21, 28)
    pair = (0, 21)
    born, payers = root["births"] + (alternative,), root["payers"] + (pair,)
    choice, proof = proof_K(born, payers)
    require(choice["birth"] == 25 and proof["first_K"]["complete_D_and_J_liveness"] and proof["first_D_request"] is None,
            "The fixed alternative must repeat and leave each necessary Q word live without another D request")
    paid = Ancestry(root["base"], root["births"], root["source"], root["roots"])
    check = paid.retain(MARK + 1, alternative, pair, first_K=True)
    for tag, needed in (("intact", False), ("omit_M", False), ("omit_D", True), ("omit_J", True)):
        arm = paid.references[tag].arm
        require(check["selected_comparisons"][tag]["drew_actual"], "The calibrated alternative fails its exact previously held payer")
        with Project(arm.paid) as circuit:
            found = [circuit.obtain(arm.names(root["source"]["axes"]), w) is not None for w in root["source"]["forbidden"]]
        require(found == [needed, needed], "The paid altered-third check disagrees with the literal signed result")
    detail = through_K(born, choice)
    require(detail["first_later_incidence"]["birth"] == 25, "The fixed alternate closes before its new use of 28")
    return {"K": proof["first_K"], "actual_paid_history": check, "mechanism": detail}


if __name__ == "__main__":
    root = fixed()
    t51 = checked_example(example_51(), 22, 30)
    t99 = checked_example(example_99(), 18, 22)
    use114 = archived_transfer()["first_qualifying_transfer"]
    require(t51["N"]["birth"] == 51 and t99["N"]["birth"] == 99 and use114["physical_birth"] == 114,
            "The known intermediate and further uses fail exact positive calibration")
    note = {"old_prefix_archive": PARENT_SEAL, "register_inherited_D_b7": root["inherited_D_b7"],
            "sealed_actual_future": old_observed(root), "one_fixed_same_pair_alternate": same_pair_static(root),
            "archived_positives": {"N51": t51["N"], "N99": t99["N"], "former_transfer_114": use114}}
    print(save("calibration_referee.json.gz", note, compressed=True))
