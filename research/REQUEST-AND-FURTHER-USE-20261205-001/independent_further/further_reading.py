"""Exact signed continuations of the fixed physical reading at birth 51."""

from collections import Counter
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.append(str(ROOT / "research/PAIRED-SOURCE-GROWTH-20261205-001/independent"))
sys.path.append(str(ROOT / "research/DIRECT-DEEP-REUSE-20261205-001/independent"))
sys.path.append(str(ROOT / "research/PAID-AND-DEEP-REUSE-20261205-001/independent"))

from actual_comparison import taken_step
from chronology370 import names, native_pairs, replay
from paid370 import gate
from relations370 import (FLIP, Glucose4, Project, blocked, clauses, digest, held, literal_state, mask,
                          obeys, read_at, require, same_input_pair, shape, stages, word)


AGE = 51
R = (0, 3, 32, 15)
R_EXCLUDED = ("0010", "1101")
Q = (0, 3, 8, 15)
Q_EXCLUDED = ("0000", "1111")
ORIGINALS = tuple(range(27))
ORIGINAL_MASK = mask(ORIGINALS)
ANCESTOR = "55734fa180593362cf7ee8ef0c31ce4f3a72f5ad"
ANCESTOR_DONORS = "89ea3155a063b30952846670e4765a7aa3dd2ad2"
ANCESTOR_SOURCE = "beb10acf04e50b442364660be9ece2a5e0d7a828"
ANCESTOR_K = "581a98ef4b4ea8eab826f8fdfe0fd73ef6487d7b"
ANCESTOR_PATH = "artifacts/PAIRED-SOURCE-GROWTH-20261205-001/PAIRED-SOURCE-GROWTH-20261205-001-E001_free"


def known_parent():
    """Reconstruct precisely the already sealed B374 physical prefix through 51."""
    old = read_at(ANCESTOR, f"{ANCESTOR_PATH}/later/group-1.json")
    lower = read_at(ANCESTOR_DONORS, f"{ANCESTOR_PATH}/donors/group-1.json")
    selected = read_at(ANCESTOR_SOURCE, f"{ANCESTOR_PATH}/enrollment/group-1.json")
    second = read_at(ANCESTOR_K, f"{ANCESTOR_PATH}/repeat/group-1.json")
    base, prefix = tuple(map(tuple, lower["base"])), tuple(map(tuple, old["births"][:AGE]))
    marker = old["accepted_events"][AGE - 1]
    count = marker["raw_draw"]
    raw = old["raw"][:count]
    rejects = [x for x in old["refusals"] if x["raw_draw"] <= count]
    parent = base + prefix
    require(len(prefix) == AGE and marker["birth"] == AGE and tuple(marker["knot"]) == (7, 19, 32)
            and len(base) == 32 and names(parent) == set(range(40))
            and tuple(marker["held_pair"]) == (7, 19) and marker["stage_sha256"] == digest(parent)
            and selected["decision"]["source"]["source_birth"] == 22 and second["decision"]["birth"] == 30
            and selected["decision"]["founder"]["founder_birth"] == 16
            and selected["decision"]["source"]["quartet"] == list(Q) and selected["decision"]["source"]["old_excluded"] == list(Q_EXCLUDED)
            and tuple(map(tuple, selected["births"])) == prefix[:22] and tuple(map(tuple, second["births"])) == prefix[:30],
            "The fixed continuation parent is not the designated actual B374 group-1 prefix")
    original_trace = replay(base, prefix, raw, rejects, 202612052374001, 0.9)
    require(original_trace["terminal_roster_sha256"] == digest(parent), "The fixed original seed does not reproduce the actual prefix")
    relation = stages(parent[:-1], parent[-1], R)
    require(relation["newly_lost"] == list(R_EXCLUDED) and len(relation["before"]) == 16 and len(relation["after"]) == 14
            and all(relation["after_shape"].values()), "The fixed ordered R does not have its stated physical meaning")
    detail = {"base": base, "prefix": prefix, "full_stage_sha256": digest(parent), "original_physical_seed": 202612052374001,
              "original_prefix_raw_count": count, "original_native_trace": original_trace,
              "source_reading": relation, "source_born_holders_to_age": first_distinctions(base, prefix),
              "lower_index": selected["decision"]["source"]["starting_index"], "M": 22, "K": 30, "J": 16}
    return detail


def first_distinctions(base, births):
    seen = names(base)
    introduced = {}
    for age, law in enumerate(births, 1):
        new = set(law) - seen
        require(new <= {len(seen)}, "The physical roster skips a fresh distinction")
        introduced.update((v, age) for v in new)
        seen.update(new)
    return introduced


def stripped(base, births, age, omitted=(), lower=None):
    if lower is not None:
        base = base[:lower] + base[lower + 1:]
    return base + tuple(k for b, k in enumerate(births[:age], 1) if b not in omitted)


def raw_original_model(solver, scene):
    return sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0) & scene


def identity_summary(ids):
    ordered = sorted(ids)
    return {"count": len(ordered), "ids": list(map(hex, ordered)), "first": hex(ordered[0]) if ordered else None,
            "last": hex(ordered[-1]) if ordered else None, "sha256_integer_order": digest(ordered)}


def exact_original_cohort(before, after, axes, lost, slot):
    """Separate sibling survival at fixed retained values, changed 32, and complete erasure."""
    sibling = lost[:slot] + lost[slot].translate(FLIP) + lost[slot + 1:]
    retained = axes[:slot] + axes[slot + 1:]
    retained_grown = tuple(x for x in retained if x not in ORIGINALS)
    require(not retained_grown or retained_grown == (32,), "A target implicitly shares an unexpected nonoriginal distinction")
    scene = mask(names(before))
    seen = set()
    bins = {"same_retained_values_sibling": set(), "original_lives_with_changed_retained_32": set(), "original_erased": set()}
    changed_fates = {"old_holder_value_only": set(), "opposite_holder_value_only": set(), "both_holder_values": set()}
    examples = {}
    with Glucose4(bootstrap_with=clauses(before)) as left, Project(after) as right:
        wanted = held(axes, lost)
        require(right.obtain(axes, lost) is None, "The nominated losing word is still physically available")
        while left.solve(assumptions=wanted):
            first = raw_original_model(left, scene)
            original = first & ORIGINAL_MASK
            require(original not in seen, "The complete original projection counted a word twice")
            seen.add(original)
            fixed = held(ORIGINALS, word(original, ORIGINALS))
            left.add_clause([-v for v in fixed])
            alternate = right.obtain(axes, sibling, fixed)
            live = alternate if alternate is not None else right.obtain((), "", fixed)
            if alternate is not None:
                verdict = "same_retained_values_sibling"
                require(word(alternate, retained) == word(first, retained), "The supposed sibling changes a measured retained name")
            elif live is not None:
                verdict = "original_lives_with_changed_retained_32"
                require(retained_grown == (32,) and word(first, retained_grown) != word(live, retained_grown),
                        "An original remains available only by a change outside the prescribed retained distinction")
                position = axes.index(32)
                changed = [w[:position] + w[position].translate(FLIP) + w[position + 1:] for w in (lost, sibling)]
                l, r = [right.obtain(axes, w, fixed) is not None for w in changed]
                require(l or r, "The live changed-32 original lacks either physically allowed holder value")
                subtype = "both_holder_values" if l and r else "old_holder_value_only" if l else "opposite_holder_value_only"
                changed_fates[subtype].add(original)
            else:
                verdict = "original_erased"
            bins[verdict].add(original)
            if verdict not in examples:
                pre_state = literal_state(first, before, axes, lost)
                if live is not None:
                    require(live & ORIGINAL_MASK == original and obeys(live, tuple(map(mask, after))), "The complete witness changes an original identity or fails a retained law")
                examples[verdict] = {"original": hex(original), "before": pre_state, "after": hex(live) if live is not None else None,
                                     "after_reading": word(live, axes) if live is not None else None}
    require(seen and seen == set().union(*bins.values()) and len(seen) == sum(map(len, bins.values())), "Complete original cohorts are not a disjoint partition")
    require(bins["original_lives_with_changed_retained_32"] == set().union(*changed_fates.values())
            and len(bins["original_lives_with_changed_retained_32"]) == sum(map(len, changed_fates.values())), "Changed-32 holder fates overlap or omit an original")
    twin = same_input_pair(before, after, ORIGINALS, axes, lost, sibling)
    require(bool(twin["same_retained_values_and_opposite_holder"]) == bool(bins["same_retained_values_sibling"]), "The paired-state independent test disagrees with exhaustive same-reading projection")
    return {"lost": lost, "sibling": sibling, "retained_axes": retained, "retained_grown": retained_grown, "supporting_originals": identity_summary(seen),
            "classifications": {label: identity_summary(values) for label, values in bins.items()}, "complete_examples": examples,
            "holder_fates_requiring_changed_32": {label: identity_summary(values) for label, values in changed_fates.items()},
            "all_survive_with_same_retained": seen == bins["same_retained_values_sibling"]}


def cut_states(roster, removed, axes, signs, *, ancestry=False):
    filters = {"raw": (), "with_R_reimposed": blocked(R, R_EXCLUDED)}
    if ancestry:
        filters["with_old_Q_reimposed"] = blocked(Q, Q_EXCLUDED)
        filters["with_both_reimposed"] = filters["with_R_reimposed"] + filters["with_old_Q_reimposed"]
    cells = {}
    for mode, extra in filters.items():
        with Project(roster, extra) as solver:
            entries = {}
            for value in signs:
                state = solver.obtain(axes, value)
                if state is None:
                    entries[value] = None
                    continue
                named = tuple(k for k in removed if not obeys(state, (mask(k),)))
                r_word, q_word = word(state, R), word(state, Q)
                require(named and (mode not in ("with_R_reimposed", "with_both_reimposed") or r_word not in R_EXCLUDED)
                        and (mode not in ("with_old_Q_reimposed", "with_both_reimposed") or q_word not in Q_EXCLUDED),
                        "An issued restored witness satisfies every removed law or bypasses an actual filter")
                entries[value] = {"complete_state_hex": literal_state(state, roster, axes, value), "R_word": r_word, "old_Q_word": q_word,
                                  "violated_removed_laws": named, "original_input_hex": hex(state & ORIGINAL_MASK)}
        require(len({v is None for v in entries.values()}) == 1, "Exact signed restoration lacks its global complement")
        cells[mode] = {"both_present": all(v is not None for v in entries.values()), "witnesses": entries}
    return {"omitted": removed, "exact_roster_sha256": digest(roster), "modes": cells,
            "both_restore": cells["raw"]["both_present"],
            "exclusive_via_R": cells["raw"]["both_present"] and not cells["with_R_reimposed"]["both_present"],
            "exclusive_via_old_Q": (cells["raw"]["both_present"] and not cells["with_old_Q_reimposed"]["both_present"]) if ancestry else None}


def ancestry_cuts(parent, births, age, axes, signs):
    base, d = parent["base"], parent["lower_index"]
    m, k, j = parent["M"], parent["K"], parent["J"]
    named = {"omit_M": (m,), "omit_K": (k,), "omit_M_and_K": (m, k), "omit_J": (j,)}
    out = {label: cut_states(stripped(base, births, age, idx), tuple(births[i - 1] for i in idx), axes, signs, ancestry=True)
           for label, idx in named.items()}
    out["omit_D"] = cut_states(stripped(base, births, age, lower=d), (base[d],), axes, signs, ancestry=True)
    both = out["omit_M_and_K"]
    both["requires_both_source_omissions"] = both["both_restore"] and not out["omit_M"]["both_restore"] and not out["omit_K"]["both_restore"]
    if both["requires_both_source_omissions"]:
        for panel in both["modes"].values():
            require(all(len(r["violated_removed_laws"]) == 2 for r in panel["witnesses"].values() if r is not None),
                    "A supposed jointly restored state still satisfies one of the two necessary source knots")
    return out


def counterpart_51(parent, suffix, payers):
    """Retain the exact drawn payer at each step of the chronology with 51 erased."""
    actual = parent["base"] + parent["prefix"]
    before = actual[:-1]
    require(gate(before)["passes"] and names(actual) == names(before), "The literal 51 omission changes the fresh-name state or initial legality")
    examples, failure = [], None
    for age, (law, payer) in enumerate(zip(suffix, payers, strict=True), AGE + 1):
        if failure is not None:
            break
        checked = taken_step(before, law, payer)
        payable = sorted(p for p in native_pairs(before) if set(p) < set(law))
        step = {"birth": age, "all_native_aliases": payable, **checked}
        examples.append(step)
        if checked["passes"]:
            before += (law,)
        else:
            failure = step
    return {"first_failure": failure, "attempted_steps": examples, "lawful_steps": sum(r["passes"] for r in examples)}


def fixed_R_liveness(base, births):
    rows, earliest = [], None
    for age in range(AGE, len(births) + 1):
        erased = stripped(base, births, age, (AGE,))
        with Project(erased) as query:
            signed = {v: query.obtain(R, v) for v in R_EXCLUDED}
        require(len({m is None for m in signed.values()}) == 1, "The unconditioned R pair loses only one complementary word")
        open_here = all(s is not None for s in signed.values())
        if age == AGE:
            require(open_here, "Erasing 51 does not recover the frozen R words at their formation")
        if not open_here and earliest is None:
            earliest = age
        require(earliest is None or not open_here, "A retained append reopens an excluded R word")
        saved = {v: literal_state(s, erased, R, v, births[AGE - 1]) if s is not None else None for v, s in signed.items()}
        rows.append({"birth": age, "both_R_words_possible": open_here, "signed_witnesses": saved, "erased_51_roster_sha256": digest(erased)})
    return {"first_R_re_exclusion": earliest, "trajectory": rows}


def exact_loss(parent, births, age, panel, sign, holder_birth, paid_until, paired_until, alive):
    axes, slot, h = panel["axes"], panel["slot"], panel["holder"]
    signs = (sign, sign.translate(FLIP))
    before, after = parent["base"] + births[:age - 1], parent["base"] + births[:age]
    require(all(v in panel["before"] and v not in panel["after"] for v in signs), "The physical target does not newly lose both signs")
    removed = (births[AGE - 1],)
    cut = cut_states(stripped(parent["base"], births, age, (AGE,)), removed, axes, signs, ancestry=True)
    if not alive:
        require(not cut["exclusive_via_R"], "A restoration through R survives after both forbidden R words close in the cut")
    full = panel["before"]
    new = panel["after"]
    exact = len(full) == 16 and len(new) == 14 and all(shape(new, 4).values())
    direct = h in after[-1]
    cohorts = {v: exact_original_cohort(before, after, axes, v, slot) for v in signs}
    counts = [{k: r["count"] for k, r in cohorts[v]["classifications"].items()} for v in signs]
    require(counts[0] == counts[1], "Complementary original cohorts have different survival classes")
    some_same = counts[0]["same_retained_values_sibling"] > 0
    all_same = all(r["all_survive_with_same_retained"] for r in cohorts.values())
    raw = direct and exact and all_same and cut["exclusive_via_R"]
    ancestry = ancestry_cuts(parent, births, age, axes, signs)
    ancestral_pass = ancestry["omit_M_and_K"]["requires_both_source_omissions"] and all(
        ancestry[label]["exclusive_via_R"] and ancestry[label]["exclusive_via_old_Q"] for label in ("omit_M_and_K", "omit_D", "omit_J"))
    return {"birth": age, "knot": after[-1], "axes": axes, "holder": h, "holder_first_birth": holder_birth, "holder_preexisted_at_51": holder_birth <= AGE,
            "replaced_slot": slot, "lost": signs, "direct": direct, "exact_16_to_14": exact,
            "both_signed_intact_cohorts": cohorts, "some_originals_same_retained": some_same, "all_originals_same_retained": all_same,
            "literal_51_omission": cut, "older_cuts_with_51_retained": ancestry, "cut_R_live_at_N": alive,
            "ancestral_raw_pass": raw and ancestral_pass,
            "erased_51_payment_through_L": paid_until, "fresh_pair_payments_through_L": paired_until,
            "raw_primary": raw, "primary": raw and paid_until and paired_until}


def suffix_readings(parent, suffix, payers, matched_plan):
    """All held outside-holder replacements in a reached suffix, in chronological rank order."""
    from fresh_control import follow_forks, same_values_under_fork
    require(0 < len(suffix) == len(payers) <= 96, "A fresh suffix exceeds its sealed accepted window")
    base = parent["base"]
    births = parent["prefix"] + suffix
    introduction = first_distinctions(base, births)
    liveness = fixed_R_liveness(base, births)
    r_live = {row["birth"]: row["both_R_words_possible"] for row in liveness["trajectory"]}
    reconstruction = counterpart_51(parent, suffix, payers)
    first_bad = reconstruction["first_failure"]
    matched = follow_forks(parent, matched_plan, suffix, payers)
    both_lawful = {x["birth"]: x["both_lawful_at_N"] for x in matched["steps"]}
    all_rows, losses, totals, winner = [], [], Counter(), None
    for age, law in enumerate(suffix, AGE + 1):
        before, after = base + births[:age - 1], base + births[:age]
        written_names = names(before)
        outside = sorted(written_names - set(ORIGINALS) - set(R))
        reach = []
        totals["accepted_births"] += 1
        with Project(before) as p, Project(after) as q:
            for h in outside:
                for slot in range(4):
                    axes = R[:slot] + (h,) + R[slot + 1:]
                    u, v = list(p.table(axes)), list(q.table(axes))
                    missing = sorted(set(u) - set(v))
                    require(set(v) <= set(u) and (set(law) <= written_names or not missing), "A true append adds an old word or a fresh third removes one")
                    require(missing == sorted(x.translate(FLIP) for x in missing), "An unconditioned target loses one sign only")
                    panel = {"holder": h, "slot": slot, "axes": axes, "before": u, "after": v,
                             "lost_representatives": [x for x in missing if x < x.translate(FLIP)]}
                    reach.append(panel)
                    totals["readings"] += 1
                    totals["direct_readings"] += h in law
                    for s in panel["lost_representatives"]:
                        observed = exact_loss(parent, births, age, panel, s, introduction[h], first_bad is None or age < first_bad["birth"],
                                              both_lawful[age], r_live[age])
                        losses.append(observed)
                        totals["complementary_losses"] += 1
                        totals["direct_losses"] += observed["direct"]
                        totals["raw_primary"] += observed["raw_primary"]
                        totals["primary"] += observed["primary"]
                        totals["sole_51_cut_exclusive"] += observed["literal_51_omission"]["exclusive_via_R"]
                        totals["cases_where_some_originals_need_different_32"] += any(
                            a["classifications"]["original_lives_with_changed_retained_32"]["count"] for a in observed["both_signed_intact_cohorts"].values())
                        if observed["literal_51_omission"]["exclusive_via_R"] and observed["direct"] and both_lawful[age]:
                            observed["verified_matched_true_null"] = same_values_under_fork(parent, matched_plan, suffix[:age - AGE],
                                                                                            axes, observed["literal_51_omission"])
                        if winner is None and observed["primary"]:
                            winner = observed
        all_rows.append({"birth": age, "law": law, "held_names_outside_R": outside, "readings": reach})
        if winner:
            require(age == len(births), "The candidate window advances past the first independently eligible full direct use")
            break
    require(winner is not None or len(suffix) == 96, "A clean negative must exhaust the frozen 96 accepted births")
    return {"trace_bounds": [AGE, len(births)], "fixed_cut_R_liveness": liveness, "erased_51_chronology": reconstruction,
            "true_and_fresh_null_chronology": matched,
            "counts": dict(totals), "reading_panels": all_rows, "all_complementary_losses": losses, "first_primary": winner}
