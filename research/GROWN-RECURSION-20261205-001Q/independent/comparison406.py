"""Independent replay of settled Q readings, chronological comparisons and dual prices."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
import os
import resource
from subprocess import check_output
from time import perf_counter

from menu406 import (HERE, J, J_AREA, J_REFEREE, J_SEAL, KERNELS, ROOT, TICKET,
                     Latest, exposures, missing_payers, price, ratio, raw_weight, receipt)

from inputs400 import digest, equal, require, sealed
from menu400 import cohort, pane, payers_of, reverse_at, stage_minus, width
from paid370 import gate
from replay400 import check_menu, close_comparison, origin, receiving_readings, source_readings
from relations370 import Project, git_bytes, mask, obeys, word
from source381 import first_M
from study400 import ReceivingReplay, SourceReplay, shadows_in


ARMS = ("uniform", "newest_pair")
KEY = dict(zip(KERNELS, ARMS, strict=True))
CAPS = {"M": 64, "R": 64, "use": 47}
GROUPS = tuple(range(8))
ARTIFACT = f"artifacts/{TICKET}/{TICKET}-E001_weighting"
J_PRODUCER_CODE = "75ad2235357e8b9abe8fe18001ce6758b01d8e4f"


def reserve(phase, tape, base, earlier=None):
    """Authenticate positions without rerunning a seed or trusting a decision label."""
    start = earlier["terminal_birth"] if earlier else 0
    end = tape["terminal_birth"]
    equal((tape["phase"], tape["phase_start_birth"], tape["starting_accepted_position"]), (phase, start, start), "physical phase coordinates")
    require(start <= end <= start + CAPS[phase], "A phase exceeds its registered accepted cap")
    equal(tape["parent_sha256"], digest(earlier) if earlier else None, "the latest immutable phase, before any next-phase draw")
    raw = tape["raw"]
    births = tuple(map(tuple, tape["births"]))
    events = tape["accepted_events"]
    require(len(births) == len(events) == end and tape["raw_sha256"] == digest(raw)
            and tape["stage_sha256"] == digest(base + births), "One tape digest or accepted roster differs")
    equal(events[start:], tape["new_accepted_events"], "exact suffix events used by this phase")
    if earlier:
        for k in ("raw", "births", "accepted_events"):
            equal(tape[k][:len(earlier[k])], earlier[k], f"earlier unchanged {k}")
        equal(tape["seed"], earlier["seed"], "one continuously running upper RNG seed")
    age = start + 1
    after = len(earlier["raw"]) if earlier else 0
    for draw, row in enumerate(raw[after:], after + 1):
        number, next_birth, payer, third, law, status, _ = row
        require(number == draw and next_birth == age, "A raw offer was charged to the wrong stable accepted prefix")
        if status == "accepted":
            event = events[age - 1]
            equal((event["birth"], event["raw_draw"], event["held_pair"], event["third"], event["knot"]),
                  (age, draw, payer, third, law), "the accepted spelling on its actual physical draw")
            equal(law, births[age - 1], "the accepted knot written into the roster")
            age += 1
    require(age == end + 1 and (not raw[after:] or raw[-1][5] == "accepted"),
            "A comparison phase includes unsanctioned offers past its final accepted event")
    return births, tuple(tuple(wait["held_pair"]) for wait in events)


def phase_terminal(reader, tape):
    if reader.mark is not None:
        equal(tape["decision"], reader.mark, "the first paid signed write")
        require(tape["stop"] == "observer", "The first qualifying accepted write did not stop its phase")
        return None
    if tape["stop"] == "cap":
        require(reader.age == tape["phase_start_birth"] + CAPS[tape["phase"]] and tape["decision"] is None,
                "An unmarked phase ended before the registered cap")
        return reader.closed(reader.cut_rosters())
    closed = reader.closed(reader.cut_rosters())
    require(reader.mark is None and closed is not None,
            "A short unmarked phase lacks an independently certified permanent missing sign or paid history")
    return closed


def under_recorded_law(mass):
    return {KEY[k]: v for k, v in mass.items()}


def raw_prices(row, pair, third):
    return under_recorded_law({k: ratio(raw_weight(row, pair, third, k)) for k in KERNELS})


def metadata(row):
    return {"held_pairs": row["held_pairs"], "present_real_names": row["width"],
            "most_recent_real_upper_name": row["latest_real_upper"], "held_pairs_on_newest": row["focus_pairs"],
            "uniform_fallback": row["latest_real_upper"] is None}


def paid_candidate_exposure(reader, own, phase, priced):
    """Independently count physically legal signed spellings whose pair is missing."""
    raw_held = payers_of(reader.stage)
    local = {}
    rows, counts = {}, Counter()
    weight = {k: Fraction() for k in KERNELS}
    for candidate in own["raw"]:
        law = candidate["knot"]
        allowed = None
        for pair in combinations(law, 2):
            if pair not in raw_held:
                continue
            third, = set(law) - set(pair)
            demand = reader.route(pair) if phase == "R" else None
            if demand not in local:
                arms = shadows_in(reader.ancestry, demand) if phase == "R" else reader.arms
                failed = {role: card.failure["birth"] for role, card in arms.items() if card.failure}
                if phase == "R" and demand is not None and not reader.ancestry.shadows[demand]:
                    failed.update({"requested_intact": reader.M["birth"], "omit_D": reader.M["birth"]})
                local[demand] = ({role: (card.arm, payers_of(card.arm.paid)) for role, card in arms.items() if not card.failure}, failed)
            available, failed = local[demand]
            missing = {role: arm.names(pair) for role, (arm, payers) in available.items() if arm.names(pair) not in payers}
            counts["signed_spelling_with_real_payer"] += 1
            if not missing and not failed:
                continue
            if allowed is None:
                allowed = gate(reader.stage + (law,))["passes"]
            rows[law, pair, third] = {"D_route": demand, "physical_gate": allowed, "mapped_pair_missing_in": missing,
                                      "prior_unavailable_roles": failed, "raw_prices": raw_prices(priced, pair, third)}
            counts.update(signed_with_prior_comparison_unavailable=bool(failed), signed_with_payer_missing_in_live_arm=bool(missing),
                          physically_legal_signed_with_prior_comparison_unavailable=allowed and bool(failed))
            if missing and allowed:
                counts.update(physically_legal_signed_with_payer_missing_in_live_arm=1)
                for k in KERNELS:
                    weight[k] += raw_weight(priced, pair, third, k)
    return {"counts": dict(counts), "signed_legal_missing_payer_mass": {k: ratio(v) for k, v in weight.items()},
            "rows": rows}


def verify_dual(entry, row, reader, own):
    equal(entry["raw_roster"], metadata(row), "fixed-stage real roster and the newest eligible payer set")
    equal(entry["qualified_raw_mass"], under_recorded_law(row["both_kernel_raw_mass"]), "the two exact total masses on the same qualified raw spellings")
    expected = paid_candidate_exposure(reader, own, entry["phase"], row)
    shown = entry["payment_opportunities"]
    equal(Counter(shown["counts"]), Counter(expected["counts"]), "counts of signed physical legalities and absent payer or histories")
    equal(shown["physically_legal_missing_payer_raw_mass"], under_recorded_law(expected["signed_legal_missing_payer_mass"]),
          "both exact assay prices for the lawful signed spellings with a missing payer in a live arm")
    own_rows = expected["rows"]
    seen = set()
    for candidate in shown["rows"]:
        key = (tuple(candidate["knot"]), tuple(candidate["payer"]), candidate["third"])
        require(key in own_rows and key not in seen, "An unfundable signed spelling is missing or repeated")
        seen.add(key)
        computed = own_rows[key]
        equal({"D_route": candidate["D_route"], "physical_gate": candidate["physical_gate"]["passes"],
               "mapped_pair_missing_in": candidate["mapped_pair_missing_in"],
               "prior_unavailable_roles": {q["role"]: q["birth"] for q in candidate["prior_unavailable_roles"]},
               "raw_prices": candidate["raw_prices"]}, computed, "the same lawful/blocked spellings and past cut payment roles")
    require(seen == set(own_rows), "A prior chronology failure or unavailable signed pair was not issued")
    if entry["phase"] == "use":
        risk = row.get("missing_payer") or missing_payers(reader.stage, row["latest_real_upper"], reader.arms)
        shown_risk = entry["receiving_pair_risk"]
        if risk["defined"]:
            by_role = risk["missing_by_role"]
            ordered = shown_risk | {"roles": sorted(shown_risk["roles"]),
                                     "missing_pairs_and_roles": [(pair, sorted(roles)) for pair, roles in shown_risk["missing_pairs_and_roles"]]}
            equal(ordered, {"measured": True, "roles": sorted(reader.arms), "count": risk["distinct_missing"],
                               "missing_pairs_and_roles": [(pair, sorted(role for role, pairs in by_role.items() if pair in pairs))
                                                           for pair in risk["missing_pairs"]],
                               "count_incident_on_newest": risk["missing_focus_pairs"],
                               "any_missing_pair_probability_marginal_over_third": under_recorded_law(risk["payer_mass"])},
                  "marginal payer risk measured before the choice of third")
        else:
            require(not shown_risk["measured"] and shown_risk["cause"] == "prior_paid_history_failure", "A failed paid stage has a counterfactual measured payer set")
            equal(sorted(shown_risk["roles"]), risk["already_closed_payments"], "the unavailable paid histories")
    return {k: v for k, v in expected.items() if k != "rows"}


def normalize_menu(entry):
    if "raw_roster" not in entry:
        return entry
    context = entry["raw_roster"]
    return entry | {"distinct_held_pairs": context["held_pairs"], "present_names": context["present_real_names"]}


def source_blockers_match(reason, blocked):
    if blocked is None:
        require(reason is None, "A cap claims permanent unavailability while all fixed conditions remain live")
        return
    require(reason is not None, "A permanent obstruction at the last accepted birth is unrecorded")
    close_comparison(reason, blocked)
    accepted = {"keep_M_K": "intact", "omit_M": "omit_M", "omit_D": "omit_D", "omit_J": "omit_J",
                "intact": "intact", "requested_intact": "requested_intact"}
    failed = set(blocked.get("past_unpayable_roles", ()))
    if "unprepared_first_requested_pair" in failed:
        failed.remove("unprepared_first_requested_pair")
        failed.update(("requested_intact", "omit_D"))
    equal(sorted(accepted[r] for r in reason["failed_fixed_roles"]), sorted(failed), "every fixed-role payer obstruction")
    signs = reason["closed_signed_Q_roles"]
    if isinstance(signs, list):
        equal(sorted(signs), sorted({k for k, w in blocked["closed_literal_signs"]}), "which signed original cuts certainly closed")


def source_closure_clocks(reader, reason):
    """Verify the plotted first invalidating write in each fixed literal source cut."""
    for role, event in reason.get("first_Q_closures", {}).items():
        age = event["birth"]
        require(reader.M["birth"] < age <= reader.age and role in reader.spec["relations"], "A source sign closed outside the fixed comparison phase")
        before = reader.base + reader.births[:age - 1]
        after = before + (reader.births[age - 1],)
        equal((event["before_sha256"], event["after_sha256"], event["knot"], event["payer"]),
              (digest(before), digest(after), reader.births[age - 1], reader.payers[age - 1]), "the exact raw paid event at which an ancestral word stops being possible")
        with Project(stage_minus(before, reader.cuts[role])) as earlier, Project(stage_minus(after, reader.cuts[role])) as later:
            axes = reader.spec["relations"][role]
            signs = [reader.spec["alignment"][w][role] for w in reader.spec["words"]]
            require(all(earlier.obtain(axes, w) is not None and later.obtain(axes, w) is None for w in signs),
                    "The issued first signed loss was already absent or still possible in the intact comparison through that birth")
    phases = {"keep_M_K": "intact", "omit_M": "omit_M", "omit_D": "omit_D", "omit_J": "omit_J"}
    for role, failed in reason.get("first_fixed_payment_failures", {}).items():
        recorded = reader.ancestry.references[phases[role]].failure
        require(recorded is not None and recorded["birth"] == failed["birth"], "An alleged first exact comparison payment failed at a different raw age")


def receiving_blockers_match(reason, reader):
    failed = sorted(role for role, x in reader.arms.items() if x.failure)
    signs = {}
    for role, cut in reader.cut_rosters().items():
        with Project(cut) as board:
            lost = [word for word in reader.spec["words"] if board.obtain(reader.spec["relations"][role], reader.spec["alignment"][word][role]) is None]
        if lost:
            signs[role] = lost
    if not signs and not failed:
        equal(reason, None, "the reached final receiving stage still has live necessary signs and exact comparisons")
    else:
        equal((sorted(reason["already_unpaid"]), reason["closed_aligned_signs"]), (failed, signs),
              "terminal signed and payment obstructions at the receiving cap")
        if "first_paid_failures" in reason:
            equal({k: row["birth"] for k, row in reason["first_paid_failures"].items()},
                  {k: reader.arms[k].failure["birth"] for k in failed}, "the raw ages of every first lost exact payer or whole gate")


def verify_terminal_read(reader, clock, issued, tape=None):
    terminal = issued["irreversible"]
    phase = issued["phase"]
    disposition = issued["disposition"]
    if terminal is None:
        require(tape is not None and (tape["stop"] == "cap" or reader.mark), "An unmarked unsampled terminal has no certificate")
        if reader.mark:
            equal(disposition, {"status": "complete_actual_mark", "birth": clock.age, "phase": phase}, "the prospectively stopped paid mark")
            phase_terminal(reader, tape)
            return None
        equal((disposition["status"], disposition["phase"], disposition["birth"]), ("cap", phase, clock.age), "the accepted-birth cap disposition")
        confirmed = phase_terminal(reader, tape)
        reported = disposition["irreversible_at_same_birth"]
        if phase == "R":
            source_blockers_match(reported, confirmed)
            if reported:
                source_closure_clocks(reader, reported)
        else:
            receiving_blockers_match(reported, reader)
        return None if not reported else {"age": clock.age, "decisive_reasons": confirmed, "at_cap": True}
    decision = terminal["decision"]
    require(reader.mark is None and (tape is None or tape["decision"] == decision) and decision["status"] == "irreversible",
            "A terminal frozen pre-offer check is charged to an actual scientific mark")
    own = reader.menu()
    unused = terminal["unused_next_offer_menu"]
    equal((decision["phase"], decision["birth"], decision["next_birth"], decision["stage_sha256"], decision["reason"]),
          (issued["phase"], clock.age, clock.age + 1, digest(clock.stage), unused["menu"]["permanent_zero"]),
          "a permanent blocker after the last accepted prefix and before the next attempt")
    blocked = own["certified_empty"]
    require(blocked is not None and not own["qualified"], "The exact registered stop still has a potential paid spelling")
    equal({k: v for k, v in disposition.items() if k != "named_conditions"}, decision, "the terminal paid/signed menu disposition")
    reason = disposition["reason"]
    close_comparison(reason, blocked)
    if "failed_fixed_roles" in reason:
        source_blockers_match(reason, blocked)
    if "named_conditions" in disposition:
        if phase == "R":
            source_blockers_match(disposition["named_conditions"], blocked)
            source_closure_clocks(reader, disposition["named_conditions"])
        else:
            receiving_blockers_match(disposition["named_conditions"], reader)
    require(not check_menu(normalize_menu(unused), own, decision["phase"], clock.age + 1, len(issued["menus"]) + 1),
            "An unused terminal stage cannot contain a complete paid spelling")
    priced = price(clock.stage, clock.latest, own["qualified"])
    verify_dual(unused, priced, reader, own)
    return {"age": clock.age, "decisive_reasons": blocked, "no_raw_draw_there": True,
            "independently_matched_named_conditions": disposition.get("named_conditions")}


def ledgers(tape, own_rows, issued):
    start, end = tape["phase_start_birth"], tape["terminal_birth"]
    raw = tape["raw"]
    own = exposures(own_rows, start, end, raw, accepted_only=True)
    missing_stage = {k: Fraction() for k in KERNELS}
    missing_raw = {k: Fraction() for k in KERNELS}
    counts, links = Counter(), []
    mark = None
    for row in own_rows.values():
        funding = row["missing_payer"]
        if funding is not None and funding["defined"]:
            counts.update(missing_payer_measured_stages=1)
            for k in KERNELS:
                missing_stage[k] += Fraction(*funding["payer_mass"][k])
    for draw, age, p, third, law, status, _ in raw:
        if not start < age <= end:
            continue
        payer = tuple(p)
        stage = own_rows[age]
        qualifies = (tuple(law), payer, third) in stage["spellings"]
        require(not qualifies or status == "accepted", "A supposedly eligible spelling was refused by physical growth")
        entry = {"raw_draw": draw, "next_birth": age, "menu_serial": age - start, "qualified_choice": qualifies}
        funding = stage["missing_payer"]
        if "irreversible" in issued:
            missing = sorted(role for role, pairs in funding["missing_by_role"].items() if payer in pairs) if funding and funding["defined"] else None
            entry.update(prices=raw_prices(stage, payer, third), pair_missing_in_receiving_roles=missing)
        links.append(entry)
        newest = stage["latest_real_upper"] is not None and stage["latest_real_upper"] in payer
        counts.update(qualified_offers=qualifies, qualified_accepts=qualifies and status == "accepted",
                      latest_payer_draws=newest, latest_payer_accepts=newest and status == "accepted",
                      repeats=status == "repeat", refusals=status == "rejected", accepted=status == "accepted")
        if funding is not None:
            live = funding["defined"]
            counts.update(missing_payer_measured_draws=live, missing_payer_unmeasured_draws=not live)
            if live:
                for k in KERNELS:
                    missing_raw[k] += Fraction(*funding["payer_mass"][k])
                denied = payer in funding["missing_pairs"]
                counts.update(missing_payer_actual_draws=denied, missing_payer_accepted_draws=denied and status == "accepted")
                if status == "accepted":
                    equal(denied, bool(stage["accepted_missing_payer_roles"]), "all exact-payer failures explainable by prior absence")
        if qualifies:
            require(mark is None and age == end, "An earlier eligible offer was ignored")
            mark = {"at_birth": age, "raw_draw": draw, "knot": law, "payer": payer, "third": third,
                    "under_both_kernels": {k: ratio(raw_weight(stage, payer, third, k)) for k in KERNELS}}
    require(issued["raw_sha256"] == tape["raw_sha256"] and not issued["disagreements"],
            "The research menu is not linked to the authenticated physical offers")
    shown_links = issued["raw_to_menu"]
    if "irreversible" in issued:
        shown_links = [row | {"pair_missing_in_receiving_roles": None if row["pair_missing_in_receiving_roles"] is None
                              else sorted(row["pair_missing_in_receiving_roles"])} for row in shown_links]
    equal(shown_links, links, "correct before-stage membership and menu serial on every raw offer")
    return {"exposure": own, "draw_counts": dict(counts), "mark_spelling_mass": mark,
            "missing_payer_stage_mass": {k: ratio(v) for k, v in missing_stage.items()},
            "missing_payer_raw_mass": {k: ratio(v) for k, v in missing_raw.items()}, "raw_links": links}


def issued_totals(phase, start, end, rows, rollup):
    counts = rollup["exposure"]["counts"]
    drawn = rollup["draw_counts"]
    missing_count = "physically_legal_signed_with_payer_missing_in_live_arm"
    by_age = {age: row["signed_missing_payer"] for age, row in rows.items()}
    signed_not_paid = [row["counts"].get(missing_count, 0) for row in by_age.values()]
    signed_legal_total = {k: Fraction() for k in KERNELS}
    for age, row in by_age.items():
        draws = rollup["exposure"]["per_stage_raw_count"][age]["raw_draws"]
        for k in KERNELS:
            signed_legal_total[k] += draws * Fraction(*row["signed_legal_missing_payer_mass"][k])
    return {"phase": phase, "accepted_births": end - start, "raw_offers": counts.get("reached_raw_draws", 0),
            "refused_or_repeated_offers": counts.get("reached_raw_draws", 0) - (end - start),
            "stages_with_qualified_offer": counts.get("nonempty_stages", 0),
            "raw_offers_at_qualified_stage": counts.get("nonempty_stage_raw_draws", 0),
            "qualified_offers_drawn": drawn.get("qualified_offers", 0), "qualified_offers_accepted": drawn.get("qualified_accepts", 0),
            "qualified_spellings_across_stages": sum(row["qualifying_distinct_spellings"] for row in rows.values()),
            "structurally_signed_spellings_across_stages": sum(r["counts"].get("signed_spelling_with_real_payer", 0) for r in by_age.values()),
            "physically_legal_missing_payer_stages": sum(bool(count) for count in signed_not_paid),
            "physically_legal_missing_payer_spellings_across_stages": sum(signed_not_paid),
            "receiving_raw_offers_with_measured_pair_risk": drawn.get("missing_payer_measured_draws", 0),
            "receiving_raw_offers_selecting_missing_pair": drawn.get("missing_payer_actual_draws", 0),
            "receiving_accepted_births_selecting_missing_pair": drawn.get("missing_payer_accepted_draws", 0),
            "receiving_stages_with_missing_newest_pair": sum(bool(d["missing_payer"]["missing_focus_pairs"]) for d in rows.values()
                                                            if d["missing_payer"] and d["missing_payer"]["defined"]),
            "entered": True, "starting_birth": start, "ending_birth": end,
            "sum_raw_mass_across_stages": under_recorded_law(rollup["exposure"]["stage_kernel_mass_sums"]),
            "sum_raw_mass_across_draws": under_recorded_law(rollup["exposure"]["raw_attempt_kernel_mass_sums"]),
            "sum_signed_legal_missing_payer_mass_across_draws": under_recorded_law({k: ratio(v) for k, v in signed_legal_total.items()}),
            "sum_missing_pair_marginal_mass_across_measured_draws": under_recorded_law(rollup["missing_payer_raw_mass"]) if phase == "use" else None,
            "first_qualified_menu": next(({"after_birth": age - 1, "next_birth": age, "raw_mass": under_recorded_law(row["both_kernel_raw_mass"])}
                                          for age, row in rows.items() if row["qualifying_distinct_spellings"]), None)}


def compare_totals(shown, computed):
    """Accept a serialized Boolean used as an integer count on a single stage."""
    shown_counts = {k: int(v) if type(v) is bool and k != "entered" else v for k, v in shown.items()}
    computed_counts = {k: int(v) if type(v) is bool and k != "entered" else v for k, v in computed.items()}
    diff = {k: (shown_counts.get(k), computed_counts.get(k)) for k in shown_counts.keys() | computed_counts.keys()
            if k not in shown_counts or k not in computed_counts or shown_counts[k] != computed_counts[k]}
    require(not diff, f"Complete paired exposure or payment totals disagree (issued vs independent): {diff}")


def replay_phase(reader, clock, tape, issued):
    phase, start = tape["phase"], tape["phase_start_birth"]
    require(reader.age == clock.age == start and reader.stage == clock.stage and issued["phase"] == phase
            and len(issued["menus"]) == tape["terminal_birth"] - start,
            "A before-offer menu was omitted, inserted before a lawful mark, or continued past its phase")
    rows = {}
    is_q = "irreversible" in issued
    for serial, (entry, event) in enumerate(zip(issued["menus"], tape["new_accepted_events"], strict=True), 1):
        age = start + serial
        own = reader.menu()
        choices = check_menu(normalize_menu(entry), own, phase, age, serial)
        row = price(clock.stage, clock.latest, own["qualified"])
        row.update(latest_birth=clock.birth, spellings=tuple(sorted(choices)),
                   independently_declared_closed=own["certified_empty"],
                   missing_payer=missing_payers(clock.stage, clock.latest, reader.arms) if phase == "use" else None)
        row["signed_paid_counts"] = {label: len(own[label]) for label in ("qualified", "raw", "refused")}
        if is_q:
            require(not own["certified_empty"], "A sampled tape continued after an independently certified irreversible stop")
            row["signed_missing_payer"] = verify_dual(entry, row, reader, own)
        actual = law, payer, third = tuple(event["knot"]), tuple(event["held_pair"]), event["third"]
        held = payers_of(clock.stage)
        require(payer in held, "A retained accepted legal spelling lacks its actual physical payer")
        missing = row["missing_payer"]
        denied = [role for role, pairs in missing["missing_by_role"].items() if payer in pairs] if missing and missing["defined"] else []
        mark, passed = reader.advance(law, payer, third)
        clock.accept(law)
        require(reader.stage == clock.stage and reader.age == clock.age == age, "The physical focus clock diverges from the scientific reader")
        qualifies = actual in choices
        accepted = {"raw_draw": event["raw_draw"], "knot": law, "payer": payer, "third": third,
                    "qualified_choice": qualifies, "actual_reader_mark": mark}
        if is_q:
            accepted["prices"] = raw_prices(row, payer, third)
        equal(entry["accepted"], accepted, "the same native charged spelling and direct scientific decision")
        if phase == "use" and missing["defined"]:
            paid = reader.steps[-1]["passed"]
            confirmed = {role for role, item in reader.arms.items() if item.failure and item.failure.get("reason") == "drawn_pair_unavailable"}
            equal(denied, [role for role in reader.arms if role in confirmed], "the first actual missing-payer failure in every affected live history")
            require(all(not paid[role] for role in denied), "A paid comparison recorded an unavailable drawn pair as funded")
        require(qualifies == (mark is not None) and (not qualifies or age == tape["terminal_birth"]),
                "An accepted spell's auditable menu and direct judgment disagree or sampling continued")
        if qualifies:
            equal(tuple(map(pane, passed)), tuple(x[0] for x in choices[actual]), "every scientific tie on the actual spelling evaluated at its stop")
        row.update(accepted=actual, accepted_missing_payer_roles=denied, independently_checked_mark=mark)
        rows[age] = row
    end = verify_terminal_read(reader, clock, issued, tape) if is_q else phase_terminal(reader, tape)
    main = ledgers(tape, rows, issued)
    if is_q:
        total = issued_totals(phase, start, clock.age, rows, main)
        compare_totals(issued["totals"], total)
        main["published_totals"] = issued["totals"]
    return main | {"first_closed_before_age": next((age for age, row in rows.items() if row["independently_declared_closed"]), None),
                   "terminal_closed": end, "stages": rows}


def immediately_closed(reader, clock, phase, issued):
    require(issued["phase"] == phase and issued["raw_sha256"] is None and not issued["menus"] and not issued["raw_to_menu"]
            and not issued["disagreements"], "An already stopped phase cannot be charged a draw or a stable-stage menu")
    end = verify_terminal_read(reader, clock, issued)
    require(end is not None, "A phase was skipped without a monotone obstruction")
    empty = {"phase_start_birth": clock.age, "terminal_birth": clock.age, "raw": [], "raw_sha256": None}
    totals = ledgers(empty, {}, issued)
    declared = issued_totals(phase, clock.age, clock.age, {}, totals)
    compare_totals(issued["totals"], declared)
    return totals | {"terminal_closed": end, "stages": {}, "source_closed_on_arrival": True, "published_totals": issued["totals"]}


def first_mark(base, tape, births, payers, *, complete=True):
    clock = Latest(base)
    for age, (law, payer, event) in enumerate(zip(births, payers, tape["accepted_events"], strict=True), 1):
        if age == len(births) and tape["decision"] is not None:
            context = price(clock.stage, clock.latest, ())
            initial_price = {k: ratio(raw_weight(context, payer, event["third"], k)) for k in KERNELS}
        clock.accept(law)
    initial = tape["decision"]
    if not initial:
        found, _, proof = first_M(base, births, payers)
        require(found is None and tape["terminal_birth"] == CAPS["M"], "The first stage misses an earlier funded M or stops early")
        return clock, None, proof, None
    reader = SourceReplay(base, births, payers, complete_controls=complete)
    equal(initial, reader.M, "the first physical eligible all-original M, with no later information")
    equal(initial["birth"], len(births), "M is the last accepted write in its phase")
    return clock, reader, reader.M_proof, initial_price


def before_M(base, tape, issued, initial_price):
    clock = Latest(base)
    rows, rosters = [], []
    for draw, age, pair, third, law, status, _ in tape["raw"]:
        require(age == clock.age + 1 and tuple(pair) in payers_of(clock.stage), "The first phase's raw price uses a nonphysical next position")
        if len(rosters) < age:
            context = price(clock.stage, clock.latest, ())
            rosters.append({"next_birth": age, **metadata(context)})
        rows.append({"raw_draw": draw, "next_birth": age, "prices": raw_prices(context, pair, third)})
        if status == "accepted":
            clock.accept(tuple(law))
    totals = {"phase": "M", "raw_offers": len(rows), "accepted_births": clock.age,
              "refused_or_repeated_offers": len(rows) - clock.age, "entered": True, "starting_birth": 0,
              "ending_birth": clock.age, "complete_pre_offer_menu_measured": False,
              "sum_raw_mass_across_stages": None, "sum_raw_mass_across_draws": None}
    shown = {"phase": "M", "scope": "native_J_source_observation_actual_raw_prices_only", "totals": totals,
             "actual_M_spelling_price": under_recorded_law(initial_price) if initial_price is not None else None,
             "offers": rows, "rosters": rosters, "raw_sha256": tape["raw_sha256"]}
    equal(issued, shown, "each observed pre-M marginal spelling weight without an imputed menu")
    return totals


def mark_receipt(mark, tape, base):
    if mark is None:
        return None
    before = base + tuple(map(tuple, tape["births"][:-1]))
    event = tape["accepted_events"][-1]
    pair = tuple(event["held_pair"])
    law, third = event["knot"], event["third"]
    context = price(before, width(before) - 1 if width(before) > 27 else None, ())
    donors = [{"roster_index": i, "knot": before[i]} for i in payers_of(before)[pair]]
    equal(event["payer_roster_indices"], [r["roster_index"] for r in donors], "every written knot carrying the actual mark's payer")
    grown = [v for v in mark.get("axes", mark.get("Q")) if v >= 27]
    return mark | {"payer": pair, "third": third, "raw_draw": event["raw_draw"], "real_payer_donors": donors,
                   "raw_roster": metadata(context), "actual_spelling_prices_both_kernels": raw_prices(context, pair, third),
                   "grown_in_reading": grown, "grown_in_knot": [v for v in law if v >= 27], "three_or_four_grown_reading": len(grown) >= 3}


def checked_state(original, numeral, roster, axes, sign):
    state, u = int(numeral, 16), int(original, 16)
    require(state & ((1 << 27) - 1) == u and state & ~((1 << width(roster)) - 1) == 0
            and word(state, axes) == sign and obeys(state, tuple(map(mask, roster))),
            "A complete source or paid certificate changes a real value or violates its roster")
    return state


def verify_issued_loss(reader, own, row, before, after):
    axes, slot = tuple(row["axes"]), row["slot"]
    require(own["holder_birth"] < row["birth"] and row["holder"] in row["knot"], "A receiving certificate belongs to a missing or fresh holder")
    missing = set(row["words"])
    require(len(missing) == 2 and all(len(v) == 4 for v in missing), "A complete loss must concern two complementary four-value words")
    allowed = {f"{i:04b}" for i in range(16)} - missing
    require(row["before_mask"] == 65535 and row["after_mask"] == sum(1 << int(v, 2) for v in allowed)
            and len(allowed) == 14 and all(len({v[:s] + v[s + 1:] for v in allowed}) == 8 for s in range(4))
            and row["canonical"]["is_knot"], "The sealed reading changes the exact truth table or the single-name erasure result")
    proof = {}
    for sign in row["words"]:
        independent = own["signed"][sign]
        offered = row["signed"][sign]
        source_word = independent["oriented_old_word"]
        equal(offered["source_R_word"], source_word, "the recipient word's aligned old signs")
        flipped = reverse_at(sign, slot)
        old_input = cohort(before, axes, sign)
        siblings = cohort(after, axes, flipped)
        pre = offered["pre_originals"]
        kept = offered["opposite_h_siblings"]
        equal(sorted(map(lambda x: int(x, 16), pre)), sorted(old_input), "every originally supporting complete 27-value word")
        equal(sorted(map(lambda x: int(x, 16), kept)), sorted(old_input.keys() & siblings.keys()), "the same-original opposite-new-holder cohorts")
        for printed, roster, wanted in ((pre, before, sign), (kept, after, flipped)):
            for u, state in printed.items():
                checked_state(u, state, roster, axes, wanted)
        restored_proof, mates_out = {}, set()
        other = reverse_at(sign, axes.index(reader.spec["moving"]))
        for role, branch in offered["restorations"].items():
            context = stage_minus(after, reader.cuts[role])
            restored = cohort(context, axes, sign)
            x = independent["cuts"][role]
            equal((branch["source_sign"], branch["exclusive"], sorted(map(lambda v: int(v, 16), branch["originals"]))),
                  (x["source_sign"], x["exclusive"], sorted(restored)), "each named old cut retains the later use and rules out alternate sign paths")
            for u, state in branch["originals"].items():
                value = checked_state(u, state, context, axes, sign)
                require(not branch["exclusive"] or word(value, reader.spec["relations"][role]) == branch["source_sign"],
                        "The returned witness does not need the asserted old sign")
            restored_proof[role] = len(restored)
            if role == "bare_R" and x["exclusive"]:
                mates_out = restored.keys() & cohort(after, axes, other).keys()
        actual_mates = offered["same_h_mates"]
        equal(sorted(map(lambda x: int(x, 16), actual_mates)), sorted(mates_out), "the readback preserving original word and physical new holder while flipping the old holder")
        for u, ends in actual_mates.items():
            checked_state(u, ends["returned_state"], stage_minus(after, reader.cuts["bare_R"]), axes, sign)
            checked_state(u, ends["intact_same_holder_reversed_source"], after, axes, other)
        checks = {"aligned": source_word is not None, "all_original_siblings": bool(old_input) and old_input.keys() <= siblings.keys(),
                  "each_signed_route_exclusive": all(v["exclusive"] for v in independent["cuts"].values()),
                  "fixed_original_and_h_reverses_g": bool(mates_out)}
        equal(checks, offered["checks"], "all signed scientific decisions recomputed from exact projections")
        lifts = 0
        if "paid_witnesses" in row:
            require(row["complete"] and reader.age == row["birth"], "Only the actual terminal winner ought to have paid full witnesses")
            lifted = row["paid_witnesses"][sign]
            for source, printing in (("restorations", lifted["restorations"]), ("siblings", lifted["siblings"])):
                for role, by_input in printing.items():
                    real = offered[source][role]["originals"] if source == "restorations" else kept
                    wanted = sign if source == "restorations" else flipped
                    equal(sorted(by_input), sorted(real), "matching paid and raw full original input identities")
                    arm = reader.arms[role].arm
                    for u, state in by_input.items():
                        value = checked_state(u, state, arm.paid, arm.names(axes), wanted)
                        equal(arm.lift(int(real[u], 16)), value, "the complete raw state lifts to a paid comparison")
                        lifts += 1
            fixed = lifted["fixed_h_true_and_neutral"]
            equal(sorted(fixed), sorted(actual_mates), "history matches each fixed-new-holder full-state pair")
            for u, each in fixed.items():
                for flavor, role, raw, wanted in (("true", "fresh_true", "intact_same_holder_reversed_source", other),
                                                  ("neutral", "fresh_null", "returned_state", sign)):
                    arm = reader.arms[role].arm
                    value = checked_state(u, each[flavor], arm.paid, arm.names(axes), wanted)
                    equal(value, arm.lift(int(actual_mates[u][raw], 16)), "a full fixed-new-holder mate survives the true versus fresh-neutral paid comparison")
                    lifts += 1
        proof[sign] = {"input_support_count": len(old_input), "same_original_siblings": len(kept), "same_h_reversed_old_mates": len(mates_out),
                       "cut_restored_counts": restored_proof, "verified_supplied_lifts": lifts}
    return proof


def sealed_names(revision, path):
    command = ["git", "ls-tree", "-r", "--name-only", revision, "--", path]
    return {name.rsplit("/", 1)[-1] for name in check_output(command, cwd=ROOT, text=True).splitlines()}


def verify_reference(issued, binding):
    equal((issued["path"], issued["file_sha256"]), (binding["path"], binding["sha256"]), "the exact child record in the issued immutable stop")


def verify_paid_endpoint(reader, shown, mark, source, use):
    equal((shown["origin"], shown["stage"], shown["cuts"], shown["real_birth"], shown["native_tape_sha256"], shown["decision"]),
          (source, reader.stage, reader.cuts, reader.age, digest(use), mark), "a complete private endpoint sourced only from the sealed native stop")
    require(reader.complete_original_paid_controls is not None, "A nominal paid endpoint lacks independently verified complete signed states")
    arms = {}
    for role, comparison in reader.arms.items():
        arm = comparison.arm
        arms[role] = {"roster": arm.paid, "shifts": ((arm.pivot, arm.offset),) if arm.offset else (), "private_bits": arm.private_bits}
    equal(shown["paid"], arms, "the full final rosters, signed lifts, and fresh-name relabelings in every required history")


def through_M_account(source, shown, later):
    roots = source.roots
    baseline, j = roots["baseline"], roots["J"]
    md = shown["baseline_M_D"]["source"]
    quote = shown["J_actual_payer"]
    selected, chosen = baseline["selected"], md["selection"]
    equal((md["source_birth"], md["source_knot"], md["starting_index"], md["forbidden"]),
          (source.M["birth"], source.M["knot"], source.M["D_index"], source.M["Q_words"]), "the actual origin, earliest lower cut and two signed old exclusions")
    equal({key: chosen[key] for key in ("t", "h", "c", "private_names", "substitute")},
          {key: selected[key] for key in ("t", "h", "c", "private_names", "substitute")}, "the first source-time lawful full-state private match")
    require(md["passes"] and quote["passes"] and j["passes"], "The first M omits a necessary paid initial experiment")
    equal((quote["selection"]["g"], quote["selection"]["a"], quote["selection"]["template"], quote.get("first_failure")),
          (j["founder"], j["smaller"], j["sponsor_laws"], None), "the founder's independently lawful exact two-write neutral arm")
    old = baseline["lower_chronology"]
    print_rows = md["chronology"]
    paid_before = [(row["birth"], row["drawn"], row["chosen"]) for row in print_rows["retained_births_before_M"]]
    equal(paid_before, [(row["birth"], row["drawn"], row["actual_cut_payer"]) for row in old["old_draws"]], "each actual or alternate historical payer through the lower cut")
    m_observed, m_paid = source.payers[source.M["birth"] - 1], old["M_payer_in_both_genuine_comparisons"]
    equal((print_rows["cut_M_funding"]["chosen"], print_rows["D_repayment"]["chosen"]), (m_paid, old["D_payer"]), "the independent common M payer and explicit D repayment")
    alternates = [(age, drawn, used) for age, drawn, used in paid_before if drawn != used]
    if m_observed != m_paid:
        alternates.append((source.M["birth"], m_observed, m_paid))
    for printed in (shown["known_historical_alternates_through_M"], later["through_M"]):
        normalized = [(p["birth"], tuple(p["drawn"]), tuple(p["chosen"])) for p in printed]
        equal(normalized, [(a, tuple(drawn), tuple(used)) for a, drawn, used in alternates], "historical source detours retained as part of the qualified paid record")
    return alternates


def run_arm(design, donor_revision, release, group, arm):
    prefix = f"{ARTIFACT}/streams/group-{group}/{arm}"
    names = sealed_names(release, prefix)
    refs = {}

    def read(name):
        require(name in names, f"The sealed group {group} {arm} has no required {name}")
        value, refs[name] = sealed(release, f"{prefix}/{name}")
        return value

    lower, donor_ref = sealed(donor_revision, f"{ARTIFACT}/donors/group-{group}.json")
    same_lower, _ = sealed(release, donor_ref["path"])
    equal(lower, same_lower, "both paths retain the exact previously sealed typed-new layer")
    schedule, seed_ref = sealed(design, f"research/{TICKET}/seeds.json")
    seed = schedule["groups"][group]["upper_seeds"][arm]
    stop = read("stop.json")
    auth = stop["authority"]
    require((auth["design"], auth["group"], auth["arm"], auth["upper_seed"]) == (design, group, arm, seed)
            and auth["caps"] == CAPS and auth["seeds"] == schedule["groups"][group] and stop["lower_donor_seal"] == donor_revision
            and (stop["group"], stop["arm"], stop["donor_sha256"], stop["inherited_science_code"]) == (group, arm, digest(lower), J_PRODUCER_CODE),
            "The released arm changes its seed, lower identity, order, or immutable design")
    summary = {"group": group, "arm": arm, "donor": donor_ref, "binding": refs, "seed_manifest": seed_ref, "production_stop": stop}
    if lower["base"] is None:
        require(names == {"stop.json"} and not stop["enrolled_lower"] and stop["accepted_births"] == stop["raw_offers"] == 0
                and stop["stop"]["status"] == "spent_lower_group" and all(m is None for m in stop["marks"].values()),
                "A spent lower group unexpectedly borrowed a seed or issued an upper attempt")
        return summary | {"M": None, "phases": {}, "marks": {"M": None, "R": None, "U": None}}
    base = tuple(map(tuple, lower["base"]))
    require(digest(base) == lower["base_sha256"] and stop["enrolled_lower"], "The upper did not retain its enrolled lower roster")

    def phase(name, parent=None):
        value = read(name + ".json")
        equal((value["arm"], value["authority"], value["seed"], value["donor_sha256"]), (arm, auth, seed, digest(lower)), "the same upper stream and its underlying layer")
        return value, *reserve(name, value, base, parent)

    def postmark(phase_name, semantics, prior, clock0):
        menu = read(phase_name + "-menus.json.gz")
        if phase_name + ".json" in names:
            tape, _, _ = phase(phase_name, prior)
            audited = replay_phase(semantics, clock0, tape, menu)
        else:
            tape = None
            audited = immediately_closed(semantics, clock0, phase_name, menu)
        ref = stop["phases"][phase_name]["menu_receipt"]
        verify_reference(ref, refs[phase_name + "-menus.json.gz"])
        equal({k: stop["phases"][phase_name][k] for k in audited["published_totals"]}, audited["published_totals"], "duplicate stage and actual-draw totals in the stop manifest")
        equal(menu["disposition"], stop["phases"][phase_name]["disposition"], "frozen terminal verified higher-phase disposition")
        return tape, audited, menu["disposition"]

    m, births, payers = phase("M")
    clock, source, m_proof, m_price = first_mark(base, m, births, payers)
    pre = before_M(base, m, read("M-prices.json.gz"), m_price)
    verify_reference(stop["phases"]["M"]["price_receipt"], refs["M-prices.json.gz"])
    equal({k: stop["phases"]["M"][k] for k in pre}, pre, "pre-M accounting without a qualification denominator")
    terminal = m
    r, u, receiving_proof, first_path, historical = None, None, None, None, None
    marks = {"M": mark_receipt(source.M, m, base) if source else None, "R": None, "U": None}
    no_mark = {"status": "cap", "phase": "M", "birth": clock.age}
    final_disposition = no_mark
    completed = {}
    issued_source = read("source-readings.json.gz")
    verify_reference(stop["source_receipt"], refs["source-readings.json.gz"])
    if source:
        init_pay = read("M-payment.json.gz")
        historical = through_M_account(source, init_pay, stop["historical_payers"])
        verify_reference(stop["phases"]["M"]["source_payment"], refs["M-payment.json.gz"])
        first_path = source.roots
        equal(stop["phases"]["M"]["disposition"], {"status": "complete_actual_mark", "phase": "M", "birth": clock.age}, "first marked source at its actual stop")
        r, completed["R"], final_disposition = postmark("R", source, m, clock)
        terminal = r or terminal
        source_readings(source, issued_source)
        completed["R"]["actual_ancestral_controls"] = source.steps
        completed["R"]["first_actual_D_request"] = source.ancestry.request
        if source.mark:
            marks["R"] = mark_receipt(source.mark, r, base)
            source_receipt = read("receiving-source.json.gz")
            verify_reference(stop["phases"]["R"]["receiving_source"], refs["receiving-source.json.gz"])
            origin_proof = origin(source.source, source_receipt, r)
            reader = ReceivingReplay(source.source)
            u, completed["use"], final_disposition = postmark("use", reader, r, clock)
            terminal = u or terminal
            shown = read("use-readings.json.gz")
            verify_reference(stop["phases"]["use"]["readings"], refs["use-readings.json.gz"])
            if reader.steps:
                receiving_readings(reader, shown)
            else:
                require(not shown["steps"] and not shown["losses"] and shown["end"] == clock.age and shown["decision"] is None,
                        "An immediately closed receiver has scored actual future states")
            panels = {(step["birth"], pane(p)): p for step in reader.steps for p in step["independent_complete_signed_panels"]}
            signs = []
            for row in shown["losses"]:
                age = row["birth"]
                before = base + tuple(map(tuple, u["births"][:age - 1]))
                after = before + (tuple(row["knot"]),)
                proof = verify_issued_loss(reader, panels[age, pane(row)], row, before, after)
                signs.append({"age": age, "knot": row["knot"], "readout": pane(row), "complete": row["complete"], "signs": proof})
            receiving_proof = {"origin": origin_proof, "direct_signed_losses": signs, "paid_steps": reader.steps}
            if reader.mark:
                marks["U"] = mark_receipt(reader.mark, u, base)
                final_disposition = final_disposition | {"status": "provisional_complete_U_pending_independent_replay"}
                endpoint = read("winning-paid-endpoint.json.gz")
                verify_reference(stop["phases"]["use"]["paid_endpoint"], refs["winning-paid-endpoint.json.gz"])
                verify_paid_endpoint(reader, endpoint, marks["U"], source_receipt, u)
                exact = source.sensitivity()
                receiving_proof.update(earlier_exact_payer_sensitivity=exact, complete_paid_states=reader.complete_original_paid_controls)
            if "checkpoint_recovery" in stop:
                recovered = read("checkpoint-recovery.json")
                verify_reference(stop["checkpoint_recovery"], refs["checkpoint-recovery.json"])
                rev = recovered["prefix_seal"]
                require(rev == stop["recovered_prefix_seal"] and recovered["new_raw_draws_to_recover"] == 0 and u is not None,
                        "A resumed scientific phase has no immutable, zero-draw starting checkpoint")
                check_output(["git", "merge-base", "--is-ancestor", rev, release], cwd=ROOT)
                require(set(recovered["files"]) == {"M.json", "M-prices.json.gz", "M-payment.json.gz", "R.json", "R-menus.json.gz"},
                        "The resume changes the scientific prefix boundary")
                for name, reference in recovered["files"].items():
                    _, old_ref = sealed(rev, f"{prefix}/{name}")
                    verify_reference(reference, old_ref)
                    verify_reference(reference, refs[name])
                equal((recovered["last_raw_draw"], recovered["last_issued_R_raw_draw"], recovered["pending_receiving_origin_sha256"]),
                      (len(m["raw"]), len(r["raw"]), digest(source_receipt)), "the two original physical cursors and untouched scientific R state")
                equal((u["raw"][len(r["raw"])][0], u["raw"][len(r["raw"])][1]), (len(r["raw"]) + 1, r["terminal_birth"] + 1),
                      "the first resumed raw event immediately follows the archived R")
                summary["independently_checked_checkpoint_recovery"] = recovered
    else:
        equal(stop["phases"]["M"]["disposition"], no_mark, "the original marked source search exhausted its accepted window")
        require(stop["historical_payers"] is None, "An unformed M charged an ancestral sponsor")
        equal((issued_source["M"], issued_source["R"], issued_source["birth"], issued_source["stage_sha256"]),
              (None, None, clock.age, digest(clock.stage)), "the unqualified initial all-original source detector reached the cap")
    equal(marks, stop["marks"], "every prospective first mark and its separate prices, written donors and grown counts")
    equal(final_disposition, stop["stop"], "the registered stopping disposition")
    require(set(refs) == names and (stop["accepted_births"], stop["raw_offers"], stop["stage_sha256"]) == (clock.age, len(terminal["raw"]), digest(clock.stage)),
            "The arm has uncredited artifacts or a different terminal physical tape")
    return summary | {"M": {"independent": m_proof, "pre_menu_denominator_measured": False, "initial_roster_paid_checks": first_path,
                            "bound_paid_ancestry_record": refs.get("M-payment.json.gz"), "pre_M_total": pre,
                            "independent_earlier_alternates": historical},
                      "marks": marks, "phases": completed, "receiving": receiving_proof}


def run_pairs(design, donor, release, groups, arms=ARMS):
    for previous, newer in ((design, donor), (donor, release)):
        check_output(["git", "merge-base", "--is-ancestor", previous, newer], cwd=ROOT)
    oracle = {}
    for name in ("inputs400", "replay400", "menu400", "study400"):
        path = f"research/{J}/independent/{name}.py"
        raw = git_bytes(J_REFEREE, path)
        require(raw == (ROOT / path).read_bytes(), "An inherited independent verifier changed since its validated J work")
        oracle[path] = sha256(raw).hexdigest()
    for group in groups:
        for arm in arms:
            t0 = perf_counter()
            row = run_arm(design, donor, release, group, arm)
            row["independent_J_reader"] = {"revision": J_REFEREE, "sha256": oracle}
            stored = receipt(f"comparison_group{group}_{arm}.json.gz", row, compressed=True)
            print(json.dumps({"group": group, "arm": arm, "stop": row["production_stop"]["stop"], "receipt": stored,
                              "seconds": round(perf_counter() - t0, 3)}, sort_keys=True), flush=True)


def compact_phases(rows):
    signals = {}
    for phase in ("R", "use"):
        included = [row["phases"][phase] for row in rows if phase in row["phases"]]
        exposure_counts, raw_counts, terminations = Counter(), Counter(), Counter()
        source_counts, missing_data = defaultdict(Fraction), defaultdict(Fraction)
        phase_totals = Counter()
        for r in included:
            exposure_counts.update(r["exposure"]["counts"])
            raw_counts.update(r["draw_counts"])
            p = r["published_totals"]
            phase_totals.update({k: p[k] for k in ("accepted_births", "raw_offers", "refused_or_repeated_offers", "stages_with_qualified_offer",
                                                  "raw_offers_at_qualified_stage", "qualified_spellings_across_stages", "qualified_offers_accepted",
                                                  "physically_legal_missing_payer_stages", "physically_legal_missing_payer_spellings_across_stages")})
            if phase == "use":
                phase_totals.update({k: p[k] for k in ("receiving_raw_offers_with_measured_pair_risk", "receiving_raw_offers_selecting_missing_pair",
                                                      "receiving_accepted_births_selecting_missing_pair", "receiving_stages_with_missing_newest_pair")})
            if certificate := r["terminal_closed"]:
                why = certificate["decisive_reasons"]
                terminations.update(past_payer=bool(why.get("past_unpayable_roles")), closed_sign=bool(why.get("closed_literal_signs")))
            for k in KERNELS:
                source_counts[k] += Fraction(*r["exposure"]["raw_attempt_kernel_mass_sums"][k])
                missing_data[k] += Fraction(*r["missing_payer_raw_mass"][k])
        signals[phase] = {"reached_phases": len(included), "nonempty_trajectory_count": sum(bool(r["published_totals"]["first_qualified_menu"]) for r in included),
                          "raw_counts": dict(raw_counts), "stage_counts": dict(exposure_counts), "phase_totals": {k: int(v) for k, v in phase_totals.items()},
                          "closed_terminal_reasons": dict(terminations),
                          "raw_exposure_by_kernel": {k: ratio(source_counts[k]) for k in KERNELS},
                          "missing_payer_exposure_by_kernel": {k: ratio(missing_data[k]) for k in KERNELS} if phase == "use" else None}
    return signals


def collect_pairs(design, donor, release):
    import gzip

    rr = {}
    summary, binding = sealed(release, f"{ARTIFACT}/summary.json")
    matrix, cases, completed = {}, {}, {}
    for group in GROUPS:
        matrix[group] = {}
        for arm in ARMS:
            stored = HERE / f"comparison_group{group}_{arm}.json.gz"
            record = json.loads(gzip.decompress(stored.read_bytes()))
            own = rr[group, arm] = record
            stop = own["production_stop"]
            require(own["donor"]["commit"] == donor and own["seed_manifest"]["commit"] == design
                    and own["group"] == group and own["arm"] == arm, "A charged trajectory comes from a different release")
            for ref in own["binding"].values():
                if ref["commit"] != release:
                    require(sha256(git_bytes(release, ref["path"])).hexdigest() == ref["sha256"], "A final cohort changes a previously replayed scientific artifact")
            equal(summary["groups"][group][arm], stop, "all sixteen sealed dispositions in the aggregate")
            completed[f"{group}-{arm}"] = str(stored)
            opened = sorted(own["phases"])
            row = {"M": own["marks"]["M"] is not None, "R": own["marks"]["R"] is not None, "U": own["marks"]["U"] is not None,
                   "received_opportunity": bool(own["phases"].get("use", {}).get("published_totals", {}).get("first_qualified_menu")),
                   "end": stop["accepted_births"], "raw": stop["raw_offers"], "terminal": stop["stop"], "opened": opened,
                   "actual_mark_spelling_prices": {label: mark["actual_spelling_prices_both_kernels"] for label, mark in own["marks"].items() if mark},
                   "per_phase": {label: {"priced_stages": r["exposure"]["counts"].get("reached_stages", 0),
                                         "priced_attempts": r["exposure"]["counts"].get("reached_raw_draws", 0),
                                         "raw_exposure": r["exposure"]["raw_attempt_kernel_mass_sums"],
                                         "first_paid_menu": r["published_totals"]["first_qualified_menu"], "closed": r["terminal_closed"]}
                                 for label, r in own["phases"].items()}}
            matrix[group][arm] = row
        equal(rr[group, ARMS[0]]["donor"], rr[group, ARMS[1]]["donor"], "both trajectories in a pair share exactly one independent enrolled lower layer")
        require(rr[group, ARMS[0]]["production_stop"]["authority"]["upper_seed"] != rr[group, ARMS[1]]["production_stop"]["authority"]["upper_seed"],
                "The two arms accidentally share an RNG seed")

    for arm in ARMS:
        rows = [rr[g, arm] for g in GROUPS]
        samples = [matrix[g][arm] for g in GROUPS]
        phases = compact_phases(rows)
        stop_counts = Counter(f"{r['terminal']['phase']}:{r['terminal']['status']}" for r in samples)
        pre_rows = [r["M"]["pre_M_total"] for r in rows if r["M"]]
        cases[arm] = {"assigned": len(rows), "enrolled_lower": sum(r["production_stop"]["enrolled_lower"] for r in rows),
                      "marks": {label: sum(r[label] for r in samples) for label in ("M", "R", "U")},
                      "first_receiving_opportunity": sum(row["received_opportunity"] for row in samples),
                      "stops": dict(stop_counts), "pre_M_unpriced_qualification_attempts": sum(row["raw_offers"] for row in pre_rows),
                      "accepted_births": sum(row["end"] for row in samples), "raw_offers": sum(row["raw"] for row in samples), "phases": phases}
        printed = summary["by_arm"][arm]
        equal({k: cases[arm][k] for k in ("assigned", "enrolled_lower", "marks", "first_receiving_opportunity", "stops")},
              {k: printed[k] for k in ("assigned", "enrolled_lower", "marks", "first_receiving_opportunity", "stops")}, "every reported sampling denominator and stop by law")
        for label, metrics in phases.items():
            shown = printed["phases"][label]
            keys = metrics["phase_totals"]
            equal(({k: shown[k] for k in keys}, shown["entered"], shown["sum_raw_mass_across_draws"]),
                  (keys, metrics["reached_phases"], under_recorded_law(metrics["raw_exposure_by_kernel"])), "paired-sample phase totals and kernel exposure")
            if label == "use":
                equal(shown["sum_missing_pair_marginal_mass_across_measured_draws"], under_recorded_law(metrics["missing_payer_exposure_by_kernel"]),
                      "measured paired-sample missing-payer raw exposure")
    outcomes = {}
    for key in ("M", "R", "U", "received_opportunity"):
        value = Counter("+".join(arm for arm in ARMS if row[arm][key]) or "neither" for row in matrix.values())
        outcomes["first_receiving_opportunity" if key == "received_opportunity" else key] = dict(value)
    equal(outcomes, summary["paired_outcomes_including_spent_lower_groups"], "the paired contrasts including both-arm zeros")
    equal((summary["assigned_pairs"], summary["enrolled_pairs"]), (len(GROUPS), cases["uniform"]["enrolled_lower"]), "the unchanged ordered group denominator")
    return {"authority": binding, "paired_outcomes": outcomes, "groups": matrix, "by_observed_trajectory_law": cases,
            "group_receipts": completed, "qualification_rates_before_M_reported": False, "new_random_draws": 0}


def archive_semantic(group):
    reader_path = f"{J_AREA}/streams/group-{group}"
    donor, ref = sealed(J_SEAL, f"{J_AREA}/donors/group-{group}.json")
    base = tuple(map(tuple, donor["base"]))
    source, binding = sealed(J_SEAL, f"{reader_path}/M.json")
    births, payers = reserve("M", source, base)
    clock, provisional, proof, initial_price = first_mark(base, source, births, payers)
    require(provisional is not None, "The archived semantic pilot has no lawful M")
    r, r_ref = sealed(J_SEAL, f"{reader_path}/R.json")
    r_menus, menus_ref = sealed(J_SEAL, f"{reader_path}/R-menus.json.gz")
    reserve("R", r, base, source)
    r_replay = replay_phase(provisional, clock, r, r_menus)
    measures = {"R": r_replay}
    refs = [ref, binding, r_ref, menus_ref]
    if provisional.mark:
        marked, ref = sealed(J_SEAL, f"{reader_path}/receiving-source.json.gz")
        origin(provisional.source, marked, r)
        read, u_ref = sealed(J_SEAL, f"{reader_path}/use.json")
        tape, menus_ref = sealed(J_SEAL, f"{reader_path}/use-menus.json.gz")
        reserve("use", read, base, r)
        receiver = ReceivingReplay(provisional.source)
        measures["use"] = replay_phase(receiver, clock, read, tape)
        signals, read_ref = sealed(J_SEAL, f"{reader_path}/use-readings.json.gz")
        receiving_readings(receiver, signals)
        refs.extend([ref, u_ref, menus_ref, read_ref])
    return {"archived_only": True, "group": group, "refs": refs, "M_proof": proof, "M_spelling_price": initial_price,
            "M_unpriced_preparation_raw_draws": len(source["raw"]), "stages": measures, "new_draws": 0}


def main():
    parser = ArgumentParser(description=__doc__)
    route = parser.add_mutually_exclusive_group(required=True)
    route.add_argument("--archived-group", type=int, choices=GROUPS)
    route.add_argument("--release")
    parser.add_argument("--design")
    parser.add_argument("--donors")
    parser.add_argument("--groups", nargs="+", type=int, choices=GROUPS)
    parser.add_argument("--only-arm", choices=ARMS)
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024**3, 3 * 1024**3))
    available = os.sched_getaffinity(0)
    os.sched_setaffinity(0, {max(available)})
    t0 = perf_counter()
    if args.archived_group is not None:
        pilot = archive_semantic(args.archived_group)
        print(receipt(f"comparison_archived_group{args.archived_group}.json.gz", pilot, compressed=True))
        print(json.dumps({"group": args.archived_group, "stages": {role: bit["exposure"]["counts"] for role, bit in pilot["stages"].items()},
                          "seconds": round(perf_counter() - t0, 3)}, sort_keys=True))
        return
    if not args.design or not args.donors:
        parser.error("Provide --design and --donors for the explicitly released upper tape")
    if args.collect:
        final = collect_pairs(args.design, args.donors, args.release)
        print(receipt("comparison_summary406.json", final))
        print(json.dumps(final["paired_outcomes"], sort_keys=True))
    else:
        require(args.groups is not None and args.groups == sorted(set(args.groups)), "Explicitly list the released groups in ascending order")
        run_pairs(args.design, args.donors, args.release, args.groups, (args.only_arm,) if args.only_arm else ARMS)


if __name__ == "__main__":
    main()
