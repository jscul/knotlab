"""Read exact ordered quartets and signed cohorts on the sealed physical paths."""

from collections import Counter, defaultdict
from itertools import product

from source_parent import HOLDER, MARK, ORIGINALS, ORIGINAL_MASK, Q, Q_EXCLUDED, R, R_EXCLUDED, parent
from paid_paths import ANC, LOCAL, all_arms, candidate_roster, follow, raw_arm
from chronology370 import names
from paired_reader import complete_original_ids
from relations370 import FLIP, Glucose4, Project, blocked, clauses, digest, held, literal_state, mask, obeys, require, shape, word


RESTORES = ("omit_M_K", "omit_D", "omit_J")
CUTS = ("omit_99", "omit_M", "omit_K", *RESTORES)
TALLY = ("panels", "changed", "lost_words", "exact", "all_survive", "local_restoration", "ancestral_restoration",
         "local_raw", "ancestral_raw", "both_raw", "local_paid", "ancestral_paid", "both_paid", "primary")
ALL_MODES = {"free": (), "R": blocked(R, R_EXCLUDED), "Q": blocked(Q, Q_EXCLUDED)}


def sorted_ids(values):
    ids = sorted(values)
    return {"count": len(ids), "ids": list(map(hex, ids)), "sha256": digest(ids)}


def changed_letter(observed, i):
    return observed[:i] + observed[i].translate(FLIP) + observed[i + 1:]


def signed_cohort(before, after, axes, observed, slot):
    """For each full original under the pre-word, keep the other target values fixed."""
    sibling = changed_letter(observed, slot)
    keeps_old_holder = HOLDER in axes
    out = {"same": set(), "changed_45_old_h": set(), "changed_45_new_h": set(),
           "changed_45_both_h": set(), "erased": set()}
    seen = set()
    samples = {}
    with Glucose4(bootstrap_with=clauses(before)) as prior, Project(after) as later:
        want = held(axes, observed)
        require(later.obtain(axes, observed) is None, "A nominated signed loss is possible after the physical write")
        while prior.solve(assumptions=want):
            v = sum(1 << (n - 1) for n in prior.get_model() if n > 0)
            u = v & ORIGINAL_MASK
            require(u not in seen, "The projected original-input set repeats an identity")
            seen.add(u)
            pins = held(ORIGINALS, word(u, ORIGINALS))
            prior.add_clause([-x for x in pins])
            m = later.obtain(axes, sibling, pins)
            label = "same"
            if m is None:
                m = later.obtain((), "", pins)
                label = "erased"
                if m is not None:
                    require(keeps_old_holder, "The complete original survives even with all retained identities fixed")
                    i = axes.index(HOLDER)
                    require(word(m, (HOLDER,)) != observed[i], "The remaining original still permits the lost measured value of 45")
                    states = [later.obtain(axes, changed_letter(z, i), pins) for z in (observed, sibling)]
                    require(any(z is not None for z in states), "A surviving complete input does not realize either measured changed-45 word")
                    label = "changed_45_both_h" if all(z is not None for z in states) else (
                        "changed_45_old_h" if states[0] is not None else "changed_45_new_h")
            out[label].add(u)
            if label not in samples:
                samples[label] = {"original": hex(u), "before": literal_state(v, before, axes, observed),
                                  "after": hex(m) if m is not None else None,
                                  "after_target": word(m, axes) if m is not None else None}
                require(m is None or m & ORIGINAL_MASK == u, "A cohort witness changes a full original input")
    require(seen and set().union(*out.values()) == seen and sum(map(len, out.values())) == len(seen),
            "Supported complete originals fail to partition into measured survival modes")
    return {"word": observed, "sibling": sibling, "support": sorted_ids(seen), "classes": {k: sorted_ids(v) for k, v in out.items()},
            "examples": samples, "all_survive_at_same_retained_values": seen == out["same"]}


def appended_signs(solver, axis, signs):
    reads = {x: solver.obtain(axis, x) for x in signs}
    require(len({v is None for v in reads.values()}) == 1, "The exact complementary queries disagree")
    return reads


def panel_of_cut(stage, removed, axes, signs, *, focus_only=False):
    cells = {}
    for mode, extra in ALL_MODES.items():
        if focus_only and mode == "Q":
            continue
        rows = {}
        with Project(stage, extra) as solver:
            for reading, model in appended_signs(solver, axes, signs).items():
                if model is None:
                    rows[reading] = None
                    continue
                violated = tuple(k for k in removed if not obeys(model, (mask(k),)))
                r, q = word(model, R), word(model, Q)
                require(violated and (mode != "R" or r not in R_EXCLUDED) and (mode != "Q" or q not in Q_EXCLUDED),
                        "A claimed cut witness meets every omitted law or violates the exact reimposition")
                rows[reading] = {"state": literal_state(model, stage, axes, reading), "R_word": r, "Q_word": q,
                                 "violated_laws": violated, "original_input": hex(model & ORIGINAL_MASK)}
        cells[mode] = {"signed": rows, "both": all(r is not None for r in rows.values())}
    present = cells["free"]["both"]
    return {"roster_sha256": digest(stage), "cells": cells, "restores": present,
            "only_R": present and not cells["R"]["both"], "only_Q": present and "Q" in cells and not cells["Q"]["both"]}


def omissions(base, births):
    e = {label: tuple(births[age - 1] for age in gone) for label, gone in {
        "omit_99": (MARK,), "omit_M": (18,), "omit_K": (22,), "omit_M_K": (18, 22), "omit_J": (13,)}.items()}
    e["omit_D"] = (base[4],)
    return e


def all_restoring_inputs(base, births, axes, signs, labels):
    return {label: {w: sorted_ids(complete_original_ids(raw_arm(base, births, label), axes, w)) for w in signs}
            for label in labels}


def liveness(base, births):
    report = {}
    for label in ("omit_99", *RESTORES):
        marks = {"R": None, "Q": None}
        previous = {}
        for age in range(MARK, len(births) + 1):
            kept = raw_arm(base, births[:age], label)
            with Project(kept) as solver:
                for name, axes, excluded in (("R", R, R_EXCLUDED), ("Q", Q, Q_EXCLUDED)):
                    pair = appended_signs(solver, axes, excluded)
                    exists = all(v is not None for v in pair.values())
                    require(marks[name] is None or not exists, "A closed source word reappears under append-only retained laws")
                    if not exists and marks[name] is None:
                        marks[name] = {"birth": age, "physical_knot": births[age - 1],
                                       "last_allowed_signed_states": previous.get(name)}
                    if exists:
                        previous[name] = {w: literal_state(v, kept, axes, w) for w, v in pair.items()}
        report[label] = marks
    return report


def certify_paid_candidate(base, births, axes, label, case):
    arm = all_arms()[0][label]
    results = {}
    for edge, old in (("before", births[:-1]), ("after", births)):
        paid = candidate_roster(arm, old[MARK:])
        raw = raw_arm(base, old, label)
        arm.verify(raw, paid)
        mode_rows = {}
        for mode, extra in ALL_MODES.items():
            mapped_extra = () if not extra else blocked(arm.mapped(R if mode == "R" else Q), R_EXCLUDED if mode == "R" else Q_EXCLUDED)
            tables = {}
            with Project(raw, extra) as a, Project(paid, mapped_extra) as b:
                for topic, view in (("target", axes), ("R", R), ("Q", Q)):
                    actual, private = a.table(view), b.table(arm.mapped(view))
                    require(actual.keys() == private.keys(), "The fixed paid comparison changes an intervened exact projection")
                    for w, physical in actual.items():
                        require(word(int(arm.witness(physical, paid), 16), arm.mapped(view)) == w,
                                "The fixed whole-state embedding changes a target word")
                    tables[topic] = list(actual)
            mode_rows[mode] = tables
        results[edge] = mode_rows
    returns = {}
    if case is not None:
        paid = candidate_roster(arm, births[MARK:])
        for w, model in case["cells"]["free"]["signed"].items():
            if model is None:
                continue
            lifted = arm.witness(int(model["state"], 16), paid)
            require(word(int(lifted, 16), arm.mapped(axes)) == w, "A restored actual sign fails its exact paid lift")
            returns[w] = lifted
    return {"tables": results, "signed_full_state_lifts": returns}


def exact_loss(base, births, payer, axes, slot, signed, first_seen, paid):
    age = len(births)
    holder = axes[slot]
    current = base + births
    intact = {w: signed_cohort(current[:-1], current, axes, w, slot) for w in signed}
    for k in intact[signed[0]]["classes"]:
        left = intact[signed[0]]["classes"][k]["ids"]
        right = intact[signed[1]]["classes"][k]["ids"]
        require({ORIGINAL_MASK ^ int(x, 16) for x in left} == {int(x, 16) for x in right},
                "Classified full original identities do not match under global complementation")
    survived = all(r["all_survive_at_same_retained_values"] for r in intact.values())
    cuts = {label: panel_of_cut(raw_arm(base, births, label), erased, axes, signed)
            for label, erased in omissions(base, births).items()}
    local = cuts["omit_99"]["only_R"]
    ancestry = (not cuts["omit_M"]["restores"] and not cuts["omit_K"]["restores"]
                and all(cuts[label]["only_R"] and cuts[label]["only_Q"] for label in RESTORES))
    raw_local, raw_ancestry = local and survived, ancestry and survived
    local_paid = raw_local and all(paid[label] for label in LOCAL)
    ancestral_paid = raw_ancestry and all(paid[label] for label in ANC)
    coverage = local_paid and ancestral_paid
    proved = {}
    if local or ancestry:
        related = {"fresh_true": None, "fresh_null": cuts["omit_99"], **cuts, "keep_M_K": None}
        proved = {label: certify_paid_candidate(base, births, axes, label, related[label])
                  for label in related if paid[label]}
    tallies = {"all_survive": survived, "local_restoration": local, "ancestral_restoration": ancestry,
               "local_raw": raw_local, "ancestral_raw": raw_ancestry, "both_raw": raw_local and raw_ancestry,
               "local_paid": local_paid, "ancestral_paid": ancestral_paid, "both_paid": coverage,
               "primary": coverage and first_seen > MARK}
    return {"birth": age, "knot": births[-1], "payer": payer, "holder": holder, "holder_birth": first_seen, "slot": slot,
            "axes": axes, "words": signed, "intact_originals": intact, "raw_cuts": cuts, "tallies": tallies,
            "live_controls": paid, "checked_paid_projections": proved,
            "restoring_complete_originals": (all_restoring_inputs(base, births, axes, signed, ("omit_99", *RESTORES))
                                             if tallies["both_raw"] else None)}


def introduction(base, births):
    prior = names(base)
    when = {}
    for age, law in enumerate(births, 1):
        fresh = set(law) - prior
        require(fresh <= {len(prior)}, "The independently replayed physical path skips a fresh identity")
        when.update({v: age for v in fresh})
        prior.update(fresh)
    return when


def branch_reads(suffix, payers):
    fixed = parent()
    base = fixed["base"]
    all_births = fixed["births"] + suffix
    born = introduction(base, all_births)
    comparison = follow(suffix, payers)
    decay = liveness(base, all_births)
    totals = {k: Counter(dict.fromkeys(TALLY, 0)) for k in ("post_mark", "preexisting")}
    ages = {k: defaultdict(set) for k in totals}
    reading_rows = []
    stops = []
    prefixes = []
    for i, (law, payer) in enumerate(zip(suffix, payers, strict=True), MARK + 1):
        before = base + all_births[:i - 1]
        then = before + (law,)
        eligible = sorted(v for v in law if v in born and v not in R and born[v] < i)
        count = {k: Counter() for k in totals}
        ongoing = comparison["timeline"][i]["live"]
        with Project(before) as prior, Project(then) as later:
            for h, slot in product(eligible, range(4)):
                kind = "post_mark" if born[h] > MARK else "preexisting"
                c = count[kind]
                c["panels"] += 1
                axes = R[:slot] + (h,) + R[slot + 1:]
                pre, post = set(prior.table(axes)), set(later.table(axes))
                require(post <= pre, "A lawful append increases an exact projection on earlier identities")
                loss = tuple(sorted(pre - post))
                if not loss:
                    continue
                c["changed"] += 1
                c["lost_words"] += len(loss)
                if (len(pre), len(post)) != (16, 14):
                    continue
                require(loss[0].translate(FLIP) == loss[1] and all(shape(post, 4).values()), "The measured 16 to 14 gap fails finite K1–K3")
                row = exact_loss(base, all_births[:i], payer, axes, slot, loss, born[h], ongoing)
                row["allowed_words"] = sorted(post)
                reading_rows.append(row)
                c["exact"] += 1
                c.update(row["tallies"])
                if row["tallies"]["primary"]:
                    stops.append(row)
        for kind, value in count.items():
            totals[kind].update(value)
            for feature, n in value.items():
                if n:
                    ages[kind][feature].add(i)
        prefixes.append({"birth": i, "knot": law, "payer": payer, "counts": count, "controls_live": ongoing})
        if stops:
            require(i == MARK + len(suffix), "The sealed physical run continued past its first fully matched nominee")
    primary = {k: stops[0][k] for k in ("birth", "knot", "payer", "holder", "slot", "axes", "words")} if stops else None
    return {"by_holder_birth": {k: dict(v) for k, v in totals.items()}, "distinct_births_by_holder_birth": {
                kind: {k: len(record[k]) for k in TALLY} for kind, record in ages.items()},
            "distinct_births": {label: len(set().union(*(ages[k][label] for k in ages))) for label in TALLY},
            "prefixes": prefixes, "losses": reading_rows, "first_paid_failures": comparison["first_failures"], "paid_history": comparison,
            "liveness": decay, "decision": primary}
