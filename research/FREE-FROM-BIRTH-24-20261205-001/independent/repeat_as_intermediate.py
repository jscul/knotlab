"""Test only the recorded stream-6 births through 58 with repeat 46 as a reading."""

from fixed383 import MARK, fixed, git_bytes, locator, require, save, seed
from actual_comparison import taken_step
from chronology370 import replay
from near58 import AGE, GROUP, K, SEAL
from paired_reader import cut_rosters
from payment381 import Paid, exact_paid_read, matched_N
from relations370 import Project, blocked, digest, literal_state, mask, obeys, stages, word
from replay379 import native
from source_parent import array_prefix
from transfer381 import complete_input_classes


R = (3, 4, 29, 25)
T = (3, 4, 44, 25)
SIGNS = ("0110", "1001")


def stopped_tape(root):
    packed = git_bytes(SEAL, locator("N", GROUP)).decode("ascii")
    n = AGE - MARK
    born = tuple(map(tuple, array_prefix(packed, "births", n)))
    events = array_prefix(packed, "accepted_events", n)
    n_raw = events[-1]["raw_draw"]
    raw = array_prefix(packed, "raw", n_raw)
    refusals = array_prefix(packed, "refusals", sum(row[5] == "rejected" for row in raw))
    replayed = replay(root["stage"], born, raw, refusals, seed(GROUP), 0.9)
    for b, (law, event) in enumerate(zip(born, events, strict=True), 1):
        before = root["stage"] + born[:b - 1]
        draw = tuple(event["held_pair"])
        donors = [i for i, k in enumerate(before) if set(draw) < set(k)]
        require(event["birth"] == event["absolute_birth"] == MARK + b and event["local_birth"] == b
                and event["stage_sha256"] == digest(before + (law,)) and tuple(event["knot"]) == law
                and donors and donors == event["payer_roster_indices"], "An accepted birth changes its held pair or matched stage")
    return root["births"] + born, root["payers"] + tuple(tuple(row["held_pair"]) for row in events), replayed


def signed_cells(roster, omitted, filters, q):
    observed = {}
    for name, formula in filters.items():
        with Project(roster, blocked(*formula) if formula else ()) as read:
            examples = {}
            for s in SIGNS:
                state = read.obtain(T, s)
                if state is None:
                    examples[s] = None
                    continue
                hits = [k for k in omitted if not obeys(state, (mask(k),))]
                require(hits and (formula is None or word(state, formula[0]) not in formula[1]),
                        "A returned complete target state fails its claimed omission or reimposition")
                examples[s] = {"complete_state_hex": literal_state(state, roster, T, s), "Q_word": word(state, q),
                               "R_word": word(state, R), "violated_omitted_laws": hits}
        require(len({v is None for v in examples.values()}) == 1, "Both signs must have the same availability")
        observed[name] = examples
    return observed


def verify():
    root = fixed()
    base, source = root["base"], root["source"]
    births, payers, physical_tape = stopped_tape(root)
    prior, new = base + births[:K - 1], births[K - 1]
    after_repeat = prior + (new,)
    draw = payers[K - 1]
    require(new == (4, 13, 29) and draw == (13, 29) and births[AGE - 1] == (6, 15, 44),
            "The given prefix changes K, T or the actual K payer")
    formed = stages(prior, new, R)
    cohorts = complete_input_classes(prior, after_repeat, R, SIGNS, 2, None)
    require(formed["newly_lost"] == list(SIGNS) and len(formed["before"]) == 16
            and all(cl["counts"] == {"same": 17, "erased": 7} for cl in cohorts.values()),
            "The marked reading or its signed complete-original siblings differ")
    native_result = native(R, formed["after"], 2)
    terminal = base + births
    t_read = stages(terminal[:-1], terminal[-1], T)
    require(t_read["newly_lost"] == list(SIGNS) and len(t_read["before"]) == 16,
            "The exact T reading does not lose both ordered signs at the stipulated actual birth")
    repeated = {"birth": K, "knot": new}
    q = source["axes"]
    filters = {"open": None, "Q_only": (q, source["forbidden"]), "R_only": (R, SIGNS)}
    cuts = cut_rosters(base, births, AGE, source, repeated)
    panels = {key: signed_cells(roster, names, filters, q) for key, (roster, names) in cuts.items()}
    built, sponsor = matched_N(prior, new, draw, source, repeated, R)
    require(built and sponsor["first_success"]["anchors"] == (0, 10) and sponsor["first_success"]["actual_third"] == 4
            and sponsor["attempts"][0]["anchors"] == (0, 2) and len(sponsor["attempts"]) == 2,
            "The independently reconstructed first legal fresh-pair branch differs")
    live = {("literal_omit_K" if name == "omit_N" else name): Paid(arm) for name, arm in built.items()}
    payments = []
    actual_step = after_repeat
    for age, (law, payer) in enumerate(zip(births[K:], payers[K:], strict=True), K + 1):
        current = taken_step(actual_step, law, payer)
        exact = {k: v.append(age, law, payer, force_drawn=True) for k, v in live.items()}
        payments.append({"birth": age, "law": law, "actual_physical_payer": payer, "physical": current, "branches": exact})
        require(current["passes"] and all(v["drew_actual"] for v in exact.values()), "One specified comparison refuses a retained actual pair or gate")
        actual_step += (law,)
    reconstructed = exact_paid_read({label: arm.arm for label, arm in live.items()}, T, SIGNS, filters, only_states=False)
    require(live["literal_omit_K"].arm.bare == live["fresh_null"].arm.bare == cuts["omit_K"][0]
            and live["fresh_true"].arm.bare == terminal, "A local K comparison silently also omits M")
    exact_summary = {cut: {m: all(v is not None for v in signs.values()) for m, signs in readings.items()}
                     for cut, readings in panels.items()}
    for name in ("literal_omit_K", "fresh_null"):
        profile = reconstructed[name]["results"]
        require(all(set(SIGNS) <= set(profile[mode]["possible"]) for mode in ("open", "Q_only"))
                and set(SIGNS).isdisjoint(profile["R_only"]["possible"]),
                "The matched local cut has a different R-only versus Q-only signature")
    require(all(set(SIGNS).isdisjoint(row["possible"]) for row in reconstructed["fresh_true"]["results"].values()),
            "The framed true comparison restores a physically excluded T word")
    return {"source_seal": SEAL, "group": GROUP, "K_birth": K, "T_birth": AGE, "physical_replay_only_through_58": physical_tape,
            "R_reading": R, "T_reading": T, "signed_targets": SIGNS, "R_formation": formed, "R_native_K1_K3": native_result,
            "complete_original_input_partition_at_K": cohorts, "literal_signed_Q_R_cuts_at_T": panels, "both_target_signs": exact_summary,
            "source_sponsors": sponsor, "all_retained_actual_payments_and_gates": payments,
            "exact_framed_true_and_neutral_T_projections": reconstructed, "fresh_draws_performed": 0, "primary_selection_unchanged": True}


if __name__ == "__main__":
    data = verify()
    print(save("repeat_as_intermediate_referee.json", data))
    print(data["both_target_signs"])
