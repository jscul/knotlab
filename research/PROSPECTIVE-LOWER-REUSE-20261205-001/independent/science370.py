"""Independent chronological source choice and signed later-loss referee."""

from collections import Counter
from itertools import combinations

from chronology370 import names
from paid370 import PaidSourceAudit, grow_comparison, matched_endpoint
from relations370 import (FLIP, Glucose4, Project, alphabet, clauses, digest, held, literal_state, mask, obeys, raw_cut,
                          require, same_input_pair, shape, source_lower_effect, word)
from source370 import new_quartets


ORIGINALS = tuple(range(27))
OLD_MASK = (1 << len(ORIGINALS)) - 1
WORDS = alphabet(4)


def accepted_payers(events, births):
    require(len(events) == len(births), "Accepted offers and births have different lengths")
    out = []
    for age, (event, law) in enumerate(zip(events, births, strict=True), 1):
        pair = tuple(event["held_pair"])
        require(event["birth"] == age and tuple(event["knot"]) == law and set(pair) < set(law),
                "The payed chronology changes an exact accepted offer or its payer")
        out.append(pair)
    return tuple(out)


def first_enrollment(base, births, payers):
    require(len(births) <= 64 and len(births) == len(payers), "Formation search goes beyond the sealed accepted-birth boundary")
    formed, attempted, summaries, winner = [], [], [], None
    for age, law in enumerate(births, 1):
        before = base + births[:age - 1]
        actual = new_quartets(before, law, ORIGINALS)
        stage_summary = {k: v for k, v in actual.items() if k != "rows"}
        stage_summary.update(birth=age, raw_formations=len(actual["rows"]), lower_releases=0)
        summaries.append(stage_summary)
        lower_candidates = []
        for row in actual["rows"]:
            q, lost = row["axes"], row["forbidden"]
            releases = source_lower_effect(base, births, age, q, lost, range(len(base)))
            lower_ids = [i for i, cut in releases.items() if cut["both_restored"]]
            stage_summary["lower_releases"] += len(lower_ids)
            formed.append({"birth": age, "law": law, **row, "all_actual_starting_indices": lower_ids})
            lower_candidates.extend((q, lost, i, releases[i]) for i in lower_ids)
        if not lower_candidates:
            continue
        checks = PaidSourceAudit(base, births[:age], payers[:age])
        for q, lost, idx, witness in lower_candidates:
            paid = checks.first_paid(q, idx)
            result = {"birth": age, "law": law, "axes": q, "forbidden": lost,
                      "lower_index": idx, "lower_law": base[idx], "actual_lower": witness, "paid": paid}
            attempted.append(result)
            if paid["passes"]:
                require(age == len(births), "A funded source occurred earlier than the issued enrollment stop")
                winner = result
                break
        if winner is not None:
            break
    require(winner is not None or len(births) == 64, "Enrollment closes before finding a paid source or reaching 64")
    return {"all_earlier_births": summaries, "all_formations": formed, "chronological_paid_attempts": attempted, "selected": winner,
            "raw_formation_count": len(formed), "raw_lower_qualified_count": sum(len(r["all_actual_starting_indices"]) for r in formed)}


def complete_inputs(before, after, axes, lost, slot):
    """Block the original projection alone and verify each exact sibling at the same original."""
    sibling = lost[:slot] + lost[slot].translate(FLIP) + lost[slot + 1:]
    scope = mask(names(before))
    supported, survivors, alternate, gone = {}, {}, {}, {}
    with Glucose4(bootstrap_with=clauses(before)) as source, Project(after) as target:
        wanted = held(axes, lost)
        require(target.obtain(axes, lost) is None, "The target word was not lost in the actual signed roster")
        while source.solve(assumptions=wanted):
            raw = sum(1 << (v - 1) for v in source.get_model() if v > 0) & scope
            u = raw & OLD_MASK
            require(u not in supported, "Projection blocking enumerated the same original input twice")
            supported[u] = literal_state(raw, before, axes, lost)
            fixed = held(ORIGINALS, word(u, ORIGINALS))
            source.add_clause([-v for v in fixed])
            available = target.obtain((), "", fixed)
            opposite = target.obtain(axes, sibling, fixed)
            require((available is None) == (opposite is None), "A prescribed complete surviving input lost both grown values on fixed originals")
            if available is None:
                gone[u] = hex(raw)
            else:
                survivors[u] = hex(available)
                alternate[u] = literal_state(opposite, after, axes, sibling)
    require(supported and len(supported) == len(gone) + len(survivors), "The exact lost cohort has inconsistent denominator or partition")
    return {"lost": lost, "sibling": sibling, "inputs_before": len(supported), "surviving_inputs": len(survivors),
            "erased_inputs": len(gone), "before_originals_sha256": digest(sorted(supported)), "surviving_originals_sha256": digest(sorted(survivors)),
            "representative_unchanged_input": next(({"original_hex": hex(u), "pre": supported[u], "post": alternate[u]} for u in sorted(survivors)), None),
            "representative_erased_input": next(({"original_hex": hex(u), "pre": gone[u]} for u in sorted(gone)), None),
            "all_supports_survive": len(supported) == len(survivors)}


def exact_later_loss(base, births, age, source, axes, representative, slot, before, after):
    old, forbidden = source["axes"], source["forbidden"]
    signs = [representative, representative.translate(FLIP)]
    source_idx, d_idx = source["birth"] - 1, source["lower_index"]
    physical = base + births[:age]
    laws_by_cut = {"omit_M": (base + births[:source_idx] + births[source_idx + 1:age], births[source_idx]),
                   "omit_starting": (base[:d_idx] + base[d_idx + 1:] + births[:age], base[d_idx])}
    hits = {key: raw_cut(old, forbidden, axes, signs, law, stage) for key, (stage, law) in laws_by_cut.items()}
    cohort = {w: complete_inputs(physical[:-1], physical, axes, w, slot) for w in signs}
    opener, counterpart = (cohort[w] for w in signs)
    count_keys = ("inputs_before", "surviving_inputs", "erased_inputs")
    require(all(opener[k] == counterpart[k] for k in count_keys), "Exact original counts are not complement paired")
    for value, table in cohort.items():
        witness = same_input_pair(physical[:-1], physical, ORIGINALS, axes, value, table["sibling"])
        require(bool(witness["same_retained_values_and_opposite_holder"]) == bool(table["surviving_inputs"]),
                "A twin-copy SAT check disagrees with exact projected inputs")
    h = axes[slot]
    law = births[age - 1]
    new_canonical = len(before) == 16 and len(after) == 14 and all(shape(after, 4).values())
    pay_eligible = all(v["only_via_old_relation"] for v in hits.values()) and all(r["surviving_inputs"] for r in cohort.values())
    return {"birth": age, "law": law, "axes": axes, "holder": h, "slot": slot, "signed_loss": signs, "signed_cuts": hits,
            "exact_input_cohorts": cohort, "new_canonical_16_to_14": new_canonical, "holder_in_actual_offer": h in law,
            "all_survive_on_both_signs": all(r["all_supports_survive"] for r in cohort.values()),
            "raw_strict_and_same_input": pay_eligible}


def replay_later(base, births, payers, enrollment, *, reached_complete):
    first = enrollment["birth"]
    source = enrollment["axes"]
    require(0 < first < len(births) <= first + 96 and len(births) == len(payers), "Later evidence extends beyond the source's own continuation clock")
    rows, losses, winner = [], [], None
    totals = Counter()
    for age, law in enumerate(births[first:], first + 1):
        before, after = base + births[:age - 1], base + births[:age]
        older = names(before)
        fresh = set(law) - older
        ready = sorted(older - set(ORIGINALS))
        totals["accepted_births"] += 1
        if fresh:
            require(len(fresh) == 1, "A fresh actual birth introduced more than one name")
            totals["fresh_births"] += 1
        examined = []
        raw_cases = []
        with Project(before) as p, Project(after) as q:
            for holder in ready:
                for slot in range(4):
                    axes = source[:slot] + (holder,) + source[slot + 1:]
                    pre, post = list(p.table(axes)), list(q.table(axes))
                    require(set(post) <= set(pre) and (not fresh or pre == post), "A fresh third changed an older word or a new law added a choice")
                    newly = [w for w in pre if w not in post and w[0] == "0"]
                    examined.append({"holder": holder, "slot": slot, "axes": axes, "before": pre, "after": post, "newly_lost_representatives": newly})
                    for w in newly:
                        case = exact_later_loss(base, births, age, enrollment, axes, w, slot, pre, post)
                        raw_cases.append(case)
        for case in raw_cases:
            cuts = case["signed_cuts"]
            totals["lost_complementary_pairs"] += 1
            totals["direct_holder_losses"] += case["holder_in_actual_offer"]
            totals["new_canonical_losses"] += case["new_canonical_16_to_14"]
            striking = sum(c["both_restore"] for c in cuts.values())
            exclusive = sum(c["only_via_old_relation"] for c in cuts.values())
            totals[f"{striking}_restoring_cuts"] += 1
            totals[f"{exclusive}_exclusive_restoring_cuts"] += 1
            totals["raw_strict_with_surviving_signed_inputs"] += case["raw_strict_and_same_input"]
            losses.append(case)
        totals["all_later_readings"] += len(examined)
        rows.append({"birth": age, "law": law, "fresh": sorted(fresh), "historical_holder_count": len(ready), "readings": examined})
        for case in raw_cases:
            if not case["raw_strict_and_same_input"]:
                continue
            compared = grow_comparison(enrollment["paid"], births[first:age], payers[first:age], first)
            case["paid_comparison"] = compared
            if not compared["passes"]:
                continue
            totals["passed_controlled_uses_including_weaker"] += 1
            raw_models = {cut: {w: r["any_witness"] for w, r in record["signed"].items()} for cut, record in case["signed_cuts"].items()}
            case["paid_matched_tables_and_states"] = matched_endpoint(enrollment["paid"], compared, case["axes"], source,
                                                                      enrollment["forbidden"], case["signed_loss"], raw_models)
            if case["holder_in_actual_offer"] and case["new_canonical_16_to_14"] and case["all_survive_on_both_signs"]:
                require(age == len(births), "The same raw ordered tape passes the strong stop at an earlier birth")
                winner = case
                break
        if winner is not None:
            break
    if reached_complete:
        require(winner is not None or len(births) == first + 96, "An enrolled history stopped before the strong success or its full continuation cap")
    return {"source_birth": first, "terminal_birth": len(births), "counts": dict(totals), "later_prefixes": rows, "all_losses": losses, "first_full_repeat": winner}
