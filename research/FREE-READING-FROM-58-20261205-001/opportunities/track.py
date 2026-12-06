"""Track survival of the signed source opportunities on accepted physical prefixes."""

from argparse import ArgumentParser
from collections import Counter
from contextlib import ExitStack
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD_REPLAY = ROOT / "research/FREE-FROM-BIRTH-24-20261205-001/near58/replay.py"
spec = spec_from_file_location("_source_opportunities_minisat", OLD_REPLAY)
archived = module_from_spec(spec)
spec.loader.exec_module(archived)

MARK, ORIGINALS, ORIGINAL_MASK = 58, archived.ORIGINALS, archived.ORIGINAL_MASK
S, Q = (3, 4, 44, 25), archived.Q
SIGNS, WORDS = archived.SIGNS, archived.WORDS
SLOTS = (0, 1, 3)
HOLDER_BIT = S.index(44)
GOVERNING = ("physical", "bare_K", "fresh_true", "fresh_null", "requested_intact", "omit_D", "omit_J")
ALL_LANES = (*GOVERNING, "intact", "omit_M", "omit_K", "omit_M_K")
STUDY = HERE.parent.name
FAMILY = f"artifacts/{STUDY}/{STUDY}-E001_free"
OLD_SOURCE_SEAL = "cbc4bea80e9ab4d0e4f4deaca4ac8e6234efa93d"
OLD_SOURCE_RECEIPT = "research/ONE-READING-AFTER-46-20261205-001/source58/evidence.json.gz"
REQUIRED_TRACKS = ("immediate_shared", "D_Q_matching_44", "J_Q_matching_44")
TRACKS = {"immediate_S": "immediate", "intact_opposite_44": "intact", "D_Q": "D", "J_Q": "J",
          "D_Q_matching_44": "D", "J_Q_matching_44": "J"}


def inputs(signed_stage, query):
    return archived.originals(signed_stage, query)[0]


def obligations(word):
    old_holder = word[HOLDER_BIT]
    flipped = word[:HOLDER_BIT] + str(1 - int(old_holder)) + word[HOLDER_BIT + 1:]
    q = archived.pins(Q, word)
    matching = archived.pins((44,), old_holder)
    return {"immediate_S": archived.pins(S, word), "intact_opposite_44": archived.pins(S, flipped),
            "D_Q": q, "J_Q": q, "D_Q_matching_44": q + matching, "J_Q_matching_44": q + matching}


def verify_necessity():
    """Exhaust the sign correspondence for the three slots that retain 44."""
    proof = []
    for omit in SLOTS:
        retained = tuple(v for i, v in enumerate(S) if i not in (omit, HOLDER_BIT))
        for sign in SIGNS:
            retained_bits = tuple(sign[S.index(v)] for v in retained)
            source_matches = [w for w in SIGNS if tuple(w[S.index(v)] for v in retained) == retained_bits]
            ancestor_matches = [w for w in SIGNS if tuple(w[Q.index(v)] for v in retained) == retained_bits]
            assert source_matches == ancestor_matches == [sign]
            all_original_roles = tuple(v for v in S if v != 44)
            assert tuple(sign[S.index(v)] for v in all_original_roles) == tuple(sign[Q.index(v)] for v in all_original_roles)
            proof.append({"replaced_slot": omit, "retained_originals": retained, "retained_original_values": retained_bits,
                          "matching_S_and_Q_sign": sign, "requires_44": sign[HOLDER_BIT]})
    return proof


def roster_arms(base, prefix):
    stage = base + prefix
    assert len(prefix) == MARK and len(base) == 34 and prefix[-1] == (6, 15, 44)
    assert base[13] == (4, 13, 21) and prefix[19] == (14, 23, 28)
    return {"intact": stage, "immediate": stage[:-1], "D": archived.without(stage, (13,)),
            "J": archived.without(stage, (len(base) + 19,))}


def signed_sets(arms, queries):
    cohorts = {track: {word: inputs(arms[arm], queries[word][track]) for word in SIGNS}
               for track, arm in TRACKS.items() if track != "intact_opposite_44"}
    cohorts["intact_opposite_44"] = {}
    with archived.model(arms["intact"]) as board:
        for word in SIGNS:
            cohorts["intact_opposite_44"][word] = {u for u in cohorts["immediate_S"][word]
                                                   if board.solve(assumptions=queries[word]["intact_opposite_44"] + original_units(u))}
    return with_shared(cohorts)


def original_units(original):
    bits = "".join(str((original >> v) & 1) for v in ORIGINALS)
    return archived.pins(ORIGINALS, bits)


def with_shared(cohorts):
    cohorts["immediate_shared"] = {word: cohorts["immediate_S"][word] & cohorts["intact_opposite_44"][word] for word in SIGNS}
    a, b = SIGNS
    for signed in cohorts.values():
        assert {value ^ ORIGINAL_MASK for value in signed[a]} == signed[b]
    for name in ("D", "J"):
        for word in SIGNS:
            assert cohorts[f"{name}_Q_matching_44"][word] <= cohorts[f"{name}_Q"][word]
    return cohorts


def next_sets(solvers, previous, queries, original_pins):
    cohorts = {}
    for track, arm in TRACKS.items():
        board = solvers[arm]
        cohorts[track] = {word: {u for u in previous[track][word]
                                if board.solve(assumptions=queries[word][track] + original_pins[u])} for word in SIGNS}
    return with_shared(cohorts)


def screen(cohorts):
    return all(cohorts[track][word] for track in REQUIRED_TRACKS for word in SIGNS)


def counts(cohorts):
    return {name: {word: len(originals) for word, originals in signed.items()} for name, signed in cohorts.items()}


def eligible_panels(board, holders):
    result = []
    for h in holders:
        for slot in SLOTS:
            axes = S[:slot] + (h,) + S[slot + 1:]
            complete = all(board.solve(assumptions=archived.pins(axes, word)) for word in WORDS)
            result.append({"h": h, "replaced_slot": slot, "axes": axes, "pre_table_full": complete})
    return result


def known_holder_values(solvers, cohort, queries, bank, holders):
    """Resolve h in the source conditions without selecting a target loss."""
    result = {}
    for h in holders:
        readings = {}
        for sign in SIGNS:
            q = queries[sign]
            options = {}
            for bit in "01":
                held = archived.pins((h,), bit)
                shared = sum(solvers["immediate"].solve(assumptions=q["immediate_S"] + bank[u] + held)
                             and solvers["intact"].solve(assumptions=q["intact_opposite_44"] + bank[u] + held)
                             for u in cohort["immediate_shared"][sign])
                older = {name: sum(solvers[name].solve(assumptions=q[f"{name}_Q_matching_44"] + bank[u] + held)
                                   for u in cohort[f"{name}_Q_matching_44"][sign]) for name in ("D", "J")}
                options[bit] = {"immediate_shared": shared, **older}
            readings[sign] = options
        a, b = SIGNS
        for bit in "01":
            assert readings[a][bit] == readings[b][str(1 - int(bit))]
        result[h] = {"by_sign_by_value": readings, "one_value_works_in_every_cut": any(all(c.values()) for c in readings[a].values())}
    return result


def payment_rows(retained, failures, display_aliases=None):
    rename = {} if display_aliases is None else display_aliases
    expected = {rename.get(name, name): row for name, row in failures.items()}
    assert set(expected) == set(ALL_LANES)
    changed, result = {}, []
    for step in retained:
        checks = {rename.get(name, name): row for name, row in step["arms"].items()}
        assert set(checks) == set(ALL_LANES) and checks["physical"]["passes"]
        for name, row in checks.items():
            if row["passes"]:
                assert row["drawn"] == step["payer"] and row["drawn_used"] and row["drawn_held"] and row["gate"]["passes"]
                assert row["required_payer"] == row["mapped_drawn"] and row["physical_knot"] == step["knot"]
            elif name not in changed:
                assert expected[name] is not None and expected[name]["birth"] == step["birth"]
                changed[name] = {"birth": step["birth"], "physical_knot": step["knot"], "physical_payer": step["payer"], "check": expected[name]}
        result.append({"birth": step["birth"], "knot": step["knot"], "payer": step["payer"],
                       "paid": {name: row["passes"] for name, row in checks.items()}})
    assert set(changed) == {name for name, rule in expected.items() if rule is not None}
    return result, changed


def by_payments(rows, through):
    if rows is None:
        return None
    assert len(rows) == through and all(row["birth"] == age for age, row in enumerate(rows, MARK + 1))
    assert all(set(row["paid"]) == set(ALL_LANES) and all(isinstance(v, bool) for v in row["paid"].values()) for row in rows)
    live = dict.fromkeys(ALL_LANES, True)
    for row in rows:
        assert all(live[name] or not v for name, v in row["paid"].items())
        live = row["paid"]
    return {row["birth"]: row for row in rows}


def analyze(base, prefix, suffix, events, payments=None):
    """The payment rows contain only chronology and arm liveness, never target results."""
    assert len(suffix) == len(events)
    timeline = by_payments(payments, len(suffix))
    arm_rosters = roster_arms(base, prefix)
    queries = {sign: obligations(sign) for sign in SIGNS}
    cohorts = signed_sets(arm_rosters, queries)
    assert counts(cohorts)["immediate_shared"] == dict.fromkeys(SIGNS, 12)
    assert counts(cohorts)["D_Q_matching_44"] == dict.fromkeys(SIGNS, 1)
    assert counts(cohorts)["J_Q_matching_44"] == dict.fromkeys(SIGNS, 2)
    initial = {key: {word: sorted(values) for word, values in signed.items()} for key, signed in cohorts.items()}
    bank = {x: original_units(x) for signed in cohorts.values() for rows in signed.values() for x in rows}
    closures = {key: {word: MARK for word, values in signed.items() if not values} for key, signed in cohorts.items()}
    initial_payment = True if timeline is not None else None
    rows = [{"birth": MARK, "stage_counts": counts(cohorts), "raw_open": True,
             "paid_open": initial_payment, "governing_seven_open": initial_payment}]
    stage = arm_rosters["intact"]
    names = set().union(*stage)
    introduced, exposures = {}, Counter()
    holder_exposure = {name: set() for name in ("all", "raw_open", "paid_open", "governing_seven_open")}
    with ExitStack() as stack:
        solvers = {key: stack.enter_context(archived.model(roster)) for key, roster in arm_rosters.items()}
        for age, (law, event) in enumerate(zip(suffix, events, strict=True), MARK + 1):
            assert event["birth"] == event.get("absolute_birth", age) == age and tuple(event["knot"]) == law
            held = set(event["held_pair"])
            assert event["verdict"] == "accepted" and set(law) == held | {event["third"]}
            assert event["payer_roster_indices"] == [i for i, k in enumerate(stage) if held < set(k)] and event["payer_roster_indices"]
            stage += (law,)
            assert archived.canonical_hash(stage) == event["stage_sha256"]
            eligible = sorted(set(law) & introduced.keys())
            novel = set(law) - names
            assert novel <= {len(names)}
            raw_before = screen(cohorts)
            panels = eligible_panels(solvers["intact"], eligible)
            holder_values_before = known_holder_values(solvers, cohorts, queries, bank, eligible)
            for solver in solvers.values():
                for sign in (1, -1):
                    solver.add_clause([sign * (v + 1) for v in law])
            current = next_sets(solvers, cohorts, queries, bank)
            lost = {}
            for key, signed in current.items():
                changed = {word: sorted(cohorts[key][word] - values) for word, values in signed.items()}
                if any(changed.values()):
                    lost[key] = changed
                for word, remaining in signed.items():
                    if not remaining:
                        closures[key].setdefault(word, age)
            cohorts = current
            raw_open = screen(cohorts)
            holder_values_after = known_holder_values(solvers, cohorts, queries, bank, eligible)
            paid = None if timeline is None else timeline[age]["paid"]
            if timeline is not None:
                assert tuple(timeline[age]["knot"]) == law and tuple(timeline[age]["payer"]) == tuple(event["held_pair"])
            paid_open = raw_open and all(paid.values()) if paid is not None else None
            seven_open = raw_open and all(paid[name] for name in GOVERNING) if paid is not None else None
            introduced.update({name: age for name in novel})
            names.update(novel)
            categories = {"all": True, "raw_open": raw_open, "paid_open": paid_open, "governing_seven_open": seven_open}
            for category, enabled in categories.items():
                if enabled:
                    exposures[category + "_births"] += 1
                    exposures[category + "_introduced"] += len(novel)
                    exposures[category + "_reuse_births"] += bool(eligible)
                    exposures[category + "_panels"] += len(panels)
                    exposures[category + "_panels_full_before"] += sum(panel["pre_table_full"] for panel in panels)
                    exposures[category + "_full_and_holder_compatible_panels"] += sum(
                        panel["pre_table_full"] and holder_values_after[panel["h"]]["one_value_works_in_every_cut"] for panel in panels)
                    holder_exposure[category].update(eligible)
            rows.append({"birth": age, "knot": law, "payer": event["held_pair"], "new_distinctions": sorted(novel),
                         "pre_raw_open": raw_before, "raw_open": raw_open, "paid_open": paid_open, "paid_arms": paid,
                         "pre_paid_open": rows[-1]["paid_open"], "pre_governing_seven_open": rows[-1]["governing_seven_open"],
                         "governing_seven_open": seven_open, "stage_counts": counts(cohorts), "newly_lost_originals": lost, "eligible_panels": panels,
                         "source_h_before": holder_values_before, "source_h_after": holder_values_after})
    for category, holders in holder_exposure.items():
        if category in ("all", "raw_open") or timeline is not None:
            exposures[category + "_distinct_reused_holders"] = len(holders)
    return {"fork_birth": MARK, "end_birth": MARK + len(suffix), "stage_sha256": archived.canonical_hash(stage),
            "source": {"Q": Q, "S": S, "excluded_words": SIGNS, "slot_sign_implications": verify_necessity()},
            "initial_signed_originals": initial, "prefixes": rows, "first_signed_closures": closures,
            "first_raw_closure": next((row["birth"] for row in rows if row["raw_open"] is False), None),
            "first_payment_closure": next((row["birth"] for row in rows if row.get("paid_arms") is not None
                                           and not all(row["paid_arms"].values())), None),
            "first_paid_screen_closure": next((row["birth"] for row in rows if row["paid_open"] is False), None),
            "first_governing_seven_closure": next((row["birth"] for row in rows if row["governing_seven_open"] is False), None),
            "exposures": dict(exposures), "introduced": introduced}


def calibration():
    chronology, births, events, _, _, refs = archived.read_inputs()
    evidence, seal = archived.archive(OLD_SOURCE_RECEIPT, OLD_SOURCE_SEAL)
    receipts, first = payment_rows(evidence["post_58_payment_steps"], evidence["first_paid_refusals"],
                                   {"omit_51": "bare_K", "matched_intact": "requested_intact"})
    assert len(receipts) == 35 and not first
    paid = analyze(chronology[0], births[:MARK], births[MARK:93], events[MARK:93], receipts)
    for ours, old in zip(paid["prefixes"], evidence["prefixes"], strict=True):
        assert ours["birth"] == old["birth"]
        for word in SIGNS:
            retained = old["signed"]
            assert ours["stage_counts"]["immediate_shared"][word] == retained["immediate_58"][word]["same_intact_original_sibling"]["count"]
            for role, label in (("D", "starting_D"), ("J", "introducing_J")):
                assert ours["stage_counts"][f"{role}_Q_matching_44"][word] == retained[label][word]["through_Q"]["count"]
    assert paid["exposures"]["paid_open_panels"] == paid["exposures"]["paid_open_panels_full_before"] == 39
    raw = analyze(chronology[0], births[:MARK], births[MARK:105], events[MARK:105])
    assert raw["first_raw_closure"] == 94 and raw["first_signed_closures"]["J_Q_matching_44"] == dict.fromkeys(SIGNS, 94)
    return {"references": {**refs, "archived_payments": seal}, "archived_paid_59_to_93": paid,
            "archived_raw_beyond_previous_paid_replay": {k: raw[k] for k in ("end_birth", "first_raw_closure", "first_signed_closures", "exposures")},
            "new_draws": 0}


def sealed_histories(seal, groups):
    assert groups == list(range(len(groups))) and 0 < len(groups) <= 8
    chronology, births, _, _, _, historical_refs = archived.read_inputs()
    fixed = archived.canonical_hash(chronology[MARK])
    histories = []
    for group in groups:
        path = f"{FAMILY}/streams/stream-{group}"
        physical, physical_ref = archived.archive(f"{path}/physical.json", seal)
        readings, readings_ref = archived.archive(f"{path}/readings.json.gz", seal)
        stop, stop_ref = archived.archive(f"{path}/stop.json", seal)
        assert physical["group"] == stop["stream"] == group and physical["seed"] == stop["seed"] == 202612052387000 + group
        end = physical["terminal_absolute_birth"]
        assert physical["whole_source_stage"] == fixed == readings["fork_stage_sha256"] and physical["birth_offset"] == readings["start"] == MARK
        assert end == stop["end"] == readings["end"] and MARK < end <= 105
        assert physical["decision"] == readings["decision"] == stop["winner"]
        if stop["winner"] is None:
            assert end == 105
        else:
            assert group == groups[-1] and stop["winner"]["birth"] == end
        reports, first = payment_rows(readings["retained_steps"], readings["first_failures"])
        assert set(readings["primary_paid_roles"]) == set(ALL_LANES) and set(readings["governing_seven_roles"]) == set(GOVERNING)
        upcoming = tuple(map(tuple, physical["births"]))
        observations = physical["accepted_events"]
        actual = [row for row in physical["raw"] if row[5] == "accepted"]
        for local, (event, row) in enumerate(zip(observations, actual, strict=True), 1):
            assert row == [event["raw_draw"], local, event["held_pair"], event["third"], event["knot"], "accepted", event["gate_reason"]]
        checked = analyze(chronology[0], births[:MARK], upcoming, observations, reports)
        assert checked["end_birth"] == end and checked["stage_sha256"] == physical["stage_sha256"] == stop["stage_sha256"]
        histories.append({"stream": group, "physical": physical_ref, "payment": readings_ref, "stop": stop_ref,
                          "first_paid_refusals": first, "reads": checked})
    return {"scientific_release": seal, "fixed_historical_references": historical_refs, "histories": histories, "new_draws": 0}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--release", help="Scientific git revision containing the authorized tapes and payment receipts")
    parser.add_argument("--groups", type=int, nargs="+", default=list(range(8)))
    args = parser.parse_args()
    print(json.dumps(sealed_histories(args.release, args.groups) if args.release else calibration(), sort_keys=True, separators=(",", ":")))
