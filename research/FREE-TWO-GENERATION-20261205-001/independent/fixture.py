"""Source-only checks on the independent donor and its marked birth 99."""

from itertools import product

from source_parent import (DONORS, MARK, ORIGINALS, ORIGINAL_MASK, OUTCOME, PAID_ANCESTOR, Q, Q_EXCLUDED,
                           R, R_EXCLUDED, SOURCES, parent)
from paid_paths import ANC, all_arms, fresh_source, raw_arm
from readings379 import omissions, panel_of_cut, signed_cohort, sorted_ids
from chronology370 import names
from paired_reader import complete_original_ids
from relations370 import FLIP, Project, digest, held, literal_state, mask, obeys, require, stages, word


def possible_flip_failures(roster, changed):
    for law in roster:
        toggles = set(law).intersection(changed)
        if 0 < len(toggles) < 3:
            for uniform in "01":
                demand = "".join(uniform.translate(FLIP) if v in toggles else uniform for v in law)
                yield law, demand, held(law, demand)


def every_prestate_can_follow(before, after, signs):
    """Certify bounded complete-state changes by excluding every pair of candidate violations."""
    routes = ((45,), (29, 45))
    patterns = [list(possible_flip_failures(after, changed)) for changed in routes]
    outputs = {}
    for given in signs:
        with Project(before) as solver:
            for a, b in product(*patterns):
                model = solver.obtain(R, given, a[2] + b[2])
                require(model is None, "A full raw prestate cannot preserve the retained reading with either prescribed flip")
        bad_solo = []
        for law, forbidden_before, extra in patterns[0]:
            with Project(before) as check:
                exact = check.obtain(R, given, extra)
            if exact is None:
                continue
            after_flip = exact ^ (1 << 45)
            require(not obeys(after_flip, (mask(law),)), "A reported failure does not violate its named knot")
            bad_solo.append((law, forbidden_before, exact))
        require(len(bad_solo) == 1 and bad_solo[0][0] == (29, 38, 45), "The single-flip obstruction belongs to an unexpected law")
        _, required, model = bad_solo.pop()
        with Project(before) as solver:
            cannot_flip = set()
            while (sample := solver.obtain(R, given, held((29, 38, 45), required))) is not None:
                u = sample & ORIGINAL_MASK
                require(u not in cannot_flip, "A full original input repeats under the solo-change obstruction")
                cannot_flip.add(u)
                solver.sat.add_clause([-v for v in held(ORIGINALS, word(u, ORIGINALS))])
        for u in cannot_flip:
            pinned = held(ORIGINALS, word(u, ORIGINALS))
            with Project(before) as s:
                require(s.obtain(R, given, pinned + held((29,), word(model, (29,)).translate(FLIP))) is None,
                        "29 can vary already in the claimed fixed-sign cohort")
            with Project(after) as s:
                require(s.obtain(R, given[:2] + given[2].translate(FLIP) + given[3:],
                                 pinned + held((29,), word(model, (29,)))) is None,
                        "45 can flip and keep 29 fixed after allowing every other grown distinction to vary")
        require(len(cannot_flip) == 8, "The known eight original inputs requiring a second change differ")
        outputs[given] = {"all_prestates_can_change_only_45_or_29_and_45": True,
                          "solo_45_failure_only_law": (29, 38, 45),
                          "required_before_word_on_29_38_45": required,
                          "all_originals_where_every_prestate_needs_also_29": sorted_ids(cannot_flip),
                          "example_complete_prestate": literal_state(model, before, R, given)}
    return outputs


def calibrate():
    fixed = parent()
    base, births = fixed["base"], fixed["births"]
    stage = base + births
    before = stage[:-1]
    arms, payment = all_arms()
    ancestral_reading = stages(base + births[:17], births[17], Q)
    require((len(ancestral_reading["before"]), len(ancestral_reading["after"])) == (16, 14)
            and tuple(ancestral_reading["newly_lost"]) == Q_EXCLUDED and all(ancestral_reading["after_shape"].values()),
            "The archived original reading differs before and after M")
    at_M = {}
    for label in ("omit_M", "omit_D", "omit_J"):
        raw = raw_arm(base, births[:18], label)
        removed = omissions(base, births)[label][0]
        with Project(raw) as query:
            at_M[label] = {w: literal_state(query.obtain(Q, w), raw, Q, w, removed) for w in Q_EXCLUDED}
    controls = {l: panel_of_cut(raw_arm(base, births, l), e, R, R_EXCLUDED, focus_only=False)
                for l, e in omissions(base, births).items()}
    # The local R-reimposition is automatic when R is the measured reading.
    require(controls["omit_99"]["only_R"] and not controls["omit_M"]["restores"] and not controls["omit_K"]["restores"],
            "The expected source-local and separate M/K cuts do not reproduce")
    intact = {w: signed_cohort(before, stage, R, w, 2) for w in R_EXCLUDED}
    require(all(c["support"]["count"] == c["classes"]["same"]["count"] == 34 for c in intact.values()),
            "The intermediate reading does not retain the opposite holder on all original values and retained coordinates")
    restore_inputs = {}
    for label, expected in (("omit_M_K", 17), ("omit_D", 6), ("omit_J", 2)):
        require(label in ANC and controls[label]["only_Q"], "The restored mark can bypass the old excluded Q words")
        raw = raw_arm(base, births, label)
        arm = arms[label]
        restore_inputs[label] = {}
        for w in R_EXCLUDED:
            originals = complete_original_ids(raw, R, w)
            private_inputs = complete_original_ids(arm.roster, arm.mapped(R), w)
            require(originals == private_inputs and len(originals) == expected, "The marked complete original cut sets differ from their paid lift")
            values = {int(x, 16) for x in intact[w]["support"]["ids"]}
            require(originals.isdisjoint(values), "A cut restoration also measures an original that survives the marked physical restriction")
            restore_inputs[label][w] = sorted_ids(originals)
    strict = every_prestate_can_follow(before, stage, R_EXCLUDED)
    for w, key in strict.items():
        key["all_prestates_solo_on_remaining_originals"] = 34 - key["all_originals_where_every_prestate_needs_also_29"]["count"]
        require(len(set(key["all_originals_where_every_prestate_needs_also_29"]["ids"]) & set(intact[w]["support"]["ids"])) == 8,
                "The universal flip diagnostic found a state outside the supporting original set")
    return {"archive_seals": {"lower": DONORS, "source": SOURCES, "physical": OUTCOME, "paid_ancestry": PAID_ANCESTOR},
            "group": 6, "birth": MARK, "lower_sha256": digest(base), "lower_provenance": fixed["lower_provenance"],
            "absolute_trace": fixed["native_trace"], "known_intermediate": fixed["marked_relation"],
            "source": fixed["source"], "old_Q_formation": ancestral_reading, "old_Q_signed_formation_cuts": at_M,
            "repeat": fixed["repeat"], "paid_before_future": payment,
            "fixed_source_sensitivity_retaining_45": fresh_source(45, (4, 8))[1],
            "actual_source_input_cohorts": intact, "source_raw_cuts": controls, "older_cut_complete_originals": restore_inputs,
            "source_diagnostic_full_state_flip": strict}
