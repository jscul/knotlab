"""Independent payment and matched complete-state checks for a reached raw hit."""

from itertools import product
import sys

from physical28 import (LOWER, LOWER_INDEX, PREVIOUS, SOURCE, Project, cuts, mask, obeys, require, sponsor_list,
                        word)

sys.path.insert(0, str(PREVIOUS))
from fresh_control import Q as PRIVATE_Q, R, P, append_check, funding, lift, recipe, whole_stage
from cut_chronology import run as saved_replay
sys.path.pop(0)


T, C = 15, 7
UPPER_PAYER = (15, 19)
NEUTRAL = (15, 27, PRIVATE_Q)
OLD_MASK = (1 << 31) - 1


def grown_context(base, births):
    """The retained 26 old births after omitting the lower law at entry."""
    require(base[LOWER_INDEX] == LOWER and births[-1] == SOURCE, "The controlled history changed its two real causes")
    chronology = saved_replay(base, births[:-1], SOURCE, UPPER_PAYER, lower_omission=LOWER_INDEX)
    require(chronology["chronological_gate_and_some_pair_pass"], "The exact lower-omission birth sequence cannot legally replay")
    sub = base[:LOWER_INDEX] + base[LOWER_INDEX + 1:] + births[:-1]
    return sub, chronology


def arm_setup(base, births):
    unchanged, chronology = grown_context(base, births)
    source = recipe(T, C)
    labels = {"sponsored_actual": (True, SOURCE), "sponsored_omit_source": (True, NEUTRAL),
              "sponsored_omit_starting": (False, SOURCE)}
    outcomes = {}
    stages = {}
    for label, (put_lower_back, use) in labels.items():
        roster = unchanged
        events = []
        schedule = (((LOWER, UPPER_PAYER, False),) if put_lower_back else ()) + source + (
            (use, (27, PRIVATE_Q) if use == NEUTRAL else UPPER_PAYER, False),
        )
        for name, law, pair, fresh in label_steps(put_lower_back, schedule):
            event = append_check(roster, law, pair, fresh, label, name)
            events.append(event)
            if not event["passes"]:
                break
            roster += (law,)
        success = len(events) == len(schedule) and all(r["passes"] for r in events)
        outcomes[label] = {"steps": events, "passes": success}
        if success:
            stages[label] = roster
    return stages, {"changed_lower_birth_chronology": chronology, "stages": outcomes,
                    "passes": set(stages) == set(labels)}


def label_steps(repaid, schedule):
    labels = (("repay_starting",) if repaid else ()) + ("introduce_r", "introduce_p", "introduce_q", "attach_27", "use")
    return [(name, law, pair, fresh) for name, (law, pair, fresh) in zip(labels, schedule, strict=True)]


def extension_lemma():
    """Verify the exact constructive lift on every assignment to the three old inputs."""
    mask_sponsor = tuple(mask(k) for k, _, _ in recipe(T, C))
    rows = []
    for t, c, h in product(range(2), repeat=3):
        raw = (t << T) | (c << C) | (h << 27)
        allowed = []
        for q in (0, 1):
            extended = lift(raw, C, q)
            require(extended & OLD_MASK == raw and obeys(extended, mask_sponsor),
                    "A signed source-control state fails its exact sponsor or changes an old value")
            if obeys(extended, (mask(NEUTRAL),)):
                allowed.append(q)
        require(1 - h in allowed, "The neutral substitute fails to extend one complete assignment of the real names")
        rows.append({"old_order_15_7_27": [t, c, h], "pre_sponsor_extension_accepts_q": [0, 1],
                     "constructively_admitted_q_after_neutral": allowed})
    return rows


def old_roster(stage):
    return {k for k in stage if all(v < 31 for v in k)}


def compare_projections(physical, paid, axes, law):
    result = {}
    for label, stage in paid.items():
        original = physical[label]
        require(old_roster(stage) == set(original), "The paid arm keeps the wrong exact set of old knots")
        by_phase = {}
        for phase, extra in (("before", ()), ("after", (law,))):
            with Project(original + extra) as direct, Project(stage + extra) as control:
                exact, copied = direct.table(axes), control.table(axes)
                require(list(exact) == list(copied), "The construction changes a complete target table")
                by_phase[phase] = {"allowed": list(exact), "raw_and_paid_examples": {}}
                for w, raw in exact.items():
                    app = lift(raw, C, 1 - (raw >> 27 & 1))
                    require(app & OLD_MASK == raw and obeys(app, tuple(map(mask, stage + extra))),
                            "The guaranteed projection lift changes a literal old state")
                    by_phase[phase]["raw_and_paid_examples"][w] = [hex(raw), hex(app)]
        result[label] = by_phase
    return result


def verify_restored_states(case, paid, law):
    outcome = {}
    mapping = {"omit_source": "sponsored_omit_source", "omit_starting": "sponsored_omit_starting"}
    intact = paid["sponsored_actual"] + (law,)
    for key, label in mapping.items():
        stage = paid[label] + (law,)
        answers = {}
        for value, signed in case["cuts"][key]["by_word"].items():
            fixed = int(signed["witnesses"]["restored"]["actual_state_hex"], 16)
            extended = lift(fixed, C, 1 - (fixed >> 27 & 1))
            require(word(fixed, case["axes"]) == value and extended & OLD_MASK == fixed
                    and obeys(extended, tuple(map(mask, stage)))
                    and not obeys(extended, tuple(map(mask, intact))) and any(not obeys(fixed, (mask(k),)) for k in old_roster(intact)),
                    "The full fixed released raw state is absent in its corresponding controlled cut or present intact")
            answers[value] = {"all_real_values_hex": hex(fixed), "same_state_with_private_values_hex": hex(extended)}
        outcome[key] = answers
    return outcome


def compare(case, offer, base, births):
    law, axes = offer["knot"], case["axes"]
    require(case["strict_raw_nominee"], "An uncertified raw candidate started the paid comparison")
    sponsored, setup = arm_setup(base, births)
    actual = base + births
    cuts_only = cuts(base, births)
    bare = {"actual": sponsor_list(actual, law),
            **{key: sponsor_list(d[0], law) for key, d in cuts_only.items()}}
    if not setup["passes"]:
        return {"passes": False, "reason": "fixed_source_setup_fails", "setup": setup, "bare_static_payments": bare}
    all_live = {"actual": actual, **sponsored}
    available = {key: sponsor_list(stage, law) for key, stage in all_live.items()}
    common = set.intersection(*(set(p["pair"] for p in pay) for pay in available.values()))
    if not common:
        return {"passes": False, "reason": "no_common_actual_physical_pair", "setup": setup,
                "bare_static_payments": bare, "available_endpoint_payments": available}

    attempted = []
    # The gate and exact projection depend on the common final knot, not on which held pair funds it.
    pair = min(common)
    adjudication = {key: append_check(stage, law, pair, False, key, "append_same_candidate") for key, stage in all_live.items()}
    attempted.append({"common_pair": pair, "events": adjudication})
    if not all(row["passes"] for row in adjudication.values()):
        return {"passes": False, "reason": "one_common_arm_fails_full_gate", "setup": setup,
                "bare_static_payments": bare, "available_endpoint_payments": available, "attempted_common_payers": attempted}
    counterpart = {"sponsored_actual": actual, "sponsored_omit_source": cuts_only["omit_source"][0],
                   "sponsored_omit_starting": cuts_only["omit_starting"][0]}
    require(all(funding(stage, law, pair, False)["passes"] and whole_stage(stage + (law,))["passes"] for stage in all_live.values()),
            "The same next held-pair offer cannot replay in all four arms")
    return {"passes": True, "setup": setup, "bare_static_payments": bare,
            "available_endpoint_payments": available, "common_pairs": sorted(common), "selected_common_pair": pair,
            "attempted_common_payers": attempted, "same_full_states": verify_restored_states(case, sponsored, law),
            "entire_projected_tables": compare_projections(counterpart, sponsored, axes, law),
            "universal_extension_lemma": extension_lemma()}


if __name__ == "__main__":
    import json
    print(json.dumps(extension_lemma(), indent=2))
