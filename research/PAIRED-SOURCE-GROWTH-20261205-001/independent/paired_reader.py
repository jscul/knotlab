"""Independent exact readings for the first repeated source and fixed later losses."""

from collections import Counter
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.append(str(ROOT / "research/DIRECT-DEEP-REUSE-20261205-001/independent"))
sys.path.append(str(ROOT / "research/PAID-AND-DEEP-REUSE-20261205-001/independent"))

from audit_readings import omit_birth
from chronology370 import names
from relations370 import (FLIP, Glucose4, Project, blocked, clauses, compatible_source_words, digest, held, literal_state,
                          mask, obeys, require, same_input_pair, shape, word)
from science370 import ORIGINALS, complete_inputs


M_WINDOW = 64
K_WINDOW = 96


def earliest_repeat(base, births, source):
    """Use only the sealed M-to-K prefix. A failure must cover the full 64 later births."""
    m, q = source["birth"], tuple(source["axes"])
    old = tuple(source["forbidden"])
    require(0 < m < len(births) <= m + M_WINDOW and old[0] < old[1] == old[0].translate(FLIP),
            "The first-repeat evidence is outside its clock or changes the registered two source words")
    with Project(base + births[:m]) as intact:
        require(all(intact.obtain(q, s) is None for s in old), "The retained M does not exclude both registered words")
    records, first = [], None
    before_witnesses = None
    for age in range(m, len(births) + 1):
        physical_cut = base + omit_birth(births[:age], m)
        with Project(physical_cut) as check:
            signed = {s: check.obtain(q, s) for s in old}
        require(len({value is None for value in signed.values()}) == 1, "Global complementation failed in the M-omitted roster")
        both = all(value is not None for value in signed.values())
        certificates = {s: literal_state(v, physical_cut, q, s, births[m - 1]) if v is not None else None for s, v in signed.items()}
        if not both:
            require(age > m and before_witnesses is not None, "Both words already fail in the source-M omission")
            k = births[age - 1]
            require(set(k) <= names(physical_cut[:-1]), "An ordinary fresh birth cannot remove either old Q word")
            for s, witness in before_witnesses.items():
                require(not obeys(int(witness, 16), (mask(k),)), "An explicit earlier release still satisfies the asserted first K")
            first = {"birth": age, "knot": k, "old_Q": q, "old_excluded": old,
                     "last_M_omitted_releases": before_witnesses, "first_M_omitted_exclusions": certificates}
        records.append({"birth": age, "cut_stage_sha256": digest(physical_cut), "signed_states_omit_M": certificates})
        if first:
            require(age == len(births), "The sealed K-selection tape advances past the earliest literal re-exclusion")
            break
        before_witnesses = certificates
    require(first is not None or len(births) == m + M_WINDOW, "A seal with no K ends before its registered cap")
    return first, records


def cut_rosters(base, births, age, source, repeated):
    m, k = source["birth"], repeated["birth"]
    j = source["prior_introduction"]["birth"]
    d = source["lower_index"]
    require(0 < j < m < k <= age <= len(births) and 0 <= d < len(base), "An omission identifies an unavailable or nonpreceding write")
    actual = births[:age]
    def without(*omitted):
        return base + tuple(law for i, law in enumerate(actual, 1) if i not in omitted)
    return {"omit_M": (without(m), (actual[m - 1],)), "omit_K": (without(k), (actual[k - 1],)),
            "omit_M_K": (without(m, k), (actual[m - 1], actual[k - 1])),
            "omit_D": (base[:d] + base[d + 1:] + actual, (base[d],)), "omit_J": (without(j), (actual[j - 1],))}


def double_cut_liveness(base, births, source, repeated):
    """Record the first post-K disappearance of Q in the physical double omission."""
    m, k = source["birth"], repeated["birth"]
    q, signs = tuple(source["axes"]), tuple(source["forbidden"])
    rows, first = [], None
    previous = None
    for age in range(k, len(births) + 1):
        cut = base + tuple(law for n, law in enumerate(births[:age], 1) if n not in (m, k))
        with Project(cut) as solver:
            models = {v: solver.obtain(q, v) for v in signs}
        require(len({r is None for r in models.values()}) == 1, "Complementary old Q words disagree after the double cut")
        opened = all(r is not None for r in models.values())
        found = {v: literal_state(r, cut, q, v) if r is not None else None for v, r in models.items()}
        if age == k:
            require(opened, "The first repeated source could not be jointly removed on both signs")
        if first is None and not opened:
            require(previous is not None and age > k, "The first third re-exclusion lacks an earlier witnessed release")
            first = {"birth": age, "physical_knot": births[age - 1], "before_releasing_states": previous, "after": found}
        require(first is None or not opened, "Adding a written knot to the double omission restores an already lost original word")
        previous = found
        rows.append({"birth": age, "both_old_Q_words_remain": opened, "signed_witnesses": found, "double_cut_sha256": digest(cut)})
    return {"first_subsequent_exclusion": first, "rows": rows}


def literal_removal(stage, removed, q, old, axes, signs):
    """Compute exact signed returns, a witness to any bypass, and literal violated laws."""
    rows = {}
    restrictions = blocked(q, old)
    with Project(stage) as raw, Project(stage, restrictions) as reading:
        for observed in signs:
            plain = raw.obtain(axes, observed)
            alternative = reading.obtain(axes, observed)
            compatible = compatible_source_words(q, old, axes, observed)
            through = {prior: raw.obtain(axes, observed, held(q, prior)) for prior in compatible}
            relevant = {prior: x for prior, x in through.items() if x is not None}
            require((plain is not None) == (bool(relevant) or alternative is not None), "The old-Q routes do not exhaust a cut's true literals")
            checked = {}
            for key, model in {"complete_restore": plain, "old_Q_bypass": alternative, **relevant}.items():
                if model is None:
                    checked[key] = None
                    continue
                physical_word = word(model, q)
                hit = [law for law in removed if not obeys(model, (mask(law),))]
                require(hit and (key != "old_Q_bypass" or physical_word not in old), "A restored cut model satisfies all actual laws or violates the exact blocker")
                checked[key] = {"complete_state_hex": literal_state(model, stage, axes, observed), "source_word": physical_word,
                                "violated_removed_laws": hit, "raw_removed_words": [word(model, law) for law in removed]}
            rows[observed] = {"possible": plain is not None, "possible_after_only_Q_reimposition": alternative is not None,
                              "compatible_old_exclusions": compatible, "models": checked}
    require(len({(r["possible"], r["possible_after_only_Q_reimposition"]) for r in rows.values()}) == 1,
            "Complementary signed omissions disagree")
    return {"removed_knots": removed, "roster_sha256": digest(stage), "signed": rows,
            "both_restore": all(r["possible"] for r in rows.values()),
            "exclusive_via_Q": all(r["possible"] and not r["possible_after_only_Q_reimposition"] for r in rows.values())}


def diagnostics_at_K(base, births, source, repeated):
    """Cross-check the literal four independent cuts as soon as K is sealed."""
    age = repeated["birth"]
    q, signs = tuple(source["axes"]), tuple(source["forbidden"])
    cuts = {key: literal_removal(stage, removed, q, signs, q, signs)
            for key, (stage, removed) in cut_rosters(base, births, age, source, repeated).items()}
    require(not cuts["omit_M"]["both_restore"] and not cuts["omit_K"]["both_restore"] and cuts["omit_M_K"]["both_restore"],
            "The fixed first K lacks the two individually sufficient exclusions at its selection birth")
    return cuts


def complete_original_ids(stage, axes, observed):
    """Exactly enumerate original assignments keeping all grown values existential."""
    with Glucose4(bootstrap_with=clauses(stage)) as solver:
        original_mask = mask(ORIGINALS)
        wanted, values = held(axes, observed), set()
        while solver.solve(assumptions=wanted):
            u = sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0) & original_mask
            require(u not in values, "The complete-original projection did not block a previous assignment")
            values.add(u)
            solver.add_clause([-v for v in held(ORIGINALS, word(u, ORIGINALS))])
    return values


def restored_inputs(before, rosters, axes, signs, cohorts):
    results = {}
    for value in signs:
        previously = complete_original_ids(before, axes, value)
        require(len(previously) == cohorts[value]["inputs_before"] and digest(sorted(previously)) == cohorts[value]["before_originals_sha256"],
                "The full intact supporting input identities differ")
        restored = {}
        for label in ("omit_M_K", "omit_D", "omit_J"):
            got = complete_original_ids(rosters[label][0], axes, value)
            require(got and not got & previously, "An original carrying a forbidden Q word also appears in the intact lost cohort")
            restored[label] = {"count": len(got), "ids": list(map(hex, sorted(got))), "with_same_intact_full_original": 0}
        results[value] = {"intact_full_originals": list(map(hex, sorted(previously))), "restored": restored}
    return results


def independent_loss(base, births, age, source, repeated, panel, representative):
    target, slot = panel["axes"], panel["slot"]
    signs = [representative, representative.translate(FLIP)]
    q, missing = tuple(source["axes"]), tuple(source["forbidden"])
    before, after = base + births[:age - 1], base + births[:age]
    require(all(w in panel["before"] and w not in panel["after"] for w in signs), "Both named target words must newly disappear on the physical append")
    rosters = cut_rosters(base, births, age, source, repeated)
    cuts = {key: literal_removal(stage, removed, q, missing, target, signs) for key, (stage, removed) in rosters.items()}
    need_both = not cuts["omit_M"]["both_restore"] and not cuts["omit_K"]["both_restore"] and cuts["omit_M_K"]["both_restore"]
    if need_both:
        for row in cuts["omit_M_K"]["signed"].values():
            require(all(len(x["violated_removed_laws"]) == 2 for x in row["models"].values() if x is not None),
                    "One restored joint-cut witness violates only a singly dispensable law")
    cohorts = {value: complete_inputs(before, after, target, value, slot) for value in signs}
    keys = ("inputs_before", "surviving_inputs", "erased_inputs")
    require(all(cohorts[signs[0]][k] == cohorts[signs[1]][k] for k in keys), "Signed exact original cohorts have different sizes")
    for value, r in cohorts.items():
        twin = same_input_pair(before, after, ORIGINALS, target, value, r["sibling"])
        require(bool(r["surviving_inputs"]) == bool(twin["same_retained_values_and_opposite_holder"]), "Exact projection and two-copy survival disagree")
    actual_direct = panel["holder"] in after[-1]
    exact = len(panel["before"]) == 16 and len(panel["after"]) == 14 and all(shape(panel["after"], 4).values())
    only_via_old = need_both and all(cuts[k]["exclusive_via_Q"] for k in ("omit_M_K", "omit_D", "omit_J"))
    some = all(r["surviving_inputs"] for r in cohorts.values())
    all_survive = all(r["all_supports_survive"] for r in cohorts.values())
    signed_inputs = restored_inputs(before, rosters, target, signs, cohorts) if only_via_old else None
    return {"birth": age, "knot": after[-1], "axes": target, "holder": panel["holder"], "slot": slot, "signed_lost": signs,
            "before": panel["before"], "after": panel["after"], "cuts": cuts, "cohorts": cohorts,
            "distinct_intact_and_restored_originals": signed_inputs,
            "neither_single_source_cut_restores_but_joint_does": need_both, "joint_D_J_exclusive": only_via_old,
            "some_originals_survive_each_sign": some, "all_originals_survive_each_sign": all_survive,
            "exact_16_to_14": exact, "direct": actual_direct, "raw_exclusive_same_input": only_via_old and some,
            "raw_full_direct": actual_direct and exact and only_via_old and all_survive}


def read_after_repeat(base, births, source, repeated, *, only_direct=False):
    """Enumerate the reached old-holder menu starting strictly after the first K."""
    k = repeated["birth"]
    require(source["birth"] < k < len(births) <= k + K_WINDOW, "The later read lies outside the sealed K+96 boundary")
    q = tuple(source["axes"])
    original_names = set(ORIGINALS)
    counters, rows, losses = Counter(), [], []
    liveness = double_cut_liveness(base, births, source, repeated)
    for age, new in enumerate(births[k:], k + 1):
        pre, post = base + births[:age - 1], base + births[:age]
        older = names(pre)
        h = sorted(older - original_names)
        direct_count = sum(v in new for v in h) * 4
        counters["later_births"] += 1
        counters["fresh_births"] += bool(set(new) - older)
        counters["all_opportunities"] += 4 * len(h)
        counters["direct_opportunities"] += direct_count
        at_birth = []
        with Project(pre) as before, Project(post) as after:
            for holder in h:
                if only_direct and holder not in new:
                    continue
                for slot in range(4):
                    axes = q[:slot] + (holder,) + q[slot + 1:]
                    prior, current = list(before.table(axes)), list(after.table(axes))
                    require(set(current) <= set(prior) and (set(new) <= older or prior == current), "An append adds an old word or a fresh third removes one")
                    absent = sorted(set(prior) - set(current))
                    require(absent == sorted(v.translate(FLIP) for v in absent), "A physical lost word has no complementary loss")
                    item = {"holder": holder, "slot": slot, "axes": axes, "before": prior, "after": current,
                            "lost_representatives": [v for v in absent if v < v.translate(FLIP)]}
                    at_birth.append(item)
            for panel in at_birth:
                for value in panel["lost_representatives"]:
                    observed = independent_loss(base, births, age, source, repeated, panel, value)
                    if liveness["first_subsequent_exclusion"] is not None and age >= liveness["first_subsequent_exclusion"]["birth"]:
                        require(not observed["cuts"]["omit_M_K"]["exclusive_via_Q"], "An exclusively restored old-Q route remains after both old words disappear")
                    losses.append(observed)
                    counters["loss_pairs"] += 1
                    counters["signed_literal_cut_queries"] += 2 * len(observed["cuts"])
                    for label in ("direct", "exact_16_to_14", "neither_single_source_cut_restores_but_joint_does",
                                  "joint_D_J_exclusive", "raw_exclusive_same_input", "raw_full_direct"):
                        counters[f"losses_{label}"] += observed[label]
        counters["scored_reading_panels"] += len(at_birth)
        rows.append({"birth": age, "law": new, "old_grown_holders": len(h), "direct_opportunities": direct_count, "measured": at_birth})
    return {"counts": dict(counters), "panels_by_age": rows, "losses": losses, "double_cut_Q_liveness": liveness}
