"""Track source and possible bypass originals on the sealed post-99 offers."""

from argparse import ArgumentParser
from collections import Counter
from contextlib import ExitStack
from itertools import combinations
import json
from pathlib import Path

from source99 import BYPASSES, FLIP, GROWN, MARK, MATES, ORIGINAL_MASK, SIGNED, SOURCES, T, WORDS
from source99 import archived, arms, ban, bypass_units, current, fixed, inputs, mate_units, model, original_pins, pins, sector, source_receipt


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent.name
FAMILY = f"artifacts/{STUDY}/{STUDY}-E001_free"
SIGNS = tuple(SIGNED)
SLOT, CAP, SEED = 1, 47, 202612053391000
ROLE = {**{f"return_{name}": name for name in SOURCES}, **{f"mate_{name}": "physical" for name in MATES},
        **{tag: name for tag, (name, _) in BYPASSES.items()}, "intact_grown_sign": "physical"}
REQUIRED = ("shared_omit99", "return_omit65", "return_omit58", "return_D", "return_J")


def queries_for(sign):
    return {**{f"return_{name}": sector(name, sign) for name in SOURCES}, **{f"mate_{name}": mate_units(name, sign) for name in MATES},
            **{tag: bypass_units(tag, sign) for tag in BYPASSES}, "intact_grown_sign": pins(GROWN, sign * 3)}


def shares(stock):
    for label in MATES:
        stock[f"shared_{label}"] = {sign: stock[f"return_{label}"][sign] & stock[f"mate_{label}"][sign] for sign in SIGNS}
    x, y = SIGNS
    for sign_sets in stock.values():
        assert {u ^ ORIGINAL_MASK for u in sign_sets[x]} == sign_sets[y]
    return stock


def first_stock(rosters, fixture, queries):
    by_role = {tag: {} for tag in ROLE}
    for sign in SIGNS:
        exact = fixture["signed"][sign]
        for tag, kind in (("restored", "return_"), ("mates_in_intact", "mate_"), ("known_bypasses", "")):
            for name, originals in exact[tag].items():
                by_role[kind + name][sign] = {int(u, 16) for u in originals}
        by_role["intact_grown_sign"][sign] = set(inputs(rosters["physical"], queries[sign]["intact_grown_sign"]))
    return shares(by_role)


def retain_stock(prior, solvers, queries, bank):
    return shares({tag: {sign: {u for u in prior[tag][sign] if solvers[role].solve(assumptions=queries[sign][tag] + bank[u])} for sign in SIGNS}
                   for tag, role in ROLE.items()})


def sizes(stock):
    return {tag: {sign: len(originals) for sign, originals in words.items()} for tag, words in stock.items()}


def open_source(stock):
    return all(stock[key][sign] for key in REQUIRED for sign in SIGNS)


def holder_read(solvers, queries, stock, bank, holders, new_law_prefix):
    result = {}
    old_pairs = {pair for law in new_law_prefix for pair in combinations(law, 2)} if holders else set()
    for h in holders:
        signs, intact_sets = {}, {}
        for sign in SIGNS:
            options, intact_sets[sign] = {}, {}
            for val in "01":
                held = pins((h,), val)
                q = queries[sign]
                subsets = {tag: {u for u in stock[tag][sign]
                                 if solvers[role].solve(assumptions=q[tag] + held + bank[u])} for tag, role in ROLE.items()}
                matched = {f"shared_{tag}": len(subsets[f"return_{tag}"] & subsets[f"mate_{tag}"]) for tag in MATES}
                row = {tag: len(vals) for tag, vals in subsets.items()}
                row.update(matched)
                options[val] = row
                intact_sets[sign][val] = subsets["intact_grown_sign"]
            for val in "01":
                stops = intact_sets[sign][val] - intact_sets[sign][val.translate(FLIP)]
                options[val]["intact_forced_to_this_h_for_some_or_all_inputs"] = len(stops)
                options[val]["intact_forced_h_input_example"] = hex(min(stops)) if stops else None
            signs[sign] = options
        for val in "01":
            assert all(x == signs["1"][val.translate(FLIP)][name] for name, x in signs["0"][val].items() if name != "intact_forced_h_input_example")
        readiness = {val: all(signs["1"][val][key] for key in REQUIRED) for val in "01"}
        named = {}
        for tag, (_, outside) in BYPASSES.items():
            shape = tuple(sorted((4, h, outside)))
            payers = sorted(pair for pair in combinations(shape, 2) if pair in old_pairs)
            opposite = signs["1"]["0"]
            named[tag] = {"present_payers": payers, "source_h_opposite_compatible": readiness["0"],
                          "signed_bypasses_admitting_opposite_h": opposite[tag],
                          "intact_opposite_h_inputs_without_sibling": opposite["intact_forced_to_this_h_for_some_or_all_inputs"]}
        result[h] = {"counts_by_grown_sign_and_h": signs, "compatible_h_values_when_grown_equal_one": [v for v, ok in readiness.items() if ok],
                     "named_outside_mechanisms": named, "intact_sets": intact_sets}
    return result


def brief_holder(data):
    return {h: {k: v for k, v in item.items() if k != "intact_sets"} for h, item in data.items()}


def compare_siblings(before, after):
    result = {}
    for h, item in before.items():
        summary = {}
        for sign, expressions in item["intact_sets"].items():
            per_value = {}
            for val, inputs_before in expressions.items():
                mate = val.translate(FLIP)
                possible_before = expressions[mate]
                actual_after = after[h]["intact_sets"][sign][mate]
                assert actual_after <= possible_before
                lost_before = inputs_before - possible_before
                lost_during = (inputs_before & possible_before) - actual_after
                per_value[val] = {"intact_before": len(inputs_before), "no_sibling_before": len(lost_before),
                                  "sibling_eliminated_at_write": len(lost_during), "kept_sibling_after": len(inputs_before & actual_after),
                                  "example_no_sibling_before": None if not lost_before else hex(min(lost_before)),
                                  "example_sibling_eliminated": None if not lost_during else hex(min(lost_during))}
            summary[sign] = per_value
        result[h] = summary
    return result


def table(board, axes):
    return [w for w in WORDS if board.solve(assumptions=pins(axes, w))]


def candidate(before, after, pane, offer):
    axes, h = pane["axes"], pane["holder"]
    signed = {}
    siblings = archived.cohort(before["physical"], after["physical"], axes, pane["lost"], SLOT)
    for word in pane["lost"]:
        g = word[0] if word[0] == word[2] == word[3] else None
        v = word[SLOT]
        units = pins(axes, word)
        cuts = {}
        for name, (mark, older) in SOURCES.items():
            roster = after[name]
            restored = inputs(roster, units)
            inhibited = inputs(roster, units, ban(older, (signs[mark] for signs in SIGNED.values())))
            aligned_bypass = {} if g is None else inputs(roster, units, ban(older, (SIGNED[g][mark],)))
            opposite = {} if g is None else inputs(roster, units + pins(older, SIGNED[g.translate(FLIP)][mark]))
            mates, released, example = [], [], None
            if name in MATES and g is not None:
                with model(after["physical"]) as actual:
                    for u, state in restored.items():
                        essential = original_pins(u) + mate_units(name, g)
                        same_h = current(actual, essential + pins((h,), v))
                        if same_h is not None:
                            mates.append(u)
                            if example is None:
                                example = {"original": hex(u), "omission": hex(state), "intact_with_same_h": hex(same_h)}
                        if actual.solve(assumptions=essential):
                            released.append(u)
            cuts[name] = {"returns": sorted(restored), "bypasses_both_source_words": sorted(inhibited),
                          "bypasses_aligned_source_word": sorted(aligned_bypass), "opposite_source_sign": sorted(opposite),
                          "strict_aligned": bool(g is not None and restored and not aligned_bypass),
                          "same_original_fixed_h_mate": sorted(mates), "same_original_h_released_mate": sorted(released), "one_complete_pair": example}
        signed[word] = {"grown_sign": g, "h_used": v, "cuts": cuts, "siblings": siblings[word]}
    core = all(r["grown_sign"] is not None and not r["siblings"]["lost"]
               and all(c["strict_aligned"] for c in r["cuts"].values()) and r["cuts"]["omit99"]["same_original_fixed_h_mate"] for r in signed.values())
    secondary = {label: all(r["cuts"][label]["same_original_fixed_h_mate"] for r in signed.values()) for label in ("omit65", "omit58")}
    return {"birth": offer["birth"], "knot": offer["knot"], "payer": offer["held_pair"], "panel": pane, "signed": signed,
            "raw_core": core, "raw_primary": core and secondary["omit65"], "raw_strongest": core and all(secondary.values()),
            "older_fixed_h_mates": secondary}


def exposures_for(panels, h_values, mate_loss, all_old):
    result = Counter(panels=len(panels), full_before=sum(len(p["before"]) == 16 for p in panels),
                     changed=sum(bool(p["lost"]) for p in panels), exact=sum(p["exact"] for p in panels))
    for pane in panels:
        if len(pane["before"]) != 16:
            continue
        h = pane["holder"]
        source = h_values[h]
        valuations = source["compatible_h_values_when_grown_equal_one"]
        sibling_ok = [v for v in valuations if mate_loss[h]["1"][v]["no_sibling_before"] == 0]
        stronger = [v for v in sibling_ok if source["counts_by_grown_sign_and_h"]["1"][v]["shared_omit65"]]
        strongest = [v for v in stronger if source["counts_by_grown_sign_and_h"]["1"][v]["shared_omit58"]]
        result.update(panels_compatible_with_source_values=bool(valuations), panels_with_possible_siblings=bool(sibling_ok),
                      panels_with_possible_siblings_and_65_mate=bool(stronger), panels_with_possible_siblings_and_both_older_mates=bool(strongest),
                      panels_with_all_siblings_after_actual=any(mate_loss[h]["1"][v]["sibling_eliminated_at_write"] == 0 for v in sibling_ok),
                      all_old_with_possible_siblings=bool(all_old and sibling_ok), source_compatible_orientations=len(valuations),
                      source_compatible_orientations_with_impossible_siblings=len(valuations) - len(sibling_ok))
        for name, condition in source["named_outside_mechanisms"].items():
            result[f"{name}_named_and_payable"] += bool(condition["present_payers"])
            result[f"{name}_no_known_bypass_for_opposite_h"] += condition["signed_bypasses_admitting_opposite_h"] == 0
            result[f"{name}_necessary_screen_passed"] += bool(condition["present_payers"] and "0" in sibling_ok
                                                             and condition["signed_bypasses_admitting_opposite_h"] == 0)
    return result


def analyze(source, suffix, offers, payments=None):
    assert len(suffix) == len(offers) and (payments is None or len(payments) == len(offers))
    roster = arms(source)
    questions = {sign: queries_for(sign) for sign in SIGNS}
    stock = first_stock(roster, source_receipt(source), questions)
    bank = {u: original_pins(u) for words in stock.values() for values in words.values() for u in values}
    initial = {tag: {e: sorted(letters) for e, letters in words.items()} for tag, words in stock.items()}
    closed = {tag: {} for tag in stock}
    names = set().union(*roster["physical"])
    born, first_pay = {}, {}
    go_paid = True if payments is not None else None
    ticks = [{"birth": MARK, "signed_counts_after": sizes(stock), "raw_source_after": True, "all_paid": go_paid, "governing_paid": go_paid}]
    tally = Counter()
    exact = []
    with ExitStack() as stack:
        solvers = {tag: stack.enter_context(model(laws)) for tag, laws in roster.items()}
        for local, (law, offer) in enumerate(zip(suffix, offers, strict=True), 1):
            age = MARK + local
            assert offer["birth"] == offer.get("absolute_birth", age) == age and offer["knot"] == list(law) and offer["verdict"] == "accepted"
            pair = set(offer["held_pair"])
            donors = [i for i, old in enumerate(roster["physical"]) if pair < set(old)]
            assert donors and donors == offer["payer_roster_indices"] and set(law) == pair | {offer["third"]}
            pending = {label: before + (law,) for label, before in roster.items()}
            assert archived.canonical_hash(pending["physical"]) == offer["stage_sha256"]
            eligible = sorted(set(law) & born.keys())
            novel = set(law) - names
            assert novel <= {len(names)}
            panes = [{"holder": h, "holder_birth": born[h], "axes": T[:SLOT] + (h,) + T[SLOT + 1:], "slot": SLOT,
                      "before": table(solvers["physical"], T[:SLOT] + (h,) + T[SLOT + 1:])} for h in eligible]
            before_h = holder_read(solvers, questions, stock, bank, eligible, roster["physical"])
            for solver in solvers.values():
                for sign in (1, -1):
                    solver.add_clause([sign * (n + 1) for n in law])
            latter = retain_stock(stock, solvers, questions, bank)
            after_h = holder_read(solvers, questions, latter, bank, eligible, pending["physical"])
            sibling_outlook = compare_siblings(before_h, after_h)
            for pane in panes:
                now = table(solvers["physical"], pane["axes"])
                assert set(now) <= set(pane["before"])
                pane.update(after=now, lost=[word for word in pane["before"] if word not in now], exact=len(pane["before"]) == 16 and len(now) == 14)
                if pane["exact"]:
                    a, b = pane["lost"]
                    assert a.translate(FLIP) == b and all(len({w[:j] + w[j + 1:] for w in now}) == 8 for j in range(4))
                    exact.append(candidate(roster, pending, pane, offer))
            removed = {}
            for label, words in latter.items():
                cuts = {sign: sorted(stock[label][sign] - these) for sign, these in words.items()}
                if any(cuts.values()):
                    removed[label] = cuts
                for sign, remaining in words.items():
                    if not remaining:
                        closed[label].setdefault(sign, age)
            pay_now = all_paid = governing_paid = None
            if payments is not None:
                p = payments[local - 1]
                assert (age, law, tuple(offer["held_pair"])) == (p["birth"], tuple(p["knot"]), tuple(p["payer"]))
                pay_now = p["roles"]
                all_paid = all(pay_now.values())
                governing_paid = all(pay_now[name] for name in p["governing"])
                for tag, ok in pay_now.items():
                    if not ok:
                        first_pay.setdefault(tag, {"birth": age, "event": offer["knot"], "payer": offer["held_pair"], "failure": p["records"][tag]})
                    else:
                        assert tag not in first_pay
            raw_before, raw_after = open_source(stock), open_source(latter)
            for label, okay in (("all", True), ("raw_before", raw_before), ("raw_after", raw_after),
                                ("paid_before", raw_before and ticks[-1]["all_paid"]), ("paid_after", raw_after and all_paid),
                                ("governing_before", raw_before and ticks[-1]["governing_paid"]), ("governing_after", raw_after and governing_paid)):
                if not okay:
                    continue
                tally[f"{label}_births"] += 1
                tally[f"{label}_introduced"] += len(novel)
                tally[f"{label}_direct_holders"] += len(eligible)
                values = before_h if label.endswith("before") else after_h
                counted = exposures_for(panes, values, sibling_outlook, not novel)
                for name, val in counted.items():
                    tally[label + "_" + name] += val
            ticks.append({"birth": age, "knot": law, "payer": offer["held_pair"], "new_names": sorted(novel),
                          "signed_counts_before": ticks[-1]["signed_counts_after"], "signed_counts_after": sizes(latter),
                          "raw_source_before": raw_before, "raw_source_after": raw_after, "all_paid_before": ticks[-1]["all_paid"],
                          "all_paid": all_paid, "governing_paid": governing_paid, "paid_roles": pay_now,
                          "holder_before": brief_holder(before_h), "holder_after": brief_holder(after_h),
                          "siblings_from_before_to_after": sibling_outlook, "panels": panes, "removed_original_inputs": removed})
            stock, roster = latter, pending
            born.update({n: age for n in novel})
            names.update(novel)
    return {"start": MARK, "end": MARK + len(suffix), "ordered_stage_sha256": archived.canonical_hash(roster["physical"]),
            "initial_original_inputs": initial, "prefixes": ticks, "cohorts_first_closed": closed, "first_payment_failures": first_pay,
            "first_necessary_source_closure": next((t["birth"] for t in ticks if not t["raw_source_after"]), None),
            "exposure": dict(tally), "exact_candidates": exact}


def payment_status(readings):
    required, governing = (set(readings[k]) for k in ("primary_paid_roles", "governing_thirteen_roles"))
    assert len(required) == 17 and len(governing) == 13 and governing < required
    records = readings["first_failures"]
    assert set(records) == required
    statuses, died = [], set()
    for row in readings["retained_steps"]:
        checks = row["arms"]
        assert set(checks) == required and checks["physical"]["passes"]
        for name, check in checks.items():
            if check["passes"]:
                assert name not in died and check["drawn"] == row["payer"] and check["physical_knot"] == row["knot"]
                assert check["drawn_used"] and check["drawn_held"] and check["required_payer"] == check["mapped_drawn"] and check["gate"]["passes"]
            elif name not in died:
                assert records[name]["birth"] == row["birth"]
                died.add(name)
        statuses.append({"birth": row["birth"], "knot": row["knot"], "payer": row["payer"], "governing": sorted(governing),
                         "roles": {name: check["passes"] for name, check in checks.items()}, "records": records})
    assert died == {name for name, value in records.items() if value is not None}
    return statuses


def compare_primary(ours, official):
    for x, y in zip(ours["prefixes"][1:], official["prefixes"], strict=True):
        assert x["birth"] == y["birth"] and x["all_paid"] == y["all_seventeen_paid"]
        for p, r in zip(x["panels"], y["panels"], strict=True):
            assert list(p["axes"]) == r["axes"] and p["holder"] == r["holder"] and p["holder_birth"] == r["holder_birth"]
            assert p["lost"] == r["words_lost"] and p["exact"] == r["exact_16_to_14"]
            assert sum(1 << int(w, 2) for w in p["before"]) == r["before_mask"]
            assert sum(1 << int(w, 2) for w in p["after"]) == r["after_mask"]
    for x, y in zip(ours["exact_candidates"], official["losses"], strict=True):
        assert x["birth"] == y["birth"] and list(x["panel"]["axes"]) == y["axes"]
        assert all(x[key] == y["gates"][key] for key in ("raw_core", "raw_primary", "raw_strongest"))


def released(seal, groups):
    assert 1 <= len(groups) <= 8 and groups == list(range(len(groups)))
    source = fixed()
    origin = archived.canonical_hash(source["stage"])
    result = []
    for group in groups:
        root = f"{FAMILY}/streams/stream-{group}"
        tape, physical = archived.archive(f"{root}/physical.json", seal)
        book, receipts = archived.archive(f"{root}/readings.json.gz", seal)
        stop, termination = archived.archive(f"{root}/stop.json", seal)
        assert tape["group"] == stop["stream"] == group and tape["seed"] == stop["seed"] == SEED + group
        assert tape["whole_source_stage"] == book["fork_stage_sha256"] == origin and tape["birth_offset"] == book["start"] == MARK
        end = tape["terminal_absolute_birth"]
        assert end == book["end"] == stop["end"] and MARK < end <= MARK + CAP
        assert tape["decision"] == book["decision"] == stop["winner"]
        if stop["winner"] is None:
            assert end == MARK + CAP
        else:
            assert group == groups[-1] and stop["winner"]["birth"] == end
        raw = [row for row in tape["raw"] if row[5] == "accepted"]
        events = tape["accepted_events"]
        for local, (event, row) in enumerate(zip(events, raw, strict=True), 1):
            assert row == [event["raw_draw"], local, event["held_pair"], event["third"], event["knot"], "accepted", event["gate_reason"]]
        tracked = analyze(source, tuple(map(tuple, tape["births"])), events, payment_status(book))
        assert tracked["ordered_stage_sha256"] == tape["stage_sha256"] == stop["stage_sha256"]
        compare_primary(tracked, book)
        result.append({"group": group, "physical": physical, "paid_readings": receipts, "stop": termination, "tracker": tracked})
    return {"science_seal": seal, "source_references": source["references"], "histories": result, "new_draws": 0}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--release", help="Scientific revision for the reached tapes and paid receipts")
    parser.add_argument("--groups", type=int, nargs="+", default=list(range(8)))
    args = parser.parse_args()
    if args.release:
        output = released(args.release, args.groups)
    else:
        output = {"source_only": analyze(fixed(), (), ()), "new_draws": 0}
    print(json.dumps(output, sort_keys=True, separators=(",", ":")))
