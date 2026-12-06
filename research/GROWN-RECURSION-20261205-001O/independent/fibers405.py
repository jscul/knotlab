"""Check the fixed birth-66 source hypotheses used for every finite length."""

from time import perf_counter

from source405 import AXES, RETAINED, ROUTES, SIGNS, archived_source, save
from panel405 import ANCESTRAL_MOVERS, ODD, enumerated_originals, pinned_mates
from relations370 import Project, blocked, held, literal_state, mask, obeys, require, word


COUNTS = {"omit_66": 37, "omit_64": 26, "omit_second": 21, "omit_mark": 85, "bare_K": 8, "omit_D": 1, "omit_J": 1}


def establish(source):
    stage, previous = source["stage"], source["source_65"]
    with Project(previous) as p, Project(stage) as intact:
        require(p.obtain((11, 20), "00") is not None and all(p.obtain((11, 20, v), "000") is None for v in (0, 2)),
                "The first rejected private anchor does not have the asserted older forcing inputs")
        require(all(intact.obtain((11, 20, v), "000") is None for v in (0, 2)), "The permanent blocker disappears already at birth 66")
        absences = {"older_pair_and_word": ((11, 20), "00"), "forced_one_names": (0, 2), "refused_private_sponsor": (0, 2),
                    "unavailable_mixed_word": "001"}
        rows = {}
        for s in SIGNS:
            v = s[0]
            inverse = "1" if v == "0" else "0"
            pin = held(RETAINED, v * 3)
            require(intact.obtain((48,), v, pin) is None and intact.obtain((48,), inverse, pin) is not None,
                    "The intact source does not force the required initial holder in this sector")
            authentic = {}
            for first in (v, inverse):
                real_names = RETAINED + (48, 1)
                fixed_values = v * 3 + inverse + first
                authentic[first] = sorted(map(hex, enumerated_originals(stage, real_names, fixed_values)))
            require((len(authentic[v]), len(authentic[inverse])) == (6, 37), "The odd and even intact original classes are different")
            rule_guard = {odd: intact.obtain((1, odd), v * 2, pin) is None for odd in ODD}
            require(all(rule_guard.values()), "A scheduled odd branch could leave the intact alternation without a cut")
            arms = {}
            for role, letter in ROUTES.items():
                cut = source["arms"][role].arm.bare
                why = source["axes"][letter]
                signed = source["alignment"][s][letter]
                cohort = enumerated_originals(cut, AXES, s)
                require(len(cohort) == COUNTS[role], "A real ancestral return supplies a different complete original cohort")
                with Project(cut, blocked(why, (signed,))) as unaligned:
                    require(unaligned.obtain(AXES, s) is None and all(unaligned.obtain((48, 1, y), inverse + v * 2, pin) is None for y in ODD),
                            "An unaligned older return could seed the opposite trajectory or depart at an intact odd step")
                saved = {"complete_originals": sorted(map(hex, cohort)), "expected_older_word": signed, "all_bypass_queries_unsatisfiable": True}
                if role == "omit_66":
                    require({k for k in stage if 48 in k} == {(1, 47, 48), (44, 47, 48)},
                            "The guaranteed simple 48 flip has a third incident law")
                    with Project(cut) as raw:
                        require(raw.obtain((47,), inverse, held(AXES, s)) is None, "A raw omit-66 return fails the direct 47 anchor argument")
                    flips = {}
                    for u, x in cohort.items():
                        y = x ^ (1 << 48)
                        require(obeys(y, tuple(map(mask, stage))) and word(y, AXES) == v + inverse + v * 2,
                                "A claimed omit-66 mate does not extend the exact raw state by its one forced real change")
                        flips[hex(u)] = {"cut": literal_state(x, cut, AXES, s), "intact": hex(y)}
                    saved["intact_one_flip_mates"] = flips
                elif role in ANCESTRAL_MOVERS:
                    mover = ANCESTRAL_MOVERS[role]
                    need = signed[why.index(mover)]
                    paired = pinned_mates(cut, cohort, p, intact, AXES, s, mover, need)
                    require(paired["matched_count"] == COUNTS[role], "An archival required mate is missing on a guaranteed restored original")
                    saved["guaranteed_source_mates"] = paired
                arms[role] = saved
            rows[s] = {"intact_original_ids_by_anchor1": authentic, "odd_intact_bypass_excluded": rule_guard, "signed_older_cuts": arms}
    return {"physical_source_sha256": source["source_digest"], "signs": rows, "permanent_first_anchor_obstruction": absences,
            "additional_random_draws": 0, "new_chain_steps_checked_here": 0}


if __name__ == "__main__":
    t = perf_counter()
    data = establish(archived_source())
    data["runtime_seconds"] = round(perf_counter() - t, 3)
    print(save("uniform_source_lemmas405.json.gz", data, zipped=True))
    print(data["runtime_seconds"], data["permanent_first_anchor_obstruction"])
