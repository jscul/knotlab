"""Reproduce the saved empty 39 readings and the two archived paid positives."""

from origin387 import MARK, R, REFERENCE, PRIOR_SEAL, WORDS, archived_tape, compare_archived_cohort, origin, read_at, require, save
from origin387 import source_cohorts
from calibrate385 import archive_roots
from read387 import candidate_histogram, measured
from relations370 import Project, held
from score385 import scan


def fixed_original_allows_44_alone(case):
    partner = case["origin_evidence"]["literal_complete_pairs_flipping_only_44"]["pre_source_incident_partner_pairs"]
    require(partner == ((6, 20),), "The prior incidences of the marked distinction changed")
    with Project(case["stage"][:-1]) as sat:
        for s in WORDS:
            require(all(sat.obtain(R, s, held((6, 20), two)) is None for two in ("00", "11")),
                    "A pre-loss state has equally signed partners and would not allow a literal solo flip of 44")
    return {"retained_partner_pair": partner[0], "signed_equal_partner_queries": 4,
            "all_pre_loss_complete_states_allow_a_single_44_flip": True}


def negative():
    case = origin()
    old, payers, raw_check = archived_tape(93)
    result = measured(case, old[MARK:], payers[MARK:])
    controls = read_at(PRIOR_SEAL, f"{REFERENCE}/evidence.json.gz")
    independent = result["separate_source_cohorts_by_birth"]
    # Replay the exact cohort identities from the independently reconstructed cut rosters.
    for recorded, measured_age in zip(controls["prefixes"], independent, strict=True):
        age = measured_age["birth"]
        require(recorded["birth"] == age, "The prior cohort is assigned to a different archived age")
        compare_archived_cohort(source_cohorts(case, old[:age]), recorded["signed"])
    require(len(old) == 93 and result["payment_denominators"]["all_eleven"] == 35
            and candidate_histogram(result) == {"16->16": 39} and result["first_eleven_winner"] is None
            and result["first_paid_failures"] == {}, "The saved 39 projected readings or 35 comparison births differ")
    return {"raw": raw_check, "tally": result["payment_denominators"], "histogram": candidate_histogram(result),
            "total_eligible_prefixes": result["conditions_by_holder_scope"]["post_mark"]["direct_births"],
            "source_complete_originals_reconciled_each_age": independent, "first_paid_failures": result["first_paid_failures"],
            "singleton_complete_state_flip": fixed_original_allows_44_alone(case)}


def positive():
    case = archive_roots()
    loc = "artifacts/FREE-TWO-GENERATION-20261205-001/FREE-TWO-GENERATION-20261205-001-E001_free/physical/group-1.json"
    saved = read_at("893320812319eeeca43a27f781730c11c1330d80", loc)
    suffix = tuple(map(tuple, saved["births"]))
    payers = tuple(tuple(x["held_pair"]) for x in saved["accepted_events"])
    result = scan(case, suffix, payers, enforce_stop=False)
    passed = [a for a in result["exact_rows"] if a["conditions"]["joint_raw"] and all(a["all_paid_at_candidate"].values())]
    require([a["birth"] for a in passed] == [107, 114]
            and all(len(r["all_paid_at_candidate"]) == 11 and all(x["counts"] == {"same_h": 32} for x in r["same_original_h"].values())
                    for r in passed), "The archived combined positive calibrations no longer pass all eleven histories")
    return passed


if __name__ == "__main__":
    claims = {"archived_birth_58_saved_suffix": negative(), "archived_birth_99_paid_107_and_114": positive(), "no_fresh_proposals": True}
    print(save("calibration_referee.json.gz", claims, compressed=True))
    print(claims["archived_birth_58_saved_suffix"]["histogram"], [row["birth"] for row in claims["archived_birth_99_paid_107_and_114"]])
