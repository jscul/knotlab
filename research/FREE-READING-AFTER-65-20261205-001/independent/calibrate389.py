"""Replay archived positive and incompatible source controls without fresh offers."""

from origin389 import S, S_WORDS, origin, require, save
from calibrate387 import positive as previous_positives
from read389 import cohort
from source389 import compare_source, fork_compatibility
from support385 import R as EARLIER_R, SIGNS as EARLIER_SIGNS, literal_origin as incompatible_fork, source_support


def previous_level():
    archive = previous_positives()
    found = [(q["birth"], q["axes"], tuple(len(v["originals_and_status"]) for v in q["same_original_h"].values()))
             for q in archive]
    require(found == [(107, (58, 1, 45, 10), (32, 32)), (114, (60, 1, 45, 10), (32, 32))],
            "An archived freely drawn positive fails the preceding-level same-original and held-holder rule")
    return found


if __name__ == "__main__":
    root = origin()
    full = root["stage"]
    siblings = {s: cohort(full[:-1], full, S, s, 0) for s in S_WORDS}
    require(all(row["all_have_sibling"] and row["counts"] == {"same": 137}
                and row["grown_assignment_order"] == (46, 44) for row in siblings.values()),
            "The licensed before/after component does not demonstrate a sibling holding 44")
    older = source_support(*incompatible_fork(), EARLIER_R, EARLIER_SIGNS)
    require(older["no_candidate_with_any_common_retained_word"],
            "The negative retained-source comparison has an unexpected common orientation")
    paid, _ = compare_source(root)
    compatibility = fork_compatibility(root)
    claimed = {s: {k: v for k, v in row.items() if k.endswith("_counts") or k in
                  ("counts", "65_forces_46_even_with_44_released", "65_all_full_states_allow_solo_46", "58_all_full_states_allow_solo_44")}
               for s, row in paid.items()}
    print(save("calibration_referee.json.gz", {"recorded_preceding_level_positive_107_114": previous_level(),
            "licensed_65_same_original_with_44_fixed": siblings, "licensed_source_comparison": claimed,
            "incompatible_birth_46": older, "compatible_birth_65": compatibility, "fresh_draws": 0}, compressed=True))
