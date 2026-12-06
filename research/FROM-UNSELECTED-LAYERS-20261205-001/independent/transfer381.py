"""Independently score only the issued continuation after the frozen N."""

from collections import Counter

from chronology370 import names
from intermediate381 import eligible_panels, RESTORES
from payment381 import Paid, exact_paid_read
from paired_reader import complete_original_ids, cut_rosters
from relations370 import FLIP, Glucose4, Project, blocked, clauses, held, literal_state, mask, obeys, require, word
from science370 import ORIGINALS


ORIGINAL_MASK = mask(ORIGINALS)


def reverse_at(s, i):
    return s[:i] + s[i].translate(FLIP) + s[i + 1:]


def complete_input_classes(before, after, axes, signs, slot, marked_holder):
    all_data = {}
    for value in signs:
        sibling = reverse_at(value, slot)
        cohorts, examples = {}, {}
        with Glucose4(bootstrap_with=clauses(before)) as a, Project(after) as b:
            require(b.obtain(axes, value) is None, "The claimed lost target sign still has a full completion")
            while a.solve(assumptions=held(axes, value)):
                raw = sum(1 << (v - 1) for v in a.get_model() if v > 0)
                u = raw & ORIGINAL_MASK
                require(u not in cohorts, "The blocked complete lower domain repeats one original input")
                fixed = held(ORIGINALS, word(u, ORIGINALS))
                a.add_clause([-v for v in fixed])
                other = b.obtain(axes, sibling, fixed)
                mode = "same"
                if other is None:
                    other = b.obtain((), "", fixed)
                    mode = "erased"
                    if other is not None:
                        require(marked_holder in axes, "The original survives with all retained measurements already pinned")
                        g = axes.index(marked_holder)
                        require(word(other, (marked_holder,)) != value[g], "The post state would retain the fixed measured holder")
                        choose = [b.obtain(axes, reverse_at(w, g), fixed) is not None for w in (value, sibling)]
                        require(any(choose), "A live original under changed g has no h reading")
                        mode = "changed_g_both_h" if all(choose) else "changed_g_old_h" if choose[0] else "changed_g_opposite_h"
                cohorts[u] = mode
                if mode not in examples:
                    require(other is None or other & ORIGINAL_MASK == u, "A complete illustrative state changes an original input")
                    examples[mode] = {"original": hex(u), "before": literal_state(raw, before, axes, value),
                                      "after": None if other is None else hex(other),
                                      "read_after": None if other is None else word(other, axes)}
        require(cohorts, "A lost sign must have at least one original pre-state")
        all_data[value] = {"original_classes": cohorts, "counts": Counter(cohorts.values()), "witnesses": examples,
                           "same_fixed_sibling_for_all": set(cohorts.values()) == {"same"}}
    first, second = [all_data[v]["original_classes"] for v in signs]
    require({u ^ ORIGINAL_MASK: c for u, c in first.items()} == second, "Original survival bins disagree under global bit complementation")
    return all_data


def literal_N_omission(base, births, N):
    return base + births[:N - 1] + births[N:]


def evaluate_cuts(base, births, source, repeated, N, R, R_words, axes, signs):
    cuts = cut_rosters(base, births, len(births), source, repeated)
    cuts["omit_N"] = (literal_N_omission(base, births, N), (births[N - 1],))
    profiles = {}
    for label, (roster, erased) in cuts.items():
        modes = {"free": (), "R": blocked(R, R_words), "Q": blocked(source["axes"], source["forbidden"])}
        rows = {}
        for key, formula in modes.items():
            with Project(roster, formula) as query:
                words = {}
                for sign in signs:
                    x = query.obtain(axes, sign)
                    if x is None:
                        continue
                    violated = [l for l in erased if not obeys(x, (mask(l),))]
                    r, q = word(x, R), word(x, source["axes"])
                    require(violated and (key != "R" or r not in R_words) and (key != "Q" or q not in source["forbidden"]),
                            "A returned complete state obeys each omitted law or violates the reimposition")
                    words[sign] = {"complete": literal_state(x, roster, axes, sign), "R_word": r, "Q_word": q, "violated": violated}
                require(len(words) in (0, 2), "An exact restoration returns only one complementary sign")
            rows[key] = words
        occurs = len(rows["free"]) == 2
        profiles[label] = {"signed": rows, "restores": occurs, "exclusively_R": occurs and not rows["R"],
                           "exclusively_Q": occurs and not rows["Q"]}
    local = profiles["omit_N"]["exclusively_R"]
    ancestors = not any(profiles[l]["restores"] for l in ("omit_M", "omit_K")) and all(
        profiles[l]["exclusively_Q"] and profiles[l]["exclusively_R"] for l in RESTORES)
    return profiles, local, ancestors


def returned_sources(base, births, source, repeated, N, R, R_words, closure):
    candidates = {cut: roster for cut, (roster, _) in cut_rosters(base, births, len(births), source, repeated).items()
                  if cut in RESTORES}
    candidates["omit_N"] = literal_N_omission(base, births, N)
    out = {}
    for label, roster in candidates.items():
        reads = {"R": (R, R_words)}
        if label != "omit_N":
            reads["Q"] = (source["axes"], source["forbidden"])
        out[label] = {}
        with Project(roster) as view:
            for rule, (axes, signs) in reads.items():
                seen = tuple(w for w in signs if view.obtain(axes, w) is not None)
                require(len(seen) in (0, 2) and (rule not in closure.get(label, {}) or not seen),
                        "A closed source projection becomes available after a retained append")
                if not seen:
                    closure.setdefault(label, {}).setdefault(rule, len(births))
                out[label][rule] = seen
    return out


def thereafter(base, births, payers, source, repeated, mark, frozen, *, reached_cap=96):
    N = mark["birth"]
    R, R_words = tuple(mark["panel"]["axes"]), tuple(mark["panel"]["losses"])
    g = mark["panel"]["holder"]
    old, local = frozen
    arms = old | {label: Paid(arm) for label, arm in local.items()}
    when = {}
    names_seen = names(base)
    for age, law in enumerate(births, 1):
        created = set(law) - names_seen
        require(created <= {len(names_seen)}, "A physical name is not introduced on the registered clock")
        when.update({v: age for v in created})
        names_seen.update(created)
    trials, prefixes, closure, chosen = [], [], {}, None
    totals = {kind: Counter() for kind in ("post_N", "held_at_N")}
    source_reads = [{"birth": N, "available": returned_sources(base, births[:N], source, repeated, N, R, R_words, closure)}]
    for age, (law, draw) in enumerate(zip(births[N:], payers[N:], strict=True), N + 1):
        before, post = base + births[:age - 1], base + births[:age]
        pays = {label: arm.append(age, law, draw, force_drawn=True) for label, arm in arms.items()}
        source_reads.append({"birth": age, "available": returned_sources(base, births[:age], source, repeated, N, R, R_words, closure)})
        prefix = {"birth": age, "law": law, "payer": draw, "all_paid": all(x["passes"] for x in pays.values()),
                  "arms_paid": {label: a["passes"] for label, a in pays.items()}}
        prefixes.append(prefix)
        for candidate in eligible_panels(before, law, R):
            h, axes, signs = candidate["holder"], candidate["axes"], candidate["losses"]
            kind = "post_N" if when[h] > N else "held_at_N"
            counter = totals[kind]
            counter["panels"] += 1
            counter["changed"] += bool(signs)
            counter["lost_words"] += len(signs)
            if not candidate["canonical"]:
                continue
            counter["exact"] += 1
            cohorts = complete_input_classes(before, post, axes, signs, candidate["slot"], g)
            cuts, local_result, ancestor_result = evaluate_cuts(base, births[:age], source, repeated, N, R, R_words, axes, signs)
            same_inputs = all(c["same_fixed_sibling_for_all"] for c in cohorts.values())
            raw = same_inputs and local_result and ancestor_result
            counter["all_survive"] += same_inputs
            counter["local_restoration"] += local_result
            counter["ancestral_restoration"] += ancestor_result
            counter["local_raw"] += local_result and same_inputs
            counter["ancestral_raw"] += ancestor_result and same_inputs
            counter["both_raw"] += raw
            counter["local_paid"] += local_result and same_inputs and all(pays[label]["passes"] for label in local)
            counter["ancestral_paid"] += ancestor_result and same_inputs and all(pays[label]["passes"] for label in old)
            matched = prefix["all_paid"] and raw
            counter["both_paid"] += matched
            counter["primary"] += matched and kind == "post_N"
            row = {"physical_birth": age, "holder_birth": when[h], "knot": law, "payer": draw, "panel": candidate,
                   "intact": cohorts, "cuts": cuts, "all_raw": raw, "all_paid": matched, "scope": kind}
            if matched:
                row["paid_proofs"] = exact_paid_read({label: arm.arm for label, arm in arms.items()}, axes, signs,
                                                    {"open": None, "R": (R, R_words), "Q": (source["axes"], source["forbidden"])},
                                                    only_states=False)
                for label in ("intact", "requested_intact", "fresh_true", "omit_M", "omit_K"):
                    require(set(signs).isdisjoint(row["paid_proofs"][label]["results"]["open"]["possible"]),
                            "A paid intact or singly omitted source allows a forbidden target word")
                for label in ("omit_N", "fresh_null", *RESTORES):
                    views = row["paid_proofs"][label]["results"]
                    require(set(signs) <= set(views["open"]["possible"]) and set(signs).isdisjoint(views["R"]["possible"])
                            and (label not in RESTORES or set(signs).isdisjoint(views["Q"]["possible"])),
                            "A fully reached paid restoration does not match the signed exclusions")
                returning = {cut: roster for cut, (roster, _) in cut_rosters(base, births, age, source, repeated).items() if cut in RESTORES}
                returning["omit_N"] = literal_N_omission(base, births[:age], N)
                row["returning_originals"] = {label: {w: sorted(complete_original_ids(roster, axes, w)) for w in signs}
                                             for label, roster in returning.items()}
                if kind == "post_N" and chosen is None:
                    chosen = row
            trials.append(row)
        if chosen:
            require(age == len(births), "The physical stream advances past the first qualifying transfer")
            break
    require(chosen or len(births) == N + reached_cap, "The transfer ends without a qualifying target or the registered cap")
    return {"first_qualifying_transfer": chosen, "exact_intermediate_birth": N, "counts_by_holder": totals, "losses": trials,
            "by_birth": prefixes, "literal_source_closures": closure, "literal_source_prefixes": source_reads, "paid_first_failures": {
                label: arm.failure for label, arm in arms.items() if arm.failure is not None}}
