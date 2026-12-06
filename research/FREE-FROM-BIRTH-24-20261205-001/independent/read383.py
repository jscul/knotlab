"""Exact first K and literal source availability on the reached physical births."""

from fixed383 import MARK, fixed, require
from chronology370 import native_pairs
from intermediate381 import Ancestry, RESTORES, ancestry_before_K, source_flags
from relations370 import digest, mask, obeys
from source381 import first_K


def proof_K(births, payers):
    root = fixed()
    origin, source = root["base"], root["source"]
    require(births[:MARK] == root["births"] and payers[:MARK] == root["payers"] and MARK < len(births) <= MARK + 64,
            "The K search changes the old sealed prefix or exceeds the new 64-birth limit")
    chosen, proof = first_K(origin, births, source)
    funding = Ancestry(origin, births[:MARK], source, root["roots"])
    closures, latest, full = {}, {}, []
    for age, (law, drawn) in enumerate(zip(births[MARK:], payers[MARK:], strict=True), MARK + 1):
        first_here = chosen is not None and chosen["birth"] == age
        paid = funding.retain(age, law, drawn, first_K=first_here)
        flags = source_flags(origin, births[:age], source, chosen) if first_here else ancestry_before_K(origin, births[:age], source)
        full.append({"birth": age, "Q_signed_cut_models": flags, "actual_payment": paid["selected_comparisons"]})
        for tag, result in flags.items():
            if tag not in RESTORES:
                continue
            possible = all(v is not None for v in result.values())
            require(possible or all(v is None for v in result.values()), "A literal cut loses one complementary word")
            require(tag not in closures or not possible, "An append reopens a Q word on a fixed omitted roster")
            if possible:
                latest[tag] = result
                continue
            if tag not in closures:
                seq = latest.get(tag)
                if seq is None:
                    seq = ancestry_before_K(origin, births[:age - 1], source)[tag]
                require(all(v is not None and not obeys(int(v, 16), (mask(law),)) for v in seq.values()),
                        "The reported closing birth admits a preceding signed witness on its omitted roster")
                closures[tag] = {"birth": age, "physical_knot": law, "witnesses_immediately_before": seq, "signs_after": result}
    first = None
    if chosen:
        require(chosen["birth"] == len(births), "Any K that closes a required later reading must remain the actual first K")
        physical_payer = payers[-1]
        require(physical_payer in native_pairs(origin + births[:-1]), "The recorded K is unsupported by its own actually drawn pair")
        first = {"birth": chosen["birth"], "knot": chosen["knot"], "actual_payer": physical_payer,
                 "literal_signed_cuts": full[-1]["Q_signed_cut_models"], "fixed_at_birth": chosen["birth"],
                 "complete_D_and_J_liveness": all(all(full[-1]["Q_signed_cut_models"][k].values()) for k in ("omit_D", "omit_J"))}
    return chosen, {"first_K": first, "signed_M_omission_for_every_reached_age": proof,
                    "D_requests_prepared_at_M": list(funding.prepared.values()), "first_D_request": funding.request,
                    "known_closures_with_complete_before_states": closures, "actual_payers_and_literal_signs": full,
                    "physical_stage_sha256": digest(origin + births)}
