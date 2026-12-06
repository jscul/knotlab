"""Test the single same-payer alternate at the fixed group-2 prefix."""

from records381 import check_tape, digest, read_at, require, save
from actual_comparison import taken_step
from chronology370 import native_pairs
from donors381 import DONORS, path, scheduled
from obstruction381 import SCIENCE
from payment381 import Ancestry, exact_paid_read
from relations370 import Project, literal_state
from source381 import first_M


GROUP = 2
AGE = 25
OFFER = (0, 21, 28)
DRAWN = (0, 21)


def verify():
    donor = read_at(DONORS, path("donors", GROUP))
    real = tuple(map(tuple, donor["base"]))
    formation = read_at(SCIENCE, path("formation", GROUP))
    repeat = read_at(SCIENCE, path("repeat", GROUP))
    b, p, clock = check_tape(real, formation, GROUP, scheduled(GROUP)[1], 64)
    _, actual_payers, actual_trace = check_tape(real, repeat, GROUP, scheduled(GROUP)[1], 64, formation)
    require(len(b) == AGE - 1 and repeat["terminal_birth"] == AGE and actual_payers[-1] == DRAWN
            and tuple(repeat["births"][-1]) == (0, 21, 22), "The fixed accepted origin or actual payer at birth 25 differs")
    source, roots, _ = first_M(real, b, p)
    require(source["birth"] == 24 and source["prior_introduction"]["birth"] == 20 and source["lower_law"] == (4, 13, 21)
            and source["axes"] == (3, 4, 18, 25) and source["forbidden"] == ("0110", "1001"),
            "The alternative uses a different marked source")
    ancestry = Ancestry(real, b, source, roots)
    paid_options = tuple(ancestry.prepared)
    require(paid_options == ((4, 21), (13, 21)), "The source-only D preparation starts with different unavailable payers")
    literal_donors = [i for i, law in enumerate(ancestry.literal_D) if set(DRAWN) < set(law)]
    triggered = DRAWN in paid_options and DRAWN not in native_pairs(ancestry.literal_D)
    require(ancestry.request is None and literal_donors and not triggered,
            "The alternative requests a new lower comparison despite a retained physical payer")
    q, signs = source["axes"], source["forbidden"]
    physical = real + b
    a = taken_step(physical, OFFER, DRAWN)
    with Project(physical) as before, Project(physical + (OFFER,)) as after:
        rows = {w: (before.obtain(q, w), after.obtain(q, w)) for w in signs}
    a["signed_original_Q_states_before_after"] = {
        w: {"before": None if x is None else literal_state(x, physical, q, w),
            "after": None if y is None else literal_state(y, physical + (OFFER,), q, w)}
        for w, (x, y) in rows.items()
    }
    checks = {"physical": a}
    for label in ("intact", "omit_M", "omit_D", "omit_J"):
        arm = ancestry.references[label].arm
        compared = arm.append(OFFER)
        step = taken_step(arm.paid, arm.names(OFFER), arm.names(DRAWN))
        panels = exact_paid_read({label: arm, label + "_hypothetical": compared}, q, signs, {"literal": None})
        checks[label] = step | {"pre_roster_sha256": digest(arm.paid), "hypothetical_roster_sha256": digest(compared.paid),
                                "all_paying_pairs_with_mapped_names": ancestry.references[label].choices(OFFER),
                                "signed_paid_projection_before_after": panels}
    require(all(not x["before"] and not x["after"] for x in a["signed_original_Q_states_before_after"].values()),
            "The intact physical stage changes the old forbidden pair")
    expected = {"intact": ([], []), "omit_M": (list(signs), []),
                "omit_D": (list(signs), list(signs)), "omit_J": (list(signs), list(signs))}
    for label, (before, after) in expected.items():
        tables = checks[label]["signed_paid_projection_before_after"]
        require(tables[label]["results"]["literal"]["possible"] == before
                and tables[label + "_hypothetical"]["results"]["literal"]["possible"] == after,
                "The proposed same-payer K has a different signed result in an exact paid comparison")
    return {"source_seals": {"donor": DONORS, "science": SCIENCE}, "group": GROUP, "sealed_start_birth": 24, "hypothetical_birth": AGE,
            "physical_before_sha256": clock["terminal_roster_sha256"], "observed_birth_25_sha256": actual_trace["terminal_roster_sha256"],
            "observed_offer": (0, 21, 22), "hypothetical_offer": OFFER, "same_physical_payer": DRAWN, "Q": q, "forbidden_words": signs,
            "source_missing_D_pairs": paid_options, "retained_literal_D_payer_donor_indices": literal_donors,
            "retained_literal_D_paying_knots": [ancestry.literal_D[i] for i in literal_donors], "new_D_trigger": triggered,
            "exact_paid_gate_and_signs": checks, "all_five_gate_legal": all(row["passes"] for row in checks.values()),
            "only_one_fixed_alternative": True, "physical_draws": 0, "last_fixed_birth_inspected": 25}


if __name__ == "__main__":
    checked = verify()
    print(save("same_pair_referee.json", checked))
    print({label: (row["passes"], row["payer"], row["donors"]) for label, row in checked["exact_paid_gate_and_signs"].items()})
