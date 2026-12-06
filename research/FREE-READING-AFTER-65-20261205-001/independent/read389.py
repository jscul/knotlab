"""Read a sealed physical continuation retaining both grown distinctions."""

from collections import Counter
from itertools import product

from origin389 import CAP, MARK, Q, R, S, SLOTS, S_WORDS, WORDS, require
from original_domain import originals
from payment381 import exact_paid_read
from relations370 import FLIP, Project, blocked, held, literal_state, mask, obeys, word
from replay379 import native
from replay385 import equal
from score385 import REQUIRED as PREVIOUS_SEVEN, born_clock
from source389 import ROLE, ROUTES, omit
from transfer381 import ORIGINALS, ORIGINAL_MASK, reverse_at


TEN = (*PREVIOUS_SEVEN, "bare_X", "framed_X_true", "framed_X_neutral")
MODES = {"open": None, "S_only": (S, S_WORDS), "R_only": (R, WORDS), "Q_only": (Q, WORDS)}
GUARDS = {"remove_65": "S_only", "remove_58": "R_only", "omit_D": "Q_only", "omit_J": "Q_only"}
THREE = ("000", "001", "010", "011", "100", "101", "110", "111")


def cohort(before, after, axes, lost, slot):
    """Read all complete pre-loss originals and their same-retained-value siblings."""
    with Project(before) as p, Project(after) as q:
        support = originals(p, axes, lost)
        require(support and q.obtain(axes, lost) is None, "The intact sibling experiment uses a word that did not newly disappear")
        found, classes = {}, {}
        keep = [v for i, v in enumerate(axes) if i != slot]
        sibling = reverse_at(lost, slot)
        grown = tuple(dict.fromkeys(v for v in (axes[slot], 44, 46) if v in axes))
        requested = "".join(sibling[axes.index(v)] for v in grown)
        letters = tuple("".join(x) for x in product("01", repeat=len(grown)))
        for u, model in sorted(support.items()):
            pins = held(ORIGINALS, word(u, ORIGINALS))
            options = {w: state for w in letters if (state := q.obtain(grown, w, pins)) is not None}
            live = options.get(requested)
            if live is not None:
                label = "same"
                require(word(live, axes) == sibling, "An intact state at the expected grown values fails the full sibling")
            elif options:
                label = "changed_retained"
                live = next(iter(options.values()))
                require(word(live, keep) != word(model, keep), "A surviving original has the measured sibling")
            else:
                label = "erased"
            require(live is None or live & ORIGINAL_MASK == u, "A sibling or surviving state changes its original input")
            found[hex(u)] = {"before": literal_state(model, before, axes, lost), "after": None if live is None else hex(live), "class": label,
                             "intact_grown_options": {w: hex(x) for w, x in options.items()}}
            classes[hex(u)] = label
    return {"by_original": classes, "counts": Counter(classes.values()), "all_have_sibling": set(classes.values()) == {"same"},
            "witnesses": found, "sibling": sibling, "grown_assignment_order": grown}


def old_source_sign(axes, lost, label):
    """The still-observed original fixes the corresponding older source sign."""
    source, exclusions = ROUTES[label]
    pins = dict(zip(axes, lost, strict=True))
    possible = [s for s in exclusions if all(pins[a] == s[i] for i, a in enumerate(source) if a in pins)]
    require(len(possible) <= 1, "The preserved measured identities do not determine the older orientation")
    return next(iter(possible), None)


def exact_cuts(cuts, axes, signs):
    outgoing = {}
    for key, (stage, removed) in cuts.items():
        roster = {}
        for mode, blocks in MODES.items():
            with Project(stage, blocked(*blocks) if blocks else ()) as solver:
                result = {}
                for s in signs:
                    x = solver.obtain(axes, s)
                    if x is None:
                        continue
                    gone = [k for k in removed if not obeys(x, (mask(k),))]
                    require(gone and (blocks is None or word(x, blocks[0]) not in blocks[1]),
                            "A claimed signed return obeys every removed law or violates the enforced old pair")
                    result[s] = {"complete_state": literal_state(x, stage, axes, s),
                                 "original": hex(x & ORIGINAL_MASK), "violated_removed": gone,
                                 "S": word(x, S), "R": word(x, R), "Q": word(x, Q)}
            require(len(result) in (0, 2), "An exact literal omission fails global complementation")
            roster[mode] = result
        entry = {"signed": roster, "both_return": len(roster["open"]) == 2}
        for mode in ("S_only", "R_only", "Q_only"):
            entry["exclusive_" + mode] = entry["both_return"] and not roster[mode]
        if key in GUARDS and entry["exclusive_" + GUARDS[key]]:
            old, exclusions = ROUTES[key]
            target_key = GUARDS[key][0]
            for s, doc in roster["open"].items():
                require(doc[target_key] == old_source_sign(axes, s, key) in exclusions,
                        "A restored word passes only with an unaligned older reading")
        outgoing[key] = entry
    return outgoing


def returning_originals(cuts, axes, signs):
    results = {}
    for label in ROUTES:
        roster, removed = cuts[label]
        require(len(removed) == 1, "A charged primary arm erases multiple laws")
        group = {}
        for s in signs:
            with Project(roster) as view:
                group[s] = {hex(u): literal_state(v, roster, axes, s, removed[0]) for u, v in sorted(originals(view, axes, s).items())}
        x, y = (group[s].keys() for s in signs)
        require({int(u, 16) ^ ORIGINAL_MASK for u in x} == {int(u, 16) for u in y}, "Signed returning complete originals do not complement")
        results[label] = group
    return results


def fixed_mates(stage, axes, lost, slot, returning, *, older=False):
    """Resolve all (46,44,h) options at the same complete original."""
    h, recent, older_name = axes[slot], 46, 44
    measuring = (recent, older_name, h)
    c, b, v = (lost[axes.index(x)] for x in measuring)
    strict = c + b.translate(FLIP) + v if older else c.translate(FLIP) + b + v
    expected_retained = strict[:2]
    required_flip_index = 1 if older else 0
    anchor = 1 - required_flip_index
    all_data, counts, picked = {}, Counter(), None
    with Project(stage) as sat:
        for raw_u, returned in returning.items():
            u = int(raw_u, 16)
            pins = held(ORIGINALS, word(u, ORIGINALS))
            options = {w: x for w in THREE if (x := sat.obtain(measuring, w, pins)) is not None}
            require(c + b + v not in options and all(x & ORIGINAL_MASK == u for x in options.values()),
                    "The purportedly extinguished word remains on the same full original")
            any_live = bool(options)
            forced = any_live and all(k[required_flip_index] == strict[required_flip_index] for k in options)
            held_anchor = [k for k in options if k[anchor] == strict[anchor]]
            fixed_other_forced = bool(held_anchor) and all(k[required_flip_index] == strict[required_flip_index] for k in held_anchor)
            milestones = {"any_intact": any_live, "same_h_any_retained": any(k[2] == v for k in options),
                          "strict_same_h_mate": strict in options, "strict_but_h_released": any(k[:2] == expected_retained for k in options),
                          "named_change_forced_with_h_released_and_other_grown_held": fixed_other_forced,
                          "named_change_forced_with_h_and_other_grown_released": forced}
            counts.update(milestones)
            all_data[raw_u] = {"allowed_46_44_h": tuple(options), **milestones}
            if picked is None and strict in options:
                picked = {"complete_original": raw_u, "restored": returned,
                          "intact": literal_state(options[strict], stage, measuring, strict),
                          "before_46_44_h": c + b + v, "after_46_44_h": strict}
    return {"counts": counts, "originals_and_intact_options": all_data, "first_strict_example": picked}


def candidate(case, births, payers, h, slot, before, after, holder_birth, roles):
    axes = S[:slot] + (h,) + S[slot + 1:]
    signs = sorted(set(before) - set(after))
    require(len(before) == 16 and len(signs) == 2 and signs[0].translate(FLIP) == signs[1], "The exact loss is not complementary and canonical")
    stage, cuts = omit(case, births)
    paired = {s: cohort(stage[:-1], stage, axes, s, slot) for s in signs}
    x, y = (paired[s]["by_original"] for s in signs)
    require({int(u, 16) ^ ORIGINAL_MASK: cls for u, cls in x.items()} == {int(u, 16): cls for u, cls in y.items()},
            "The two intact complete-original cohorts disagree under complementation")
    raw = exact_cuts(cuts, axes, signs)
    matched = returning_originals(cuts, axes, signs)
    mates65 = {s: fixed_mates(stage, axes, s, slot, matched["remove_65"][s]) for s in signs}
    mates58 = {s: fixed_mates(stage, axes, s, slot, matched["remove_58"][s], older=True) for s in signs}
    pay = {label: branch.first_failure is None for label, branch in roles.items()}
    live = {label: branch.arm for label, branch in roles.items() if pay[label]}
    require(all(a.bare == (stage if ROLE[k] == "intact" else cuts[ROLE[k]][0]) for k, a in live.items()),
            "A paid signed result changes any other physical law")
    projected = exact_paid_read(live, axes, signs, MODES)
    for label, plot in projected.items():
        for mode, row in plot["results"].items():
            expected = [] if ROLE[label] == "intact" else sorted(raw[ROLE[label]]["signed"][mode])
            equal(row["possible"], expected, "literal and paid projections after the same physical write")
    status = {"all_intact_siblings": all(co["all_have_sibling"] for co in paired.values()),
              "aligned_sign": all(old_source_sign(axes, s, "remove_65") is not None for s in signs),
              "immediate_65_only_S": raw["remove_65"]["exclusive_S_only"],
              "same_original_same_h_same_44_opposite_46": all(v["counts"]["strict_same_h_mate"] for v in mates65.values()),
              "older_58_only_R": raw["remove_58"]["exclusive_R_only"],
              "lower_D_only_Q": raw["omit_D"]["exclusive_Q_only"], "introducing_J_only_Q": raw["omit_J"]["exclusive_Q_only"],
              "older_58_same_original_same_h_same_46_opposite_44": all(v["counts"]["strict_same_h_mate"] for v in mates58.values())}
    status["older_58_same_original_h_released_same_46_opposite_44"] = all(v["counts"]["strict_but_h_released"] for v in mates58.values())
    status["raw_primary"] = all(ok for key, ok in status.items() if not key.startswith("older_58_same_original"))
    status["paid_14"] = all(pay.values())
    status["paid_10"] = all(pay[label] for label in TEN)
    status["primary_14"] = status["raw_primary"] and status["paid_14"]
    status["comparison_10"] = status["raw_primary"] and status["paid_10"]
    status["stronger_14"] = status["primary_14"] and status["older_58_same_original_same_h_same_46_opposite_44"]
    return {"birth": len(births), "knot": births[-1], "payer": payers, "holder": h, "holder_birth": holder_birth, "slot": slot,
            "axes": axes, "words": signs, "before": tuple(before), "after": tuple(after), "native_K1_K3": native(axes, after, slot),
            "status": status, "intact_original_siblings": paired, "signed_literal_cuts": raw,
            "literal_complete_original_restorations": matched, "same_original_mates_65": mates65, "older_same_original_mates_58": mates58,
            "paid_roles": pay, "exact_signed_paid_lifts": projected}


def liveness(case, births):
    _, reduced = omit(case, births)
    present = {}
    for key, (source, words) in ROUTES.items():
        options, held_options = [], []
        with Project(reduced[key][0]) as view:
            for s in S_WORDS:
                corresponding = s if key == "remove_65" else old_source_sign(S, s, key)
                require(corresponding in words, "The base old sign does not align on any source word")
                if view.obtain(source, corresponding) is not None:
                    options.append(s)
                if view.obtain(S, s, held(source, corresponding)) is not None:
                    held_options.append(s)
        require(len(options) in (0, 2) and len(held_options) in (0, 2), "A source closure breaks symmetry")
        present[key] = {"source_signs": options, "with_S": held_options}
    return present


def scan(case, suffix, payers):
    require(0 < len(suffix) == len(payers) <= CAP and len(case["roots"]) == 14, "The released stop exceeds its registered physical or paid window")
    all_births = case["births"] + suffix
    born = born_clock(case["base"], all_births)
    live = {name: x.clone() for name, x in case["roots"].items()}
    prefix, losses, closures, counts, selected = [], [], {}, Counter(), None
    for i, (law, actual) in enumerate(zip(suffix, payers, strict=True), MARK + 1):
        changes = {k: v.write(i, law, actual, exact=True) for k, v in live.items()}
        require(changes["physical"].get("uses_recorded_payer", False), "A raw accepted write fails the exact physical gate")
        births = all_births[:i]
        found = sorted(h for h in law if MARK < born.get(h, 0) < i)
        paid_14 = all(v.get("uses_recorded_payer", False) for v in changes.values())
        paid_10 = all(changes[k].get("uses_recorded_payer", False) for k in TEN)
        available = liveness(case, births)
        for label, reads in available.items():
            for mode, observed in reads.items():
                key = f"{label}.{mode}"
                require(key not in closures or not observed, "A held source projection reopens under retained append")
                if not observed:
                    closures.setdefault(key, i)
        scope_open = all(x["with_S"] for x in available.values())
        counts.update(physical_births=1, all_14_paid_births=paid_14, ten_paid_births=paid_10, direct_births=bool(found),
                      signed_source_births=scope_open, all_14_paid_signed_source_births=paid_14 and scope_open,
                      ten_paid_signed_source_births=paid_10 and scope_open)
        stage = case["base"] + births
        panels = []
        with Project(stage[:-1]) as p, Project(stage) as q:
            for h in found:
                for slot in SLOTS:
                    target = S[:slot] + (h,) + S[slot + 1:]
                    prior, post = p.table(target), q.table(target)
                    missing = sorted(prior.keys() - post.keys())
                    require(post.keys() <= prior.keys(), "An accepted knot reopens a target word on already held names")
                    exact = len(prior) == 16 and len(post) == 14
                    panels.append({"holder": h, "holder_birth": born[h], "slot": slot, "axes": target,
                                   "before_mask": sum(1 << int(w, 2) for w in prior), "after_mask": sum(1 << int(w, 2) for w in post),
                                   "words_lost": missing, "exact_16_to_14": exact})
                    counts.update(panels=1, changed=bool(missing), lost_words=len(missing), exact=exact)
                    if exact:
                        scores = candidate(case, births, actual, h, slot, prior, post, born[h], live)
                        losses.append(scores)
                        counts.update(scores["status"])
                        if scores["status"]["primary_14"] and selected is None:
                            selected = {k: scores[k] for k in ("birth", "knot", "payer", "holder", "holder_birth", "slot", "axes", "words")}
        prefix.append({"birth": i, "law": law, "payer": actual, "eligible": found, "14": paid_14, "10": paid_10,
                       "source_liveness": available, "panels": panels, "paid_moves": changes})
        if selected is not None:
            require(i == len(all_births), "An issued physical stream advanced past its first independently verified primary")
    return {"chosen": selected, "counts": counts, "prefixes": prefix, "exact_losses": losses, "source_closures": closures,
            "first_failed_paid_comparisons": {k: v.first_failure for k, v in live.items() if v.first_failure}}
