"""Label the chronological viability of selected static interventions."""

from itertools import combinations
import sys

from visible_states import ROOT, PARENT_SEAL, read_at, require

sys.path.insert(0, str(ROOT/"research/REPAIR-QUARTET-24-20261205-001/independent"))
from finite import gate
sys.path.pop(0)


PREVIOUS = "research/INDIRECT-27-20261205-001/independent/sealed_reconciliation.json"


def run(base, births, offer, actual_pair, earlier_omission=None, lower_omission=None):
    inherited = read_at(PARENT_SEAL, PREVIOUS)
    prescribed = {row["birth"]: tuple(row["funding"]["paid_pair"]) for row in inherited["exact_chronology"]["actual_births"]}
    prescribed[27] = tuple(actual_pair)
    running = tuple(k for i, k in enumerate(base) if i != lower_omission)
    beginning = gate(running)
    rows = []
    if not beginning["passes"]:
        return {"omitted_original_birth_number": earlier_omission, "omitted_zero_based_starting_index": lower_omission,
                "initial_gate": beginning, "reached_rows": rows, "chronological_gate_and_some_pair_pass": False,
                "all_historical_pairs_still_pay": False}
    originally_paid = True
    for age, law in enumerate(births + (offer,), 1):
        if age == earlier_omission:
            continue
        seen = {v for knot in running for v in knot}
        new = set(law) - seen
        identity_legal = law not in running and (not new or new == {max(seen) + 1})
        payers = [pair for pair in combinations(law, 2) if any(set(pair) <= set(knot) for knot in running)] if identity_legal else []
        available = prescribed[age] in payers
        originally_paid &= available
        if not payers:
            rows.append({"original_birth": age, "law": law, "original_pair": prescribed[age], "payers": [],
                         "passes": False, "reason": "no_held_pair_or_wrong_name"})
            break
        running += (law,)
        held_stage = gate(running)
        rows.append({"original_birth": age, "law": law, "original_pair": prescribed[age], "original_pair_still_held": available,
                     "payers": payers, "passes": held_stage["passes"], "unconditioned_gate": held_stage})
        if not held_stage["passes"]:
            break
    planned = len(births) + 1 - (earlier_omission is not None)
    require(len(rows) <= planned, "A diagnostic recorded extra chronological births")
    possible = beginning["passes"] and len(rows) == planned and all(r["passes"] for r in rows)
    return {"diagnostic": "Literal retained law order with a payable alternative or the recorded payer where still available.",
            "omitted_original_birth_number": earlier_omission, "omitted_zero_based_starting_index": lower_omission,
            "initial_gate": beginning, "reached_rows": rows, "chronological_gate_and_some_pair_pass": possible,
            "all_historical_pairs_still_pay": possible and originally_paid}
