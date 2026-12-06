"""Reconcile independent checks with every reached issued table, arm, and witness."""

from collections import Counter
from itertools import combinations

from clock391 import digest, require
from chronology370 import names, native_pairs
from origin391 import GROWN, MARK, SLOT, STAGE_SHA
from payment381 import audit_layout
from read391 import GATE_NAMES, RESTORED, REVERSALS, THIRTEEN
from relations370 import Project, blocked, held, mask, obeys, word
from replay385 import equal
from replay389 import RENAMED as OLDER, check_lift, exact_model
from source391 import ALIGNED, MODES, READINGS, ROLE, ROUTES, omit
from transfer381 import ORIGINALS, ORIGINAL_MASK, reverse_at


RENAME = {**OLDER, "omit_99": "bare_Y", "fresh_true_99": "framed_Y_true", "fresh_null_99": "framed_Y_neutral"}


def role(label):
    return RENAME.get(label, label)


def fork(case, issued):
    stage, cuts = omit(case, case["births"])
    require(issued["start"] == MARK and issued["fork_stage_sha256"] == STAGE_SHA,
            "The read ledger starts from a different licensed 99")
    setup = issued["configuration"]
    equal({k: (setup[k], sorted(setup[f"{k}_words"])) for k in READINGS},
          {k: (v[0], sorted(v[1])) for k, v in READINGS.items()}, "all prior readings and both signs")
    equal((setup["alignment"], setup["slot"]), (ALIGNED, SLOT), "the sole replacement and all four signed alignments")
    equal(sorted(map(role, issued["primary_paid_roles"])), sorted(ROLE), "seventeen chronological roles")
    equal(sorted(map(role, issued["governing_thirteen_roles"])), sorted(THIRTEEN), "narrower governing roles")
    equal({role(k): v for k, v in issued["initial_paid_stage_sha256"].items()},
          {k: digest(arm.arm.paid) for k, arm in case["roots"].items()}, "every exact paid root")
    root_fields = {}
    for label, shown in issued["control_roles"].items():
        name = role(label)
        cut = ROLE[name]
        absent = () if cut == "intact" else cuts[cut][1]
        indices = tuple(sorted(stage.index(k) for k in absent))
        equal(shown, {"omitted_ordered_indices": indices, "omitted_physical_knots": tuple(stage[i] for i in indices),
                      "source_restriction": ROUTES[RESTORED[label]] if label in RESTORED else None,
                      "required_for_primary": True, "governing_thirteen": name in THIRTEEN},
              "whole starting roles and their literal omissions")
        root_fields[name] = shown
    equal(sorted(root_fields), sorted(ROLE), "the whole control inventory")


def advance(live, own, step, evidence):
    equal(sorted(map(role, step["arms"])), sorted(ROLE), "all exact-pair comparisons at each prefix")
    for issued_name, row in step["arms"].items():
        here = role(issued_name)
        verdict = own["paid_moves"][here]
        equal(verdict["passes"], row["passes"], "each active or stopped exact-payer arm")
        if here not in live:
            require(row["reason"] == "already_stopped" and row["first_failure"]["birth"] == verdict["stopped_at"],
                    "A stopped comparison opens or loses its first failure")
            continue
        a = live[here]
        law, payer = a.names(own["knot"]), a.names(own["payer"])
        witnessed = sorted(set(combinations(law, 2)) & native_pairs(a.paid))
        allies = [{"held_pair": p, "third": next(v for v in law if v not in p),
                   "donors": [{"index": i, "knot": current} for i, current in enumerate(a.paid) if set(p) < set(current)]}
                  for p in witnessed]
        equal(allies, row["aliases"], "every payable spelling and sponsor index")
        equal((law, payer, digest(a.paid), verdict["uses_recorded_payer"]),
              (row["mapped_knot"], row["required_payer"], row["before_sha256"], row["drawn_used"]),
              "the exact translated offer and required drawn pair")
        attempted = a.paid + (law,)
        if "gate" in row:
            gate = row["gate"]
            equal((gate["ordered_stage_sha256"], gate["passes"]), (digest(attempted), verdict["passes"]),
                  "each verified whole-stage check")
            if not gate["passes"]:
                t, w = tuple(gate["missing_triple"]), gate["missing_word"]
                require(set(t) <= names(attempted) and (t not in attempted or len(set(w)) == 2),
                        "A refused offer cites a word already forbidden by the native rule")
                with Project(attempted) as p:
                    require(p.obtain(t, w) is None, "An issued refusal's missing word has an independent completion")
                evidence["paid_missing_word_refusals"] += 1
        else:
            require(payer not in witnessed and not verdict["passes"], "A payable comparison skipped its whole-stage check")
        if verdict["passes"]:
            live[here] = a.append(own["knot"])
        else:
            del live[here]
        evidence["independent_live_paid_attempts"] += 1


def literal_tables(stage, cuts, given, live, axes, counts):
    universe = sorted(names(stage))
    bound = mask(universe)
    equal(sorted(map(role, given)), sorted(ROLE), "all read-before and read-after comparison tables")
    for name, row in given.items():
        key = role(name)
        active = live.get(key)
        raw = stage if ROLE[key] == "intact" else cuts[ROLE[key]][0]
        require(row["paid_reached"] == (active is not None), "An issued role returns past its permanent failure")
        if active is not None:
            require(active.bare == raw, "A paid state includes a different literal roster")
            audit_layout(active)
        equal(sorted(row["target"]), sorted(MODES), "all exact source-only filters")
        for mode, pane in row["target"].items():
            restriction = MODES[mode]
            with Project(raw, blocked(*restriction) if restriction else ()) as a:
                equal(sorted(a.table(axes)), sorted(pane["raw"]), "each filed literal table")
            counts["exact_candidate_tables"] += 1
            if active is not None:
                translated = active.names(axes)
                paid_filter = None if restriction is None else (active.names(restriction[0]), restriction[1])
                with Project(active.paid, blocked(*paid_filter) if paid_filter else ()) as b:
                    equal(sorted(b.table(translated)), sorted(pane["paid"]), "each filed exact paid table")
                counts["exact_candidate_tables"] += 1
            for w, x in pane["raw"].items():
                v = exact_model(x, raw, axes, w, scope=bound)
                require(restriction is None or word(v, restriction[0]) not in restriction[1],
                        "An issued raw witness retains an excluded earlier word")
                counts["validated_state_records"] += 1
                if active is not None:
                    check_lift(active, pane["lifts_of_raw_witnesses"][w], v, universe)
                    pv = exact_model(pane["paid"][w], active.paid, translated, w)
                    require(paid_filter is None or word(pv, paid_filter[0]) not in paid_filter[1],
                            "An issued mapped witness violates its own prior single relation")
                    counts["validated_state_records"] += 2


def attest_originals(issued, calculated, axes, value, before, stage, cuts, live, counts):
    selected = calculated["source_sign"]
    equal((issued["source_sign"], issued["gates"]), (selected, calculated["gates"]), "both signed and composite gates")
    real = sorted(names(stage))
    bound = mask(real)
    claim, reference = issued["intact_siblings"], calculated["siblings"]
    keys = ("word", "sibling", "signed_counts", "cohort", "all_survive")
    equal([claim[k] for k in keys], [reference[k] for k in keys], "all complete original-input cohorts and changes")
    by_input = {row["original_input"]: row for row in reference["rows"]}
    equal([v["original_input"] for v in claim["rows"]], sorted(by_input, key=lambda x: int(x, 16)), "all original IDs in the sibling cohort")
    for row in claim["rows"]:
        original = int(row["original_input"], 16)
        equal(row["class"], by_input[row["original_input"]]["class"], "class of each before/after original")
        for field, laws, w in (("before", before, value), ("after_sibling", stage, reference["sibling"]), ("any_intact", stage, None)):
            equal(row[field] is None, by_input[row["original_input"]][field] is None, "available witness at fixed complete original")
            if row[field] is not None:
                v = exact_model(row[field], laws, axes if w else (), w if w else "", scope=mask(names(laws)))
                require(v & ORIGINAL_MASK == original, "An issued state changes one of the original values")
                counts["validated_state_records"] += 1
        for name, certificate in row.get("paid_true_sibling_lifts", {}).items():
            check_lift(live[role(name)], certificate, int(row["after_sibling"], 16), real)
            counts["validated_state_records"] += 1
    for label, view in issued["restorations"].items():
        key, active = RESTORED[label], live.get(role(label))
        literal, removed = cuts[key]
        calc = calculated["restorations"][key]
        fields = ("source_mark", "expected_source_word", "count", "reimposing_source_blocks_all")
        equal([view[k] for k in fields], [calc[k] for k in fields], "literal restoration source and complete original count")
        equal((view["aligned_only"], view["paid_reached"], view["aligned_bypass"] is None),
              (calc["only_aligned"], active is not None, calc["aligned_bypass"] is None), "exclusive aligned-source reinstatement")
        source, _ = READINGS[view["source_mark"]]
        if view["aligned_bypass"] is not None:
            i = exact_model(view["aligned_bypass"], literal, axes, value, scope=bound)
            require(word(i, source) != calc["expected_source_word"], "An issued bypass uses the very old word that it asserts was banned")
            counts["validated_state_records"] += 1
        equal(sorted(view["originals"]), sorted(calc["originals"]), "exact returning original identities")
        for u, row in view["originals"].items():
            v = exact_model(row["raw"], literal, axes, value, scope=bound)
            require(v & ORIGINAL_MASK == int(u, 16) and word(v, source) == row["source_word"]
                    and not obeys(v, (mask(removed[0]),)), "An issued return changes the complete original or satisfies the deleted law")
            counts["validated_state_records"] += 1
            if active is not None:
                p = exact_model(row["paid_model"], active.paid, active.names(axes), value)
                require(p & ORIGINAL_MASK == int(u, 16), "An issued matched witness changes an original bit")
                check_lift(active, row["paid_lift"], v, real)
                counts["validated_state_records"] += 2
    for age, row0 in issued["fixed_original_mates"].items():
        n = int(age)
        comparison, moved, neutral, true = REVERSALS[n]
        expected = calculated["mates"][n]
        keys = ("moving", "held", "h", "counts")
        equal([row0[k] for k in keys], [expected[k] for k in keys], "fixed h, released h, and exact moved-grown original counts")
        equal([r["original_input"] for r in row0["rows"]], [r["original_input"] for r in expected["rows"]],
              "each returned original in the exact paired comparison")
        cut = cuts[comparison][0]
        for row, match in zip(row0["rows"], expected["rows"], strict=True):
            u = int(row["original_input"], 16)
            outside = tuple(v for v in GROWN if v != moved)
            keep = "".join(value[axes.index(v)] for v in outside)
            i = axes.index(moved)
            reversed_word = reverse_at(value, i)
            methods = (("restoration", cut, axes, value),
                       ("intact_fixed_h_and_reversed", stage, axes, reversed_word),
                       ("intact_released_h_and_reversed", stage, (*outside, moved), keep + reversed_word[i]),
                       ("intact_released_h_without_reversal", stage, (*outside, moved), keep + value[i]))
            for label, laws, measured, w in methods:
                equal(row[label] is None, match[label] is None, "conditional exact original mate support")
                if row[label] is not None:
                    v = exact_model(row[label], laws, measured, w, scope=bound)
                    require(v & ORIGINAL_MASK == u, "A certificate moves a fixed original input")
                    counts["validated_state_records"] += 1
            for key, role_id, raw_key in (("paid_null_restoration", neutral, "restoration"),
                                          ("paid_true_fixed_h_and_reversed", true, "intact_fixed_h_and_reversed")):
                if key in row:
                    check_lift(live[role_id], row[key], int(row[raw_key], 16), real)
                    counts["validated_state_records"] += 1


def attest_loss(case, births, computed, shown, prev, live, counts):
    panel = computed["panel"]
    for k in panel:
        equal(panel[k], shown[k], "the exact candidate's complete panel")
    for k in ("birth", "knot", "payer", "words", "gates"):
        equal(computed[k], shown[k], "exact candidate identity and gates")
    equal(computed["gates"]["primary"], shown["primary"], "actual signed candidate decision")
    require(shown["canonical"]["is_knot"] == computed["native"]["is_knot"], "The canonical logical-knot check disagrees")
    axes = panel["axes"]
    for moment, a, reading in (("before", prev, births[:-1]), ("after", live, births)):
        real, cuts = omit(case, reading)
        literal_tables(real, cuts, shown["paid_and_literal_tables"][moment], a, axes, counts)
    stage, cuts = omit(case, births)
    equal(sorted(shown["signed"]), sorted(computed["signed"]), "both signed loss and restoration witnesses")
    for value, own in computed["signed"].items():
        attest_originals(shown["signed"][value], own, axes, value, stage[:-1], stage, cuts, live, counts)
        counts["validated_candidate_signs"] += 1


def certify(case, suffix, reconstructed, issued):
    fork(case, issued)
    earned = Counter()
    live = {k: v.arm for k, v in case["roots"].items()}
    computed = {i: [] for i in range(MARK + 1, MARK + 1 + len(suffix))}
    presented = {i: [] for i in computed}
    for r in reconstructed["losses"]:
        computed[r["birth"]].append(r)
    for r in issued["losses"]:
        presented[r["birth"]].append(r)
    for index, (own, written, paid, law) in enumerate(zip(reconstructed["prefixes"], issued["prefixes"], issued["retained_steps"],
                                                         suffix, strict=True), 1):
        age = MARK + index
        previous = dict(live)
        equal({k: v for k, v in own.items() if k != "paid_moves"}, written,
              "all physical panels, paid coverage and both kinds of inherited signed liveness")
        equal((own["birth"], own["knot"], own["payer"]), (paid["birth"], paid["knot"], paid["payer"]),
              "the chronological paid lineages follow the actual offer")
        require(own["birth"] == age and own["knot"] == law, "A chronological read is assigned to another stage")
        advance(live, own, paid, earned)
        for a, b in zip(computed[age], presented[age], strict=True):
            attest_loss(case, case["births"] + suffix[:index], a, b, previous, live, earned)
    for key in ("tally", "signed_tally", "decision", "source_word_first_closed", "source_word_with_grown_first_closed"):
        equal(reconstructed[key], issued[key], f"exact {key}")
    for label, row in issued["first_failures"].items():
        independent = reconstructed["first_failures"][role(label)]
        equal(independent is None, row is None, "first permanent refusal status")
        if row:
            equal((independent["birth"], independent["payer"], independent["law"], independent["before_sha256"]),
                  (row["birth"], row["required_payer"], row["mapped_knot"], row["before_sha256"]),
                  "the first permanent refusal's actual payer and whole-stage attempt")
    return earned
