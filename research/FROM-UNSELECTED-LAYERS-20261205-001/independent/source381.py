"""Reconstruct the chronological M, D, J and first-K selection."""

from collections import Counter

import records381
from actual_comparison import paid_introduction
from audit_readings import exact_sources
from paid370 import PaidSourceAudit
from paired_reader import diagnostics_at_K, earliest_repeat
from relations370 import digest, require


def first_M(base, births, payers, *, reached_cap=64):
    require(0 < len(births) <= reached_cap, "M scoring must stay within its reached and registered prefix")
    attempts, totals, selected = [], Counter(), None
    root = None
    for raw in exact_sources(base, births, deep=True):
        m = raw["birth"]
        native = PaidSourceAudit(base, births[:m], payers[:m]) if not raw.get("fresh_third_preserves_every_old_state") else None
        totals["births"] += 1
        totals["canonical_Q"] += len(raw["formations"])
        for relation in sorted(raw["formations"], key=lambda x: (x["axes"], x["forbidden"][0])):
            axes, signs = relation["axes"], relation["forbidden"]
            totals["candidates"] += len(relation["starting_restorations"])
        for relation in sorted(raw["formations"], key=lambda x: (x["axes"], x["forbidden"][0])):
            axes, signs = relation["axes"], relation["forbidden"]
            founders = sorted(relation["prior_introductions"], key=lambda j: j["holder"])
            for idx in relation["starting_restorations"]:
                state = {"birth": m, "Q": axes, "Q_words": tuple(signs), "D_index": idx, "founders": []}
                attempts.append(state)
                if not any(f["both_restore"] for f in founders):
                    state["status"] = "J_raw_restore_failed" if founders else "no_earlier_grown_operand"
                    continue
                baseline = native.first_paid(axes, idx)
                state["baseline_status"] = "funded_comparison_source" if baseline["passes"] else baseline["status"]
                state["status"] = state["baseline_status"]
                if not baseline["passes"]:
                    continue
                for founder in founders:
                    row = {"birth": founder["birth"], "name": founder["holder"], "raw_passes": founder["both_restore"]}
                    state["founders"].append(row)
                    if not founder["both_restore"]:
                        continue
                    j = paid_introduction(base, births[:m], payers[:m], founder["birth"], record_steps=True)
                    row["status"] = ("funded_through_M" if j["passes"] else "retained_real_step_failed"
                                     if j["first_failure"]["role"] == "retained" else "inserted_step_failed")
                    if not j["passes"]:
                        row["first_failure"] = j["first_failure"]
                        continue
                    state["status"] = "enrolled_M"
                    selected = {"birth": m, "law": births[m - 1], "axes": axes, "forbidden": tuple(signs),
                                "lower_index": idx, "lower_law": base[idx], "prior_introduction": founder}
                    root = {"baseline": baseline, "J": j}
                    break
                if selected:
                    break
                state["status"] = "J_paid_restore_failed"
            if selected:
                break
        if selected:
            require(m == len(births), "An issued M prefix continues beyond its first eligible birth")
            break
    require(selected is not None or len(births) == reached_cap, "M apparently exhausts before the registered bound")
    return selected, root, {"counts": totals, "tried_in_order": attempts,
                            "selected": selected, "all_pre_target_births_sha256": digest(births)}


def first_K(base, births, source):
    repeated, trajectory = earliest_repeat(base, births, source)
    return repeated, {"chosen": repeated, "all_omitted_M_source_signs": trajectory,
                      "exact_at_K": diagnostics_at_K(base, births, source, repeated) if repeated else None}
