"""Verify both ranked attempts and replay every real witness at its own omitted laws."""
from pysat.solvers import Cadical195

from private import A, B, HOLDER, OUT, SUPPORT, TARGETS, inherited, read, require, save, unpack


def all_laws_except(base, omitted):
    return [law for index, law in enumerate(base) if index not in omitted]


def word(state, names):
    return "".join(str(state >> x & 1) for x in names)


def checked():
    lower, actual_pre, raw_width = unpack()
    actual = read(OUT / "actual.json")
    chosen = read(OUT / "selected_private.json")
    phase = read(OUT / "private-198.json")
    attempts = [read(OUT / r["file"]) for r in phase["trials"] if "file" in r]
    require([a["matched"] for a in attempts] == [False, True] and chosen["ordinal"] == 2
            and attempts[-1]["funding"] == chosen["sponsor"], "incorrect construction order")
    core = read(OUT / chosen["core_file"])
    q = core["q"]
    standalone = list(map(tuple, core["private_laws"]))
    real_rows = actual["release_witnesses"]
    same_cuts = []
    failures = []
    scores_absent = True
    for ordinal, arm in enumerate(attempts, 1):
        upper = tuple(arm["private_upper_knot"])
        sponsor = list(map(tuple, arm["funding_laws"]))
        earlier = lower + actual_pre + standalone
        extra = actual_pre + standalone + sponsor
        raw_before = lower + extra
        require(inherited.digest(raw_before) == arm["pre_use_sha256"], "comparator roster hash changed")
        require(inherited.digest(raw_before + [upper]) == arm["post_use_sha256"], "wrong private join")
        scores_absent &= all(key not in arm for key in ("singletons_by_sign", "lower_deletions", "score"))
        pair_before_sponsor = inherited.held_pairs(earlier, sponsor[0])
        pair_before_use = inherited.held_pairs(raw_before, upper)
        match_checks = {(tuple(r["deleted_start_indices"]), r["bin_index"]): r for r in
                        arm["whole_and_reduced_release_witnesses"]}
        require(len(match_checks) == len(real_rows), "some real witness was not checked")
        exceptions = []
        for row in real_rows:
            deleted = tuple(row["deleted_start_indices"])
            sign = row["bin_index"]
            saved = match_checks[(deleted, sign)]
            state = int(row["actual_state_hex"], 16)
            reference = int(row["reference_state_hex"], 16)
            retained_lower = all_laws_except(lower, deleted)
            require(inherited.contains(state, retained_lower + actual_pre + [(HOLDER, A, B)])
                    and inherited.contains(reference, lower + actual_pre[:198]), "invalid source certificate")
            require(word(state, SUPPORT) == word(reference, SUPPORT) == word(TARGETS[sign], SUPPORT)
                    and word(state, [HOLDER, A, B]) == ("100" if sign == 0 else "011")
                    and word(reference, [HOLDER]) == str(sign), "incorrect measured sign")
            pins = [inherited.bits(x, state >> x & 1) for x in range(raw_width)]
            with Cadical195(bootstrap_with=inherited.clauses(retained_lower + extra)) as solver:
                pre_any_q = solver.solve(assumptions=pins)
                pre_intact_q = solver.solve(assumptions=pins + [inherited.bits(q, sign)])
                pre_opposite_q = solver.solve(assumptions=pins + [inherited.bits(q, 1 - sign)])
                require(pre_intact_q == saved["whole"]["before_extends"] and not pre_opposite_q,
                        "private reading or full-state extension disagrees with independent replay")
                if pre_intact_q:
                    extension = int(saved["whole"]["extension_hex"], 16)
                    require((extension & ((1 << raw_width) - 1)) == state
                            and inherited.contains(extension, retained_lower + extra)
                            and extension >> q & 1 == sign, "recorded whole extension is invalid")
                for clause in inherited.clauses([upper]):
                    solver.add_clause(clause)
                post_any_q = solver.solve(assumptions=pins)
            if not (pre_any_q and pre_intact_q and not post_any_q):
                exceptions.append({"deleted": list(deleted), "bin": sign, "original": row["actual_original_word_hex"],
                                   "pre_unspecified_q": pre_any_q, "pre_intact_reading_q": pre_intact_q,
                                   "post_unspecified_q": post_any_q})
        failures.append({"ordinal": ordinal, "failed_same_raw_state_checks": exceptions,
                         "real_signed_witnesses_replayed_at_the_identical_deletions": len(real_rows),
                         "pairs_held_for_manufactured_sponsor_before_it_was_written": pair_before_sponsor,
                         "pairs_held_for_final_private_join_before_it_was_written": pair_before_use})
        require(bool(exceptions) != arm["matched"], "non-score qualification disagrees on the two issued arms")
    for row in real_rows:
        indices = tuple(row["deleted_start_indices"])
        if indices != (1, 11):
            continue
        state = int(row["actual_state_hex"], 16)
        violations = [i for i, law in enumerate(lower) if not inherited.contains(state, [law])]
        require(violations == list(indices), "a genuine pair state must violate both omitted laws only")
        same_cuts.append({"bin": row["bin_index"], "actual_original": row["actual_original_word_hex"],
                          "violated_indices": violations, "knots": [lower[i] for i in indices],
                          "raw_words_on_those_knots": [word(state, lower[i]) for i in indices]})
    require(scores_absent and len(same_cuts) == 2, "selection or pair evidence incomplete")
    return {"real_history_lower_knots": len(lower), "real_raw_width": raw_width,
            "intact_198_reference_shared_names": SUPPORT, "matching_replay_backend": "Cadical195",
            "ranked_constructed_arms": failures, "two_inclusion_minimal_pair_models": same_cuts,
            "first_matching_ordinal_from_non_score_conditions": 2,
            "private_deletion_score_was_separate_from_sealed_arm_criteria": True}


if __name__ == "__main__":
    target = OUT / "qualification_check.json"
    save(target, checked())
    print(target)
