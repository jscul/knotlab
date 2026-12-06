"""Exact candidate and comparison checks on a sealed continuation."""

from collections import Counter
from itertools import product

from origin385 import require
from chronology370 import names
from original_domain import originals
from paired_reader import cut_rosters
from payment381 import exact_paid_read
from replay379 import native
from relations370 import FLIP, Project, blocked, held, literal_state, mask, obeys, word
from transfer381 import ORIGINALS, ORIGINAL_MASK, complete_input_classes


REQUIRED = ("physical", "bare_K", "framed_true", "framed_neutral", "requested_intact", "omit_D", "omit_J")
LABELS = {"physical": "intact", "framed_true": "intact", "intact_ancestor": "intact", "requested_intact": "intact",
          "bare_K": "immediate", "framed_neutral": "immediate", "older_omit_K": "omit_K",
          "omit_M": "omit_M", "omit_M_K": "omit_M_K", "omit_J": "omit_J", "omit_D": "omit_D"}


def omitted_rosters(case, births):
    lower = case["base"]
    absolute, mark = len(births), len(case["births"])
    current = lower + births
    panes = cut_rosters(lower, births, absolute, case["source"], case["repeated"])
    panes["immediate"] = (lower + births[:mark - 1] + births[mark:], (births[mark - 1],))
    return current, panes


def cuts_read(panes, measured, signs, r, q, filters):
    rows = {}
    for label, (now, erased) in panes.items():
        rounds = {}
        for mode, restriction in filters.items():
            states = {}
            with Project(now, blocked(*restriction) if restriction else ()) as read:
                for s in signs:
                    model = read.obtain(measured, s)
                    if model is None:
                        continue
                    omitted = [law for law in erased if not obeys(model, (mask(law),))]
                    require(omitted and (restriction is None or word(model, restriction[0]) not in restriction[1]),
                            "A reported state survives the physical omissions or violates the applied source reimposition")
                    states[s] = {"full_state": literal_state(model, now, measured, s), "Q": word(model, q), "R": word(model, r),
                                 "omitted_violation": omitted, "original": hex(model & ORIGINAL_MASK)}
            require(len(states) in (0, 2), "A fixed signed omission lacks the complementary result")
            rounds[mode] = states
        returned = len(rounds["open"]) == 2
        rows[label] = {"signed": rounds, "both_return": returned, "only_R": returned and not rounds["R"], "only_Q": returned and not rounds["Q"]}
    return rows


def same_current_holder(omitted, intact, target, slot, signs, retained_grown):
    """Check the same complete original and the returning h, keeping no unobserved name fixed."""
    h = target[slot]
    g_slot = target.index(retained_grown)
    result = {}
    for s in signs:
        with Project(omitted) as released, Project(intact) as actual:
            complete_words = originals(released, target, s)
            cohorts = {}
            domains = {}
            force_reversed = []
            explicit = None
            for u, model in sorted(complete_words.items()):
                pins = held(ORIGINALS, word(u, ORIGINALS))
                old_h, old_g = s[slot], s[g_slot]
                possible = {"".join(a): m for a in product("01", repeat=2)
                            if (m := actual.obtain((retained_grown, h), "".join(a), pins)) is not None}
                domains[u] = tuple(possible)
                same_h = possible.get(old_g.translate(FLIP) + old_h)
                require(old_g + old_h not in possible, "An intact model returns the excluded complete target on the same original")
                cohorts[u] = "same_h" if same_h is not None else "only_other_h" if possible else "erased"
                if possible and all(a[0] != old_g for a in possible):
                    force_reversed.append(u)
                if same_h is not None:
                    require(same_h & ORIGINAL_MASK == u and word(same_h, (retained_grown,)) != old_g
                            and all(word(m, ORIGINALS) == word(u, ORIGINALS) for m in possible.values()),
                            "An intact original with fixed h failed to keep the original word and reverse the retained grown distinction")
                    if explicit is None:
                        explicit = {"original": hex(u), "released_state": literal_state(model, omitted, target, s),
                                    "intact_state": hex(same_h), "intact_target": word(same_h, target),
                                    "old_g_and_h": old_g + old_h, "new_g_and_h": word(same_h, (retained_grown, h))}
        result[s] = {"returning_originals": len(cohorts), "counts": Counter(cohorts.values()),
                     "originals_and_status": {hex(u): c for u, c in cohorts.items()}, "first_same_original_fixed_h_pair": explicit,
                     "force_retained_grown_to_reverse_with_h_released": [hex(u) for u in force_reversed],
                     "allowed_intact_grown_pair_by_original": {hex(u): v for u, v in domains.items()}}
    a, b = signs
    require({int(u, 16) ^ ORIGINAL_MASK: k for u, k in result[a]["originals_and_status"].items()} == {
                int(u, 16): r for u, r in result[b]["originals_and_status"].items()},
            "The signed original-fixed h comparisons are not complementary")
    return result


def restored_originals(panes, measured, signs):
    rows = {}
    for label in ("immediate", "omit_D", "omit_J"):
        stage, removed = panes[label]
        with Project(stage) as lookup:
            rows[label] = {s: {hex(u): literal_state(model, stage, measured, s, removed[0])
                               for u, model in sorted(originals(lookup, measured, s).items())} for s in signs}
        first, last = [set(ledger) for ledger in rows[label].values()]
        require({hex(int(key, 16) ^ ORIGINAL_MASK) for key in first} == last,
                "A signed complete restoration list fails complement")
    return rows


def checked_candidate(case, births, payer, h, slot, before_words, after_words, born_at, paid):
    target = case["R"][:slot] + (h,) + case["R"][slot + 1:]
    lost = tuple(sorted(set(before_words) - set(after_words)))
    q, q_words = case["source"]["axes"], case["source"]["forbidden"]
    r, r_words = case["R"], case["R_words"]
    current, panes = omitted_rosters(case, births)
    require(len(lost) == 2 and lost[0].translate(FLIP) == lost[1], "A proposed primary word pair fails complement")
    filters = {"open": None, "Q": (q, q_words), "R": (r, r_words)}
    cuts = cuts_read(panes, target, lost, r, q, filters)
    cut_originals = restored_originals(panes, target, lost)
    keeping = complete_input_classes(current[:-1], current, target, lost, slot, case["retained_grown"])
    siblings = all(x["same_fixed_sibling_for_all"] for x in keeping.values())
    restored = same_current_holder(panes["immediate"][0], current, target, slot, lost, case["retained_grown"])
    require(all(restored[s]["originals_and_status"].keys() == cut_originals["immediate"][s].keys() for s in lost),
            "Two exact scans give different complete originals in the immediate omission")
    some_fixed_h = all(x["counts"]["same_h"] > 0 for x in restored.values())
    local = cuts["immediate"]["only_R"] and some_fixed_h
    ancestral = all(cuts[label]["only_Q"] for label in ("omit_D", "omit_J"))
    payable = {label: paid[label].first_failure is None for label in paid}
    paid_words = {}
    for label, branch in paid.items():
        if not payable[label]:
            continue
        expected = LABELS[label]
        require(branch.arm.bare == (current if expected == "intact" else panes[expected][0]),
                "A tested paid comparison retains the wrong real laws")
        paid_words[label] = branch.arm
    paid_exact = exact_paid_read(paid_words, target, lost, filters)
    for label, row in paid_exact.items():
        for name, projection in row["results"].items():
            expected = LABELS[label]
            signature = [] if expected == "intact" else sorted(cuts[expected]["signed"][name])
            require(projection["possible"] == signature, "An executable matched comparison changes an exact signed target projection")
    status = {"intact_siblings": siblings, "local_signed": cuts["immediate"]["only_R"], "same_original_same_h_each_sign": some_fixed_h,
              "local_with_h_fixed": local, "lower_only_via_Q": cuts["omit_D"]["only_Q"], "introducing_only_via_Q": cuts["omit_J"]["only_Q"],
              "both_older": ancestral, "all_required_actual_pairs": all(payable[label] for label in REQUIRED)}
    status["joint_raw"] = siblings and local and ancestral
    status["joint_paid"] = status["joint_raw"] and status["all_required_actual_pairs"]
    return {"birth": len(births), "knot": births[-1], "payer": payer, "holder": h, "holder_birth": born_at, "slot": slot, "axes": target,
            "lost": lost, "before": tuple(before_words), "after": tuple(after_words), "native_K1_K3": native(target, after_words, slot),
            "conditions": status, "complete_intact_sibling_cohorts": keeping, "literal_cuts": cuts, "same_original_h": restored,
            "literal_complete_original_restorations": cut_originals,
            "all_paid_at_candidate": payable, "paid_exact_signed_words": paid_exact}


def born_clock(base, births):
    settled = names(base)
    out = {}
    for age, e in enumerate(births, 1):
        novel = set(e) - settled
        require(novel <= {len(settled)}, "A physical law changes the prescribed fresh-name clock")
        out.update({v: age for v in novel})
        settled.update(novel)
    return out


def source_liveness(case, births):
    _, panes = omitted_rosters(case, births)
    q, r = case["source"], case["R"]
    groups = {"immediate_R": ("immediate", r, case["R_words"]),
              "D_Q": ("omit_D", q["axes"], q["forbidden"]), "J_Q": ("omit_J", q["axes"], q["forbidden"]),
              "joint_MK_Q": ("omit_M_K", q["axes"], q["forbidden"])}
    out = {}
    for label, (branch, axes, excluded) in groups.items():
        with Project(panes[branch][0]) as read:
            both = tuple(w for w in excluded if read.obtain(axes, w) is not None)
        require(len(both) in (0, 2), "A literal source projection loses one complementary word")
        out[label] = both
    return out


def scan(case, suffix, payers, *, include_older=False, cap=47, enforce_stop=True):
    require(len(suffix) == len(payers) and 0 < len(suffix) <= cap, "A scored suffix exceeds the authorized physically reached window")
    base = case["base"]
    mark = len(case["births"])
    all_births = case["births"] + suffix
    chosen_births = born_clock(base, all_births)
    paid = {label: branch.clone() for label, branch in case["roots"].items()}
    rows, prefixes, decision = [], [], None
    both_groups = ("post_mark", "preexisting")
    counts = {g: Counter() for g in both_groups}
    closure = {}
    for age, (k, draw) in enumerate(zip(suffix, payers, strict=True), mark + 1):
        moves = {label: a.write(age, k, draw, exact=True) for label, a in paid.items()}
        require(moves["physical"].get("uses_recorded_payer", False), "A saved actual law loses physical legality on independent replay")
        full = all_births[:age]
        source_open = source_liveness(case, full)
        for tag, both in source_open.items():
            require(tag not in closure or not both, "A source word reappears in an append-only cut projection")
            if not both:
                closure.setdefault(tag, age)
        before = base + full[:-1]
        old_eligible = sorted(v for v in k if v in chosen_births and v not in case["R"] and chosen_births[v] < age)
        relevant = [(v, "post_mark" if chosen_births[v] > mark else "preexisting") for v in old_eligible
                    if chosen_births[v] > mark or include_older]
        for group in both_groups:
            counts[group]["direct_births"] += any(g == group for _, g in relevant)
        prefixes.append({"birth": age, "knot": k, "payer": draw, "eligible_direct_holders": relevant, "source_words": source_open,
                         "all_required_paid": all(moves[label].get("uses_recorded_payer", False) for label in REQUIRED),
                         "paid": {k: {field: v[field] for field in ("passes", "uses_recorded_payer", "donors", "stopped_at") if field in v}
                                  for k, v in moves.items()}, "panels": []})
        axes_source = case["R"]
        slots = [i for i, v in enumerate(axes_source) if v < 27]
        with Project(before) as left, Project(before + (k,)) as right:
            for h, group in relevant:
                for slot in slots:
                    c = counts[group]
                    c["panels"] += 1
                    target = axes_source[:slot] + (h,) + axes_source[slot + 1:]
                    pre, post = left.table(target), right.table(target)
                    require(post.keys() <= pre.keys(), "An accepted append adds an old measured target word")
                    missing = sorted(pre.keys() - post.keys())
                    loss = len(missing)
                    prefixes[-1]["panels"].append({"holder": h, "holder_birth": chosen_births[h], "slot": slot, "axes": target,
                                                  "before_mask": sum(1 << int(w, 2) for w in pre),
                                                  "after_mask": sum(1 << int(w, 2) for w in post),
                                                  "words_lost": missing, "exact_16_to_14": (len(pre), len(post)) == (16, 14)})
                    c["changed"] += bool(loss)
                    c["lost_words"] += loss
                    if (len(pre), len(post)) != (16, 14):
                        continue
                    row = checked_candidate(case, full, draw, h, slot, pre, post, chosen_births[h], paid)
                    c["exact"] += 1
                    c.update(row["conditions"])
                    row["holder_scope"] = group
                    rows.append(row)
                    if group == "post_mark" and row["conditions"]["joint_paid"] and decision is None:
                        decision = {k: row[k] for k in ("birth", "knot", "payer", "holder", "slot", "axes", "lost")}
        if enforce_stop and decision:
            require(age == len(all_births), "The issued physical stream advances past its first complete candidate")
    return {"exact_rows": rows, "conditions_by_holder_scope": counts, "same_actual_payer_by_birth": prefixes,
            "first_literal_source_closures": closure, "decision": decision, "first_paid_failures": {
                label: clock.first_failure for label, clock in paid.items() if clock.first_failure is not None}}
