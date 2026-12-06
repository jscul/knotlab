"""Read original-input survival and available holder values on each sealed prefix."""

from argparse import ArgumentParser
from collections import Counter
from contextlib import ExitStack
import json
from pathlib import Path

from source_fixture import MARK, ORIGINAL_MASK, Q, R, S, SIGNS, SLOTS, SOURCE_SIGNS, WORDS
from source_fixture import archived, ban, current, fixed, inputs, model, original_pins, pins, rosters, source_fixture


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent.name
FAMILY = f"artifacts/{STUDY}/{STUDY}-E001_free"
TRACKS = {"return_65": "omit_65", "return_58": "omit_58", "D_Q": "D", "J_Q": "J",
          "D_match": "D", "J_match": "J", "mate_65": "intact", "mate_58_holds_46": "intact",
          "original_58_intact": "intact"}
COHORTS = ("shared_65", "return_58", "D_match", "J_match")
PRIMARY_LOGIC = ("aligned_source_sign", "intact_all_siblings", "strict_omit_65", "strict_omit_58", "strict_D", "strict_J", "same_original65")
FLIP = str.maketrans("01", "10")


def source_queries(sign):
    old = SOURCE_SIGNS[sign]
    q, r, s = pins(Q, old), pins(R, old), pins(S, sign)
    return {"return_65": s, "return_58": r + s, "D_Q": q, "J_Q": q, "D_match": q + s, "J_match": q + s,
            "mate_65": pins((46, 44), sign[0].translate(FLIP) + sign[2]),
            "mate_58_holds_46": pins((46, 44), sign[0] + sign[2].translate(FLIP)), "original_58_intact": []}


def pair_up(raw):
    for label, omitted, intact in (("shared_65", "return_65", "mate_65"), ("shared_58", "return_58", "mate_58_holds_46"),
                                    ("shared_58_releasing_46", "return_58", "original_58_intact")):
        raw[label] = {sign: raw[omitted][sign] & raw[intact][sign] for sign in SIGNS}
    for label, words in raw.items():
        assert {v ^ ORIGINAL_MASK for v in words[SIGNS[0]]} == words[SIGNS[1]], label
    return raw


def initial_cohorts(arms, fixture, queries):
    signed = {name: {sign: set() for sign in SIGNS} for name in TRACKS}
    for word in SIGNS:
        for key, arm in TRACKS.items():
            if arm != "intact":
                signed[key][word] = set(inputs(arms[arm], queries[word][key]))
        with model(arms["intact"]) as board:
            for key, that in (("mate_65", "return_65"), ("mate_58_holds_46", "return_58"), ("original_58_intact", "return_58")):
                signed[key][word] = {x for x in signed[that][word]
                                     if board.solve(assumptions=queries[word][key] + original_pins(x))}
        expected = fixture["signed"][word]["original_and_complete_states"]
        for label, role in (("return_65", "omit_65"), ("return_58", "omit_58"), ("D_match", "D"), ("J_match", "J")):
            assert signed[label][word] == {int(x, 16) for x in expected[role]}
    result = pair_up(signed)
    assert all(len(result["shared_65"][word]) == 137 and len(result["shared_58"][word]) == 12 for word in SIGNS)
    return result


def update_cohorts(solvers, prior, queries, bank):
    return pair_up({label: {word: {u for u in prior[label][word]
                                   if solvers[arm].solve(assumptions=queries[word][label] + bank[u])} for word in SIGNS}
                    for label, arm in TRACKS.items()})


def counts(cohorts):
    return {label: {word: len(originals) for word, originals in signed.items()} for label, signed in cohorts.items()}


def source_compatible(cohorts):
    return all(cohorts[label][word] for label in COHORTS for word in SIGNS)


def holder_values(solvers, cohorts, queries, bank, holders):
    result = {}
    for h in holders:
        signs = {}
        for sign in SIGNS:
            q = queries[sign]
            signs[sign] = {}
            for bit in "01":
                held = pins((h,), bit)

                def matching(track):
                    return {u for u in cohorts[track][sign] if solvers[TRACKS[track]].solve(assumptions=q[track] + held + bank[u])}

                recent = matching("return_65") & matching("mate_65")
                older = matching("return_58")
                fixed_h = older & matching("original_58_intact")
                fixed_h_46 = older & matching("mate_58_holds_46")
                assert fixed_h_46 <= fixed_h
                signs[sign][bit] = {"shared_65_fixed_h_44_opposite_46": len(recent), "return_58_fixed_h_in_omission": len(older),
                                    "shared_58_fixed_h": len(fixed_h),
                                    "shared_58_fixed_h_46_opposite_44": len(fixed_h_46),
                                    "D_Q_with_44_46_h": len(matching("D_match")), "J_Q_with_44_46_h": len(matching("J_match"))}
        for bit in "01":
            assert signs[SIGNS[0]][bit] == signs[SIGNS[1]][bit.translate(FLIP)]
        allowed = signs[SIGNS[0]]
        basic_keys = ("shared_65_fixed_h_44_opposite_46", "return_58_fixed_h_in_omission", "D_Q_with_44_46_h", "J_Q_with_44_46_h")
        basic = any(all(evidence[key] for key in basic_keys) for evidence in allowed.values())
        weaker = any(all(value for key, value in evidence.items() if key != "shared_58_fixed_h_46_opposite_44") for evidence in allowed.values())
        strong = any(all(evidence.values()) for evidence in allowed.values())
        result[h] = {"by_sign_by_h": signs, "compatible_for_primary": basic,
                     "compatible_releasing_46_in_older_mate": weaker, "compatible_with_both_mates": strong}
    return result


def table(solver, axes):
    return [word for word in WORDS if solver.solve(assumptions=pins(axes, word))]


def prescribed_sign(word, slot):
    possible = [mark for mark in SIGNS if all(mark[i] == b for i, b in enumerate(word) if i != slot)]
    assert len(possible) <= 1
    return possible[0] if possible else None


def prove_alignment():
    cert = []
    for slot in SLOTS:
        kept_original = next(i for i in SLOTS if i != slot)
        name = S[kept_original]
        for sign, old in SOURCE_SIGNS.items():
            assert sign[kept_original] == old[Q.index(name)] == old[R.index(name)]
            assert sum(x[Q.index(name)] == sign[kept_original] for x in SOURCE_SIGNS.values()) == 1
            assert [sign[i] for i in SLOTS] == [old[Q.index(S[i])] for i in SLOTS]
            cert.append({"replaced_slot": slot, "retained_original": name, "retained_original_value": sign[kept_original],
                         "S_word": sign, "R_Q_word": old, "retained_46_then_44": sign[0] + sign[2]})
    return cert


def exact_loss_at(before, after, panel, event, payment):
    axes, slot = panel["axes"], panel["slot"]
    lost = panel["lost"]
    siblings = archived.cohort(before["intact"], after["intact"], axes, lost, slot)
    reads = {}
    for word in lost:
        units = pins(axes, word)
        mark_sign = prescribed_sign(word, slot)
        raw = {}
        for label, reading, signs in (("omit_65", S, SIGNS), ("omit_58", R, SOURCE_SIGNS.values()),
                                      ("D", Q, SOURCE_SIGNS.values()), ("J", Q, SOURCE_SIGNS.values())):
            roster = after[label]
            supports = inputs(roster, units)
            reimposed = inputs(roster, units, ban(reading, signs))
            strict = bool(supports and not reimposed)
            raw[label] = {"open": sorted(supports), "reimposed_only_its_source": sorted(reimposed),
                          "strict_by_reimposition": strict, "strict": bool(mark_sign and strict),
                          "one_complete_state": next(iter(supports.values()), None)}
        h = axes[slot]
        exact_65, exact_58, weaker_58, released_65, released_58 = {}, {}, {}, {}, {}
        mated = {}
        with model(after["intact"]) as actual:
            for role in ("omit_65", "omit_58"):
                for u in raw[role]["open"]:
                    pinned = original_pins(u)
                    fixed_h = pinned + pins((h,), word[slot])
                    pair = [vals for vals in ("00", "01", "10", "11") if actual.solve(assumptions=fixed_h + pins((46, 44), vals))]
                    desired = word[0].translate(FLIP) + word[2] if role == "omit_65" else word[0] + word[2].translate(FLIP)
                    if role == "omit_65" and desired in pair:
                        exact_65[u] = pair
                    if role == "omit_58" and desired in pair:
                        exact_58[u] = pair
                    if role == "omit_58" and pair:
                        weaker_58[u] = pair
                    if desired in pair and role not in mated:
                        intact_witness = current(actual, fixed_h + pins((46, 44), desired))
                        with model(after[role]) as alternative:
                            omitted_witness = current(alternative, pinned + units)
                        assert intact_witness is not None and omitted_witness is not None
                        assert intact_witness & ORIGINAL_MASK == omitted_witness & ORIGINAL_MASK == u
                        mated[role] = {"original": hex(u), "omission_state": hex(omitted_witness), "intact_state": hex(intact_witness),
                                       "intact_46_then_44": desired}
                    if actual.solve(assumptions=pinned + pins((46, 44), desired)):
                        release = released_65 if role == "omit_65" else released_58
                        release[u] = desired
        reads[word] = {"source_sign_matching_retained_values": mark_sign, "restorations": raw,
                       "same_original65_fixed_h_44_opposite46": exact_65, "same_original58_fixed_h_any_44_46": weaker_58,
                       "same_original58_fixed_h_46_opposite44": exact_58,
                       "same_original65_releasing_h_44_opposite46": released_65,
                       "same_original58_releasing_h_46_opposite44": released_58,
                       "complete_mate_examples": mated, "siblings": siblings[word]}
    a, b = lost
    for name in reads[a]["restorations"]:
        for label in ("open", "reimposed_only_its_source"):
            assert {u ^ ORIGINAL_MASK for u in reads[a]["restorations"][name][label]} == set(reads[b]["restorations"][name][label])
    conditions = {"aligned_source_sign": all(r["source_sign_matching_retained_values"] for r in reads.values()),
                  "intact_all_siblings": all(not s["lost"] for s in siblings.values()),
                  **{f"strict_{label}": all(x["restorations"][label]["strict"] for x in reads.values()) for label in ("omit_65", "omit_58", "D", "J")},
                  "same_original65": all(x["same_original65_fixed_h_44_opposite46"] for x in reads.values()),
                  "same_original58": all(x["same_original58_fixed_h_any_44_46"] for x in reads.values()),
                  "same_original58_holds46": all(x["same_original58_fixed_h_46_opposite44"] for x in reads.values())}
    return {"birth": event["birth"], "law": event["knot"], "payer": event["held_pair"], "panel": panel, "signed": reads,
            "checks": conditions, "raw_primary_checks_all_satisfied": all(conditions[key] for key in PRIMARY_LOGIC), "paid_roles": payment}


def analyze(source, suffix, events, payments=None):
    assert len(suffix) == len(events) and (payments is None or len(events) == len(payments))
    arms = rosters(source)
    queries = {s: source_queries(s) for s in SIGNS}
    cohorts = initial_cohorts(arms, source_fixture(source), queries)
    bank = {u: original_pins(u) for signed in cohorts.values() for values in signed.values() for u in values}
    past = {key: {s: sorted(v) for s, v in group.items()} for key, group in cohorts.items()}
    exposed, born, nearest, closed = Counter(), {}, [], {label: {} for label in cohorts}
    first_pay, first_raw = {}, None
    names = set().union(*source["stage"])
    start_paid = True if payments is not None else None
    rows = [{"birth": MARK, "counts": counts(cohorts), "after_raw_open": True,
             "after_paid_open": start_paid, "after_governing_open": start_paid}]
    with ExitStack() as stack:
        solvers = {name: stack.enter_context(model(roster)) for name, roster in arms.items()}
        for offset, (law, event) in enumerate(zip(suffix, events, strict=True), 1):
            age = MARK + offset
            assert event["birth"] == age == event.get("absolute_birth", age) and event["knot"] == list(law) and event["verdict"] == "accepted"
            held = set(event["held_pair"])
            assert set(law) == held | {event["third"]} and event["payer_roster_indices"] == [i for i, old in enumerate(arms["intact"]) if held < set(old)]
            after = {name: before + (law,) for name, before in arms.items()}
            assert archived.canonical_hash(after["intact"]) == event["stage_sha256"]
            eligible = sorted(set(law) & born.keys())
            novel = set(law) - names
            assert novel <= {len(names)}
            before_h = holder_values(solvers, cohorts, queries, bank, eligible)
            panels = []
            for h in eligible:
                for slot in SLOTS:
                    axes = S[:slot] + (h,) + S[slot + 1:]
                    panels.append({"axes": axes, "slot": slot, "h": h, "h_introduced": born[h], "before": table(solvers["intact"], axes)})
            for solver in solvers.values():
                for sign in (1, -1):
                    solver.add_clause([sign * (v + 1) for v in law])
            latter = update_cohorts(solvers, cohorts, queries, bank)
            after_h = holder_values(solvers, latter, queries, bank, eligible)
            for panel in panels:
                words = table(solvers["intact"], panel["axes"])
                assert set(words) <= set(panel["before"])
                panel.update(after=words, lost=[w for w in panel["before"] if w not in words])
                panel["exact"] = len(panel["before"]) == 16 and len(words) == 14
            dropped = {}
            for label, signed in latter.items():
                changed = {word: sorted(cohorts[label][word] - v) for word, v in signed.items()}
                if any(changed.values()):
                    dropped[label] = changed
                for word, present in signed.items():
                    if not present:
                        closed[label].setdefault(word, age)
            raw = source_compatible(latter)
            if not raw and first_raw is None:
                first_raw = age
            state = ten_open = None
            if payments is not None:
                pay = payments[offset - 1]
                assert pay["birth"] == age and pay["knot"] == list(law) and pay["payer"] == event["held_pair"]
                state = pay["roles"]
                ten_open = raw and all(state[label] for label in pay["governing"])
                assert len(state) and all(ok or label in first_pay or pay["proofs"][label] is not None for label, ok in state.items())
                for label, ok in state.items():
                    if ok:
                        assert label not in first_pay
                    else:
                        first_pay.setdefault(label, {"birth": age, "knot": law, "payer": event["held_pair"], "reason": pay["proofs"][label]})
            paid_open = raw and all(state.values()) if state is not None else None
            for class_name, enabled in (("all", True), ("raw_open", raw), ("paid_open", paid_open), ("governing_open", ten_open)):
                if enabled:
                    exposed[class_name + "_births"] += 1
                    exposed[class_name + "_new_names"] += len(novel)
                    exposed[class_name + "_holder_uses"] += len(eligible)
                    exposed[class_name + "_panels"] += len(panels)
                    exposed[class_name + "_full_pre_panels"] += sum(len(p["before"]) == 16 for p in panels)
                    exposed[class_name + "_primary_candidate_opportunities"] += sum(
                        len(p["before"]) == 16 and after_h[p["h"]]["compatible_for_primary"] for p in panels)
                    exposed[class_name + "_stronger_same_h_panels"] += sum(
                        len(p["before"]) == 16 and after_h[p["h"]]["compatible_with_both_mates"] for p in panels)
            for panel in panels:
                if panel["exact"]:
                    a, b = panel["lost"]
                    assert a.translate(FLIP) == b and all(len({w[:i] + w[i + 1:] for w in panel["after"]}) == 8 for i in range(4))
                    nearest.append(exact_loss_at(arms, after, panel, event, state))
            rows.append({"birth": age, "law": law, "payer": event["held_pair"], "new_names": sorted(novel),
                         "counts": counts(latter), "before_counts": rows[-1]["counts"], "before_raw_open": source_compatible(cohorts), "after_raw_open": raw,
                         "before_paid_open": rows[-1]["after_paid_open"], "before_governing_open": rows[-1]["after_governing_open"],
                         "after_paid_open": paid_open, "after_governing_open": ten_open, "paid_roles": state, "removed_originals": dropped, "panels": panels,
                         "source_h_before": before_h, "source_h_after": after_h})
            cohorts, arms = latter, after
            names.update(novel)
            born.update({v: age for v in novel})
    return {"start": MARK, "end": MARK + len(suffix), "stage_sha256": archived.canonical_hash(arms["intact"]),
            "source_membership_implications": prove_alignment(), "source_originals": past, "prefixes": rows,
            "logical_cohort_closures": closed, "first_logical_closure": first_raw, "first_payment_refusals": first_pay,
            "first_all_14_source_screen_closure": next((row["birth"] for row in rows if row["after_paid_open"] is False), None),
            "first_governing_10_source_screen_closure": next((row["birth"] for row in rows if row["after_governing_open"] is False), None),
            "exposures": dict(exposed), "exact_candidates": nearest}


def normalize_payments(report):
    required = set(report["primary_paid_roles"])
    governing = set(report["governing_ten_roles"])
    assert len(required) == 14 and len(governing) == 10 and governing < required
    first = report["first_failures"]
    assert set(first) == required
    steps, seen = [], set()
    for row in report["retained_steps"]:
        arms = row["arms"]
        assert set(arms) == required
        for name, check in arms.items():
            if check["passes"]:
                assert name not in seen and check["drawn_used"] and check["drawn_held"] and check["gate"]["passes"]
                assert check["required_payer"] == check["mapped_drawn"] and check["drawn"] == row["payer"]
                assert check["physical_knot"] == row["knot"]
            elif name not in seen:
                assert first[name] is not None and first[name]["birth"] == row["birth"]
                seen.add(name)
        steps.append({"birth": row["birth"], "knot": row["knot"], "payer": row["payer"], "governing": sorted(governing),
                      "roles": {name: value["passes"] for name, value in arms.items()}, "proofs": first})
    assert seen == {name for name, failure in first.items() if failure is not None}
    return steps


def check_reader(ours, published):
    for here, there in zip(ours["prefixes"][1:], published["prefixes"], strict=True):
        assert here["birth"] == there["birth"]
        for panel, prior in zip(here["panels"], there["panels"], strict=True):
            assert list(panel["axes"]) == prior["axes"] and panel["h"] == prior["holder"] and panel["h_introduced"] == prior["holder_birth"]
            assert panel["lost"] == prior["words_lost"] and panel["exact"] == prior["exact_16_to_14"]
            assert sum(1 << int(w, 2) for w in panel["before"]) == prior["before_mask"]
            assert sum(1 << int(w, 2) for w in panel["after"]) == prior["after_mask"]
    equivalent = {"aligned_source_sign": "aligned_sign", "intact_all_siblings": "all_intact_siblings", "strict_omit_65": "immediate_only_S",
                  "strict_omit_58": "older_58_only_R", "strict_D": "lower_only_Q", "strict_J": "introducing_only_Q",
                  "same_original65": "fixed_h_and_44_switch_46", "same_original58_holds46": "older_fixed_h_and_46_switch_44"}
    for here, there in zip(ours["exact_candidates"], published["losses"], strict=True):
        assert here["birth"] == there["birth"] and list(here["panel"]["axes"]) == there["axes"]
        assert here["raw_primary_checks_all_satisfied"] == there["gates"]["raw_primary"]
        assert all(here["checks"][local] == there["gates"][other] for local, other in equivalent.items()), (here["birth"], here["checks"], there["gates"])


def released(seal, groups):
    assert groups == list(range(len(groups))) and 1 <= len(groups) <= 8
    source = fixed()
    origin_hash = archived.canonical_hash(source["stage"])
    results = []
    for group in groups:
        path = f"{FAMILY}/streams/stream-{group}"
        tape, physical_ref = archived.archive(f"{path}/physical.json", seal)
        report, reading_ref = archived.archive(f"{path}/readings.json.gz", seal)
        stop, stop_ref = archived.archive(f"{path}/stop.json", seal)
        assert tape["group"] == stop["stream"] == group and tape["seed"] == stop["seed"] == 202612052389000 + group
        assert tape["whole_source_stage"] == report["fork_stage_sha256"] == origin_hash and tape["birth_offset"] == report["start"] == MARK
        end = tape["terminal_absolute_birth"]
        assert MARK < end <= 112 and end == stop["end"] == report["end"]
        assert tape["decision"] == report["decision"] == stop["winner"]
        if stop["winner"] is None:
            assert end == 112
        else:
            assert group == groups[-1] and stop["winner"]["birth"] == end
        events = tape["accepted_events"]
        accepted = [r for r in tape["raw"] if r[5] == "accepted"]
        for offset, (event, row) in enumerate(zip(events, accepted, strict=True), 1):
            assert row == [event["raw_draw"], offset, event["held_pair"], event["third"], event["knot"], "accepted", event["gate_reason"]]
        run = analyze(source, tuple(map(tuple, tape["births"])), events, normalize_payments(report))
        assert run["stage_sha256"] == tape["stage_sha256"] == stop["stage_sha256"] and run["end"] == end
        check_reader(run, report)
        results.append({"group": group, "physical": physical_ref, "paid_readings": reading_ref, "stop": stop_ref, "track": run})
    return {"science_seal": seal, "source_references": source["references"], "histories": results, "new_draws": 0}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--release", help="Scientific git revision containing the released B389 histories")
    parser.add_argument("--groups", nargs="+", type=int, default=list(range(8)))
    args = parser.parse_args()
    if args.release:
        outcome = released(args.release, args.groups)
    else:
        outcome = {"fork_fixture": analyze(fixed(), (), ()), "new_draws": 0}
    print(json.dumps(outcome, sort_keys=True, separators=(",", ":")))
