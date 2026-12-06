"""Verify the observed exact loss and the offers made at payable menu stages."""

import json

from menu_referee import FAMILY, archived, digest, origin58
from count import WORDS, distinct_originals, exact_words, flip_at, signs, clauses, Glucose4


SEAL = "e0e9af3e20433c6290795083fc3a2ed225125fa2"
PATH = f"{FAMILY}/streams/stream-4"
AXES, NEW, AGE, SIGNS = (60, 4, 44, 25), (3, 44, 60), 103, ("0001", "1110")
Q = (3, 4, 18, 25)


def run():
    source = origin58()
    offers, physical = archived(f"{PATH}/physical.json", SEAL)
    menus, fore = archived(f"{PATH}/pre_offer_menus.json.gz", SEAL)
    readings, read = archived(f"{PATH}/first_readings.json.gz", SEAL)
    suffix = tuple(map(tuple, offers["births"]))
    mark = len(source["births"])
    assert mark == offers["birth_offset"] == 58
    event = offers["accepted_events"][AGE - mark - 1]
    assert event["birth"] == AGE and tuple(event["knot"]) == NEW and event["held_pair"] == [44, 60]
    full = source["stage"]
    before, after = (full + suffix[:i - mark] for i in (AGE - 1, AGE))
    assert digest(after) == event["stage_sha256"]
    recorded, = readings["losses"]
    assert recorded["axes"] == list(AXES) and recorded["words"] == list(SIGNS) and recorded["birth"] == AGE
    with Glucose4(bootstrap_with=clauses(before)) as a, Glucose4(bootstrap_with=clauses(after)) as b:
        first, final = exact_words(a, AXES), exact_words(b, AXES)
    assert first == WORDS and set(first) - set(final) == set(SIGNS)
    data = {}
    for word in SIGNS:
        cohort = distinct_originals(before, signs(AXES, word))
        sibling = flip_at(word, 0)
        kept = distinct_originals(after, signs(AXES, sibling))
        assert len(cohort) == 16 and cohort.keys() <= kept.keys()
        with Glucose4(bootstrap_with=clauses(before)) as a:
            assert not a.solve(assumptions=signs(AXES, word) + signs((3,), "1" if word[0] == "0" else "0"))
        projected = {}
        for label in ("bare_K", "omit_D", "omit_J"):
            arm = source["roots"][label].arm
            earlier = arm.bare + suffix[:AGE - mark - 1]
            later = earlier + (NEW,)
            left, right = (distinct_originals(theory, signs(AXES, word)) for theory in (earlier, later))
            assert not right
            projected[label] = {"originals_before": sorted(left), "originals_after": [], "joint_state_example_before": next(iter(left.values()), None)}
        u = min(cohort)
        data[word] = {"intact_pre_originals": sorted(cohort), "intact_fixed_sibling": sorted(cohort.keys() & kept.keys()),
                      "one_full_intact_sibling": {"original": hex(u), "pre": hex(cohort[u]), "post": hex(kept[u])}, "raw_cut_counts": projected}
    for age, label in ((75, "omit_J"), (103, "omit_D")):
        root = source["roots"][label].arm.bare
        earlier = root + suffix[:age - mark - 1]
        later = earlier + (suffix[age - mark - 1],)
        with Glucose4(bootstrap_with=clauses(earlier)) as a, Glucose4(bootstrap_with=clauses(later)) as b:
            assert all(a.solve(assumptions=signs(Q, word)) and not b.solve(assumptions=signs(Q, word)) for word in ("0110", "1001"))
    failure = readings["first_failures"]["bare_K"]
    stop_birth = failure["birth"]
    funding_event = offers["accepted_events"][stop_birth - mark - 1]
    missed = set(funding_event["held_pair"])
    raw_omission = source["roots"]["bare_K"].arm.bare + suffix[:stop_birth - mark - 1]
    assert stop_birth == 97 and not any(missed < set(law) for law in raw_omission)
    assert readings["first_failures"]["fresh_null"]["birth"] == stop_birth
    nonempty = {m["serial"]: m for m in menus["menus"] if m["menu"]["qualified"]}
    matched, pair_only, raw_count = [], [], 0
    for row in offers["raw"]:
        n, serial, payer, third, _, verdict, _ = row
        if serial not in nonempty:
            continue
        raw_count += 1
        declared = nonempty[serial]
        for candidate in declared["menu"]["qualified"]:
            if candidate["payer"] != payer:
                continue
            record = {"raw_draw": n, "prospective_birth": declared["before_birth"], "pair": payer,
                      "actual_third": third, "required_third": candidate["third"], "actual_verdict": verdict}
            if candidate["third"] == third:
                matched.append(record)
            else:
                pair_only.append(record)
    assert list(nonempty) == list(range(2, 18)) and raw_count == 49 and not matched
    return {"authorities": {"physical": physical, "menus": fore, "first_readings": read}, "stream": 4, "menus_before": [m["before_birth"] for m in nonempty.values()],
            "qualified_stage_opportunities": sum(len(m["menu"]["qualified"]) for m in nonempty.values()), "offers_while_menu_nonempty": raw_count,
            "exact_qualified_offers_drawn": matched, "qualified_pair_with_other_third": pair_only,
            "actual_exact_loss": {"event": event, "axes": AXES, "signs": data, "earlier_unpaid_event": funding_event,
                                  "J_Q_first_closed": 75, "D_Q_first_closed": 103, "required_58_payer_is_unavailable_from": stop_birth},
            "fresh_B392_draws": 0}


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, separators=(",", ":")))
