"""Verify the first eligible physical reading after K."""

from collections import Counter
from itertools import product

from payment381 import Ancestry, exact_paid_read, matched_N
from chronology370 import names
from paired_reader import independent_loss, cut_rosters
from relations370 import FLIP, Project, digest, require, shape


ANCESTORS = ("intact", "requested_intact", "omit_M", "omit_K", "omit_M_K", "omit_D", "omit_J")
RESTORES = ("omit_M_K", "omit_D", "omit_J")


def source_flags(base, births, source, repeated):
    projections = {}
    for label, (stage, _) in cut_rosters(base, births, len(births), source, repeated).items():
        with Project(stage) as s:
            signs = {w: s.obtain(source["axes"], w) for w in source["forbidden"]}
        require((signs[source["forbidden"][0]] is None) == (signs[source["forbidden"][1]] is None),
                "The old source availability disagrees under complementation")
        projections[label] = {w: hex(v) if v is not None else None for w, v in signs.items()}
    return projections


def ancestry_before_K(base, births, source):
    d, j = source["lower_index"], source["prior_introduction"]["birth"]
    examples = {"omit_D": base[:d] + base[d + 1:] + births, "omit_J": base + births[:j - 1] + births[j:]}
    observations = {}
    for label, roster in examples.items():
        with Project(roster) as p:
            observations[label] = {w: p.obtain(source["axes"], w) for w in source["forbidden"]}
    return {label: {w: hex(x) if x is not None else None for w, x in v.items()} for label, v in observations.items()}


def eligible_panels(before, new, axes):
    holders = sorted(v for v in new if v >= 27 and v in names(before) and v not in axes)
    measurements = []
    with Project(before) as a, Project(before + (new,)) as b:
        for h, slot in product(holders, range(4)):
            read = axes[:slot] + (h,) + axes[slot + 1:]
            prior, after = a.table(read), b.table(read)
            require(after.keys() <= prior.keys(), "A physical append creates an older projected word")
            lost = tuple(sorted(prior.keys() - after.keys()))
            require(set(lost) == {w.translate(FLIP) for w in lost}, "Both signs of an exact loss must disappear")
            full = (len(prior), len(after)) == (16, 14)
            require(not full or all(shape(after, 4).values()), "A proposed 16-to-14 reading fails finite K1–K3")
            measurements.append({"holder": h, "slot": slot, "axes": read, "before": tuple(prior), "after": tuple(after),
                                 "changed": len(lost), "losses": lost, "canonical": full})
    return measurements


def first_N(base, births, payers, source, repeated, root, *, reached_cap=96):
    m, k = source["birth"], repeated["birth"]
    require(0 < m < k < len(births) <= k + reached_cap, "The supplied intermediate search is outside the sealed window")
    funding = Ancestry(base, births[:m], source, root)
    trials, prefixes, counts, nearest = [], [], Counter(), {}
    closure, decision, comparators = {}, None, None
    for age, (law, draw) in enumerate(zip(births[m:], payers[m:], strict=True), m + 1):
        paid = funding.retain(age, law, draw, first_K=age == k)
        retained = births[:age]
        flags = (ancestry_before_K(base, retained, source) if age < k else source_flags(base, retained, source, repeated))
        for omission in RESTORES:
            if omission not in flags:
                continue
            open_now = all(v is not None for v in flags[omission].values())
            if not open_now and omission not in closure:
                closure[omission] = {"birth": age, "law": law, "source_Q_signs": flags[omission]}
            require(omission not in closure or not open_now, "A later written law has reopened a previously excluded source word")
        opportunity = all(paid["selected_comparisons"].get(label, {}).get("drew_actual") for label in ANCESTORS)
        all_live = all(label in flags and all(v is not None for v in flags[label].values()) for label in RESTORES)
        prefixes.append({"birth": age, "source_words": flags, "payment": paid["selected_comparisons"],
                         "common_actual_payment": opportunity if age > k else None, "all_restoring_Q_cuts_live": all_live if age > k else None})
        if age <= k:
            continue
        counts["accepted_after_K"] += 1
        counts["actual_payment_prefixes"] += opportunity
        counts["Q_live_prefixes"] += all_live
        counts["actual_payment_and_Q_live_prefixes"] += opportunity and all_live
        before = base + births[:age - 1]
        panels = eligible_panels(before, law, source["axes"])
        counts["direct_panels"] += len(panels)
        counts["direct_births"] += bool(panels)
        counts["changed_panels"] += sum(row["changed"] > 0 for row in panels)
        counts["canonical_panels"] += sum(row["canonical"] for row in panels)
        for panel in panels:
            if not panel["canonical"]:
                continue
            checked = independent_loss(base, births, age, source, repeated, panel, panel["losses"][0])
            row = {"birth": age, "payer": draw, "knot": law, "panel": panel, "raw": checked}
            trials.append(row)
            if not checked["raw_full_direct"]:
                row["status"] = "raw_reading_failed"
                nearest.setdefault("first_exact", row)
                continue
            counts["raw_complete"] += 1
            nearest.setdefault("first_raw_complete", row)
            tests = paid["selected_comparisons"]
            bad = [label for label in ANCESTORS if not tests[label].get("drew_actual")]
            row["ancestors_without_actual_payment"] = bad
            if bad:
                row["status"] = "ancestry_refused_or_used_other_payer"
                nearest.setdefault("first_ancestry_payment_failure", row)
                continue
            old_arms = funding.selected()
            signatures = exact_paid_read({label: old_arms[label].arm for label in ANCESTORS}, panel["axes"], panel["losses"],
                                         {"raw": None, "Q": (source["axes"], source["forbidden"])})
            for label in ANCESTORS:
                saw = signatures[label]["results"]
                goal = label in RESTORES
                require(saw["raw"]["possible"] == (list(panel["losses"]) if goal else []) and not saw["Q"]["possible"],
                        "A paid N comparison does not reproduce the exact separately restoring signs and Q reimposition")
            row["ancestry_exact_projection"] = signatures
            local, evidence = matched_N(before, law, draw, source, repeated, panel["axes"])
            row["local_fresh_pair"] = evidence
            if local is None:
                row["status"] = "fresh_pair_exhausted"
                nearest.setdefault("first_fresh_pair_exhaustion", row)
                continue
            n_names, signs = panel["axes"], panel["losses"]
            matched = exact_paid_read(local, n_names, signs, {"raw": None, "R": (n_names, signs)}, only_states=False)
            require(matched["fresh_true"]["results"]["raw"]["possible"] == list(panel["after"])
                    and matched["fresh_null"]["results"]["raw"]["possible"] == matched["omit_N"]["results"]["raw"]["possible"] == list(panel["before"])
                    and matched["fresh_null"]["results"]["R"]["possible"] == list(panel["after"]),
                    "The fresh N fork fails its full before/after comparison")
            row.update(status="enrolled_N", local_full_projection=matched)
            counts["paid_complete"] += 1
            if decision is None:
                decision = row
                comparators = ({name: value.clone() for name, value in old_arms.items()}, local)
        if decision:
            require(age == len(births), "The sealed N phase advances past an earlier qualifying intermediate")
            break
    require(decision is not None or len(births) == k + reached_cap, "N exhausts before the registered cap")
    why = None if decision else ("paid_or_fresh_failure" if counts["raw_complete"] else "no_raw_complete")
    return decision, comparators, {"totals": counts, "trials": trials, "nearest": nearest, "prefixes": prefixes,
                                   "first_Q_closure_on_literal_cuts": closure, "first_requested_D_pair": funding.request,
                                   "prepared_at_M": list(funding.prepared.values()), "frozen_D_at_N": funding.request if decision else None,
                                   "end_reason": why, "physical_terminal_sha256": digest(base + births)}
