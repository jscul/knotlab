"""Independent payer-labelled search at the registered birth-71 prefix."""

import argparse
from collections import Counter
from functools import cache
import gzip
from hashlib import sha256
import json
from time import perf_counter

from prefix377 import (AGE, HERE, HOLDER, LIBRARY_SEAL, PRIOR, Q, Q_EXCLUDED, R, R_EXCLUDED, audit, exact, exact_original_cohort,
                       known_prefix, need, originals, previous)


TARGETS = tuple(R[:slot] + (HOLDER,) + R[slot+1:] for slot in range(4))
STRICT = ("omit_M_K", "omit_D", "omit_J")
SOURCES = {"R": (R, R_EXCLUDED), "Q": (Q, Q_EXCLUDED)}
DEST = f"artifacts/{HERE.parent.name}/{HERE.parent.name}-E001_offers"
ARM_NAMES = {"keep_M_K": "intact", "matched_intact": "requested_intact", "omit_51_literal": "omit_51",
             "matched_51_true": "fresh_true", "matched_51_null": "fresh_null"}
CUT_NAMES = {"omit_M": "M", "omit_K": "K", "omit_M_K": "MK", "omit_D": "D", "omit_J": "J", "omit_51_literal": "omit_51"}


def filters(axes, words):
    return tuple(tuple(-lit for lit in exact.literals(axes, word)) for word in words)


@cache
def witnesses_before(roster, axes, clauses=()):
    with exact.Projection(roster, clauses) as projection:
        return projection.table(axes)


def shortened(roster, law, axes, clauses=()):
    """Reread only words whose previous complete state is rejected by the new law."""
    available = witnesses_before(roster, axes, clauses)
    with exact.Projection(roster + (law,), clauses) as solver:
        result = {}
        for word, state in available.items():
            model = state if exact.mixed(state, law) else solver.witness(axes, word)
            if model is not None:
                result[word] = model
    return result


def required_words(before, law, gate):
    if gate["passes"]:
        return None
    triple, first = gate["missing_triple"], gate["missing_word"]
    signs = first, first.translate(previous.FLIP)
    with exact.Projection(before) as prior, exact.Projection(before + (law,)) as after:
        earlier = {w: prior.witness(triple, w) for w in signs}
        need(all(r is not None for r in earlier.values()) and all(after.witness(triple, w) is None for w in signs),
             "The whole-stage refusal claims a word already missing or still present")
    return {"triple": triple, "prior_signed_states": {word: hex(state) for word, state in earlier.items()}}


@cache
def gate_at(roster, law):
    gate = audit.gate(roster, law)
    return {"verdict": gate, "lost_required_words": required_words(roster, law, gate)}


def payer_step(roster, law, pair, width):
    payment = audit.payment(roster, law, width, pair)
    gate = gate_at(roster, law)
    exact_held = pair in payment["all"]
    return {"law": law, "required_pair": pair, "available_aliases": payment["all"], "donors": payment["donors"],
            "actual_pair_held": exact_held, "whole_when_written": gate, "passes": exact_held and gate["verdict"]["passes"],
            "first_refusal": "unpaid" if not exact_held else None if gate["verdict"]["passes"] else "gate"}


def attest_payers(physical, controls, law, pair):
    width = 1 + max(exact.names(physical))
    receipts = {"physical": payer_step(physical, law, pair, width)}
    need(receipts["physical"]["actual_pair_held"], "The independent physical proposal has no source payer")
    for name, branch in controls.items():
        receipts[name] = payer_step(branch.paid, branch.names(law), branch.names(pair), width + branch.offset)
    return receipts


def signed_cut(roster, law, axes, signs):
    plain = shortened(roster, law, axes)
    restrictions = {name: shortened(roster, law, axes, filters(*old)) for name, old in SOURCES.items()}
    restored = {}
    for word in signs:
        if word in plain:
            real = plain[word]
            restored[word] = {"real": hex(real), "R_word": exact.read(real, R), "Q_word": exact.read(real, Q)}
    return {"restored": restored,
            "bypasses": {name: {word: hex(table[word]) for word in signs if word in table} for name, table in restrictions.items()},
            "after_words": tuple(plain), "after_reimposed_words": {name: tuple(table) for name, table in restrictions.items()}}


def preexisting_choices(roster, law, axes, signs):
    other = tuple(n for n in law if n != HOLDER)
    modes = {"free": ()} | {name: filters(*values) for name, values in SOURCES.items()}
    counts = {}
    h = axes.index(HOLDER)
    for mode, clauses in modes.items():
        result = {}
        after = shortened(roster, law, axes, clauses)
        with exact.Projection(roster, clauses) as before:
            for word in signs:
                possible = {bits: before.witness(axes, word, exact.literals(other, bits)) for bits in ("00", "01", "10", "11")}
                found = {bits: value for bits, value in possible.items() if value is not None}
                need((word in after) == any(bits != word[h] * 2 for bits in found),
                     "The projected pre-birth values do not explain the signed disappearance")
                result[word] = {bits: hex(value) for bits, value in found.items()}
        counts[mode] = result
    return counts


def score_law(physical, cuts, law):
    results = []
    for slot, axes in enumerate(TARGETS):
        before, after = witnesses_before(physical, axes), shortened(physical, law, axes)
        lost = tuple(word for word in before if word not in after)
        row = {"slot": slot, "axes": axes, "before": tuple(before), "after": tuple(after), "lost": lost,
               "retains_32": 32 in axes, "archived_axes": axes == (0, 3, 32, 46),
               "exact_shape": False, "raw_both": False, "raw_local": False, "raw_ancestral": False}
        results.append(row)
        if tuple(before) != exact.ALL4 or len(after) != 14:
            continue
        first, second = lost
        need(first.translate(previous.FLIP) == second and exact.check_knot(after), "A complementary 16-to-14 loss fails the native relation test")
        exact.canonical_cli(tuple(after), slot)
        support = audit.exact_input_counts(physical, physical + (law,), 27, axes, lost, slot)
        survives = all(r["support"] == r["survives"] > 0 for r in support.values())
        classification = {word: exact_original_cohort(physical, physical + (law,), axes, word, slot) for word in lost}
        for word, tally in classification.items():
            need(tally["supporting_originals"]["count"] == support[word]["support"] and
                 tally["classifications"]["same_retained_values_sibling"]["count"] == support[word]["survives"],
                 "The independent fixed-original counts disagree")
        views = {name: signed_cut(branch, law, axes, lost) for name, branch in cuts.items()}
        immediate = views["omit_51_literal"]
        local = set(immediate["restored"]) == set(lost) and not immediate["bypasses"]["R"]
        ancestral = all(not views[n]["restored"] for n in ("omit_M", "omit_K")) and all(
            set(views[n]["restored"]) == set(lost) and not any(views[n]["bypasses"].values()) for n in STRICT)
        diagnostics = {label: preexisting_choices(stage, law, axes, lost) for label, stage in ({"physical": physical} | cuts).items()}
        row.update(exact_shape=True, original_support=support, original_input_classifications=classification, all_intact_originals_survive=survives,
                   head_restoration=local, ancestor_restoration=ancestral, raw_local=local and survives,
                   raw_ancestral=ancestral and survives, raw_both=local and ancestral and survives, raw_cuts=views,
                   exact_prebirth_completions=diagnostics)
    return results


def panels(branch, raw_law, axes):
    mapped_axes = branch.names(axes)
    mapped_law = branch.names(raw_law)
    responses = {}
    modes = {"free": ((), ())} | {name: (filters(old, words), filters(branch.names(old), words))
                                   for name, (old, words) in SOURCES.items()}
    for name, (raw_reimposition, paid_reimposition) in modes.items():
        before = witnesses_before(branch.bare, axes, raw_reimposition)
        after = shortened(branch.bare, raw_law, axes, raw_reimposition)
        left = witnesses_before(branch.paid, mapped_axes, paid_reimposition)
        right = shortened(branch.paid, mapped_law, mapped_axes, paid_reimposition)
        need(tuple(before) == tuple(left) and tuple(after) == tuple(right), "A paid control changes its exact raw reading")
        evidence = {}
        for word, state in after.items():
            lifted = branch.lift(state)
            need(exact.read(lifted, mapped_axes) == word and all(exact.mixed(lifted, law) for law in branch.paid + (mapped_law,)),
                 "A complete state from the after table cannot be lifted through the comparison")
            for restriction in paid_reimposition:
                need(any((value > 0) == bool(lifted & (1 << (abs(value) - 1))) for value in restriction),
                     "A paid lift bypasses a specified R or Q restriction")
            evidence[word] = hex(lifted)
        responses[name] = {"before": tuple(before), "after": tuple(after), "all_after_lifts": evidence}
    return responses


def compare_paid(physical, controls, law, row, payable):
    axes, signs, slot = row["axes"], row["lost"], row["slot"]
    projections, switches, input_counts, restored_inputs = {}, {}, {}, {}
    width = 1 + max(exact.names(physical))
    for name, comparison in controls.items():
        if not payable[name]["passes"]:
            continue
        projections[name] = {label: panels(comparison, law, which) for label, which in (("target", axes), ("R", R), ("Q", Q))}
        if name in ("keep_M_K", "matched_intact", "matched_51_true"):
            paid_now = comparison.paid + (comparison.names(law),)
            measured = audit.exact_input_counts(comparison.paid, paid_now, 27, comparison.names(axes), signs, slot)
            need(measured == row["original_support"], "The paid intact history changes fixed original assignments")
            input_counts[name] = measured
        cut_name = "omit_51_literal" if name == "matched_51_null" else name
        literals = row["raw_cuts"].get(cut_name)
        if not literals or not literals["restored"]:
            continue
        intact_name = "matched_51_true" if cut_name == "omit_51_literal" else "matched_intact" if name == "omit_D" else "keep_M_K"
        intact = controls[intact_name]
        fixed = {}
        cohort = {}
        for word, witness in literals["restored"].items():
            real = int(witness["real"], 16)
            pins = exact.read(real, range(width))
            lifted = comparison.lift(real)
            need(exact.read(lifted, comparison.names(range(width))) == pins, "A complete witness changes during its private lift")
            for stage in (comparison.paid, comparison.paid + (comparison.names(law),)):
                with exact.Projection(stage) as state:
                    need(state.witness(comparison.names(range(width)), pins) is not None, "A complete raw witness does not lift")
            for stage in (intact.paid, intact.paid + (intact.names(law),)):
                with exact.Projection(stage) as state:
                    need(state.witness(intact.names(range(width)), pins) is None, "A restored fixed state also satisfies the referenced intact history")
            fixed[word] = {"paid": hex(lifted), **witness}
            found = originals(comparison.bare + (law,), axes, word)
            paid = originals(comparison.paid + (comparison.names(law),), comparison.names(axes), word)
            need(found == paid, "A matched omission changes the complete restored inputs")
            cohort[word] = {"count": len(found), "original_inputs_sha256": previous.stamp(sorted(found))}
        switches.update({name: fixed})
        restored_inputs[name] = cohort
    return {"exact_projections": projections, "signed_fixed_switches": switches, "paid_intact_inputs": input_counts,
            "restored_inputs": restored_inputs}


def replay(physical, cuts, controls, offers, *, checked_stop):
    checked, first = [], None
    per_law, paid_readings = {}, {}
    for position, (law, offered_pair) in enumerate(offers[:checked_stop], 1):
        controls_at_law = attest_payers(physical, controls, law, offered_pair)
        if law not in per_law:
            per_law[law] = score_law(physical, cuts, law) if controls_at_law["physical"]["passes"] else []
        rows = []
        for reading in per_law[law]:
            raw = dict(reading)
            complete = raw["raw_both"] and all(r["passes"] for r in controls_at_law.values())
            raw["qualifies"] = complete
            if raw["exact_shape"] and (raw["raw_local"] or raw["raw_ancestral"] or raw["raw_both"]):
                evidence = (law, raw["slot"], tuple(name for name, checked in controls_at_law.items() if checked["passes"]))
                if evidence not in paid_readings:
                    paid_readings[evidence] = compare_paid(physical, controls, law, raw, controls_at_law)
                raw["paid_readings"] = paid_readings[evidence]
            if complete and first is None:
                first = {"offer_rank": position, "knot": law, "payer": offered_pair, "slot": raw["slot"],
                         "axes": raw["axes"], "signs": raw["lost"]}
            rows.append(raw)
        checked.append({"rank": position, "knot": law, "payer": offered_pair, "pay_and_gate": controls_at_law, "readings": rows})
        if first:
            break
    statuses = {"tested_offers": len(checked), "tested_distinct_laws": len(per_law), "offer_passes": Counter(),
                "offer_shapes": Counter(), "readings": Counter(), "distinct_readings": Counter()}
    names = ("exact_shape", "head_restoration", "ancestor_restoration", "all_intact_originals_survive", "raw_local", "raw_ancestral", "raw_both", "qualifies")
    read_seen = set()
    for offer in checked:
        statuses["offer_passes"].update(name for name, gate in offer["pay_and_gate"].items() if gate["passes"])
        statuses["offer_shapes"].update(label for label, yes in (
            ("all_arms_actual_pair_held", all(r["actual_pair_held"] for r in offer["pay_and_gate"].values())),
            ("all_arms_paid_and_legal", all(r["passes"] for r in offer["pay_and_gate"].values()))) if yes)
        for spot in offer["readings"]:
            statuses["readings"].update(k for k in names if spot.get(k))
            identifier = (offer["knot"], spot["slot"])
            if identifier not in read_seen:
                statuses["distinct_readings"].update(k for k in names if k != "qualifies" and spot.get(k))
                read_seen.add(identifier)
    return {"tested": checked, "statistics": statuses, "first_match": first}


def mask_of(words):
    return sum(1 << int(word, 2) for word in words)


def reconcile(physical, controls, result, issued):
    """Read the producer receipt after the independent search, and preserve a split stop if needed."""
    offers = result["tested"]
    seen = set()
    need(len(issued["rows"]) == issued["bound"], "The issued bound differs from its own assessed rows")
    for own, saved in zip(offers, issued["rows"]):
        need(own["rank"] == saved["rank"] and list(own["knot"]) == saved["knot"] and list(own["payer"]) == saved["payer"],
             "A payer-labelled trial changed its rank")
        gates = saved["gates"]
        for label, payer in own["pay_and_gate"].items():
            old = gates["arms"][ARM_NAMES.get(label, label)]
            need(list(payer["required_pair"]) == old["mapped_drawn"] and payer["actual_pair_held"] == old["drawn_held"]
                 and payer["passes"] == old["passes"] == old["drawn_used"], "A sealed gate disagrees on required payer or legality")
            aliases = {tuple(item["held_pair"]) for item in old["aliases"]}
            need(aliases == set(payer["available_aliases"]), "An exact offered label has different available paying aliases")
            if "gate" in old:
                advertised = old["gate"]
                need(advertised["passes"] == payer["whole_when_written"]["verdict"]["passes"], "Whole-stage exact checks disagree")
                if not advertised["passes"]:
                    roster = physical if label == "physical" else controls[label].paid
                    other = advertised | {"missing_triple": tuple(advertised["missing_triple"])}
                    required_words(roster, payer["law"], other)
        if own["knot"] not in seen:
            seen.add(own["knot"])
            law = issued["logicals"][saved["logical_index"]]
            need(list(own["knot"]) == law["knot"] and len(own["readings"]) == len(law["panels"]), "A distinct law has different physical coverage")
            for raw, posted in zip(own["readings"], law["panels"], strict=True):
                need(raw["slot"] == posted["slot"] and list(raw["axes"]) == posted["axes"] and raw["exact_shape"] == posted["exact"]
                     and mask_of(raw["before"]) == posted["before_mask"] and mask_of(raw["after"]) == posted["after_mask"],
                     "An independently derived target mask or source reading differs")
                if not raw["exact_shape"]:
                    continue
                need(raw["head_restoration"] == posted["immediate"] and raw["ancestor_restoration"] == posted["older"]
                     and raw["all_intact_originals_survive"] == posted["original_survival"] and raw["raw_both"] == posted["both_raw"],
                     "The registered signed input, local or ancestral classification differs")
                for name, claims in raw["raw_cuts"].items():
                    summary = posted["cut_summary"][CUT_NAMES[name]]
                    restores = len(claims["restored"]) == 2
                    need(summary == {"restores": restores, "only_R": restores and not claims["bypasses"]["R"],
                                     "only_Q": restores and not claims["bypasses"]["Q"]}, "A signed reinstatement or restoration disagrees")
        need(saved["winning_slots"] == [r["slot"] for r in own["readings"] if r["qualifies"]], "The offer's qualified slots disagree")
    proposed = issued["winner"]
    independent = result["first_match"]
    if proposed is None:
        return independent is None and len(offers) == issued["bound"]
    own = independent or {}
    return all(a in own and json.loads(previous.encode(own[a])) == proposed[b] for a, b in
               (("offer_rank", "rank"), ("knot", "knot"), ("payer", "payer"), ("slot", "slot"), ("axes", "axes"), ("signs", "words")))


def emit(path, value):
    with path.open("xb") as handle:
        handle.write(gzip.compress(previous.encode(value), mtime=0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("prefix", "pilot", "replay"))
    parser.add_argument("--registration")
    parser.add_argument("--order-seal")
    parser.add_argument("--order-path", default=f"research/{HERE.parent.name}/offer_register/register.json")
    parser.add_argument("--scan-seal")
    parser.add_argument("--scan-path", default=f"{DEST}/scan.json.gz")
    parser.add_argument("--stop", type=int)
    args = parser.parse_args()
    clock = perf_counter()
    if args.phase == "pilot":
        base = ((0, 1, 2), (0, 1, 3))
        lawful = payer_step(base, (1, 2, 4), (1, 2), 4)
        wrong = payer_step(base, (1, 2, 4), (2, 4), 4)
        impossible = payer_step(base + ((0, 3, 4),), (1, 2, 4), (1, 2), 5)
        need(lawful["passes"] and wrong["first_refusal"] == "unpaid" and wrong["whole_when_written"]["verdict"]["passes"],
             "A different payer improperly changes the whole-stage result or takes an unheld pair")
        need(impossible["first_refusal"] == "gate", "An earlier staged mixed-state gate can be bypassed")
        planted = preexisting_choices(((0, 1, 2), (2, 3, 46)), (0, 1, 46), (0, 1, 46, 3), ("0001", "1110"))
        need(tuple(planted["free"]["0001"]) == ("00",) and tuple(planted["free"]["1110"]) == ("11",),
             "The planted signed refusal doesn't have both forced equal completions")
        local, ref_101 = previous.git_record(LIBRARY_SEAL, f"research/{PRIOR}/one_change/result.json.gz")
        older, ref_60 = previous.git_record(LIBRARY_SEAL, f"research/{PRIOR}/independent_request/further_ancestry_0_1_2_3_4_5_6_7.json.gz")
        tested = next(row for row in older["groups"][0]["candidates"] if row["birth"] == 60 and row["slot"] == 2)
        need(local["local_paid"] and not local["ancestry_raw"] and tested["ancestral_paid"] and not tested["raw_local"],
             "The earlier local-only and earlier ancestral-only calibrations are no longer distinguished")
        print(json.dumps({"valid": lawful, "same_append_wrong_payer": wrong, "rejected_stage": impossible,
                          "planted_prebirth_completions": planted, "archived_calibrations": {"local_101": ref_101, "ancestral_60": ref_60}}, indent=2))
        return
    physical, cuts, controls, offers, source, history = known_prefix()
    if args.phase == "prefix":
        items = [{"knot": law, "payer": pair} for law, pair in offers]
        manifest = {"source": source, "offers": items, "slots": TARGETS, "prior_private_chronology": history}
        emit(HERE / "prefix.json.gz", manifest)
        print(json.dumps({"offers": len(offers), "distinct": len({law for law, _ in offers}),
                          "prefix": source, "first_and_last": (items[0], items[-1]), "seconds": perf_counter()-clock}, indent=2))
        return
    need(args.registration and args.order_seal and args.scan_seal, "Replay requires the authorized registration, producer order and stop seals")
    design = previous.git_bytes(args.registration, f"research/{HERE.parent.name}/preregistration.md")
    issued, order_ref = previous.git_record(args.order_seal, args.order_path)
    scanned, scan_ref = previous.git_record(args.scan_seal, args.scan_path)
    stop = scanned["bound"]
    declared = tuple((tuple(row["knot"]), tuple(row["payer"])) for row in issued["offers"])
    need(declared == offers and 0 < stop <= len(offers) and (args.stop is None or args.stop == stop)
         and scanned["order_seal"] == args.order_seal and scanned["plan"] == args.registration,
         "The producer roster or stop changes the independent order")
    result = replay(physical, cuts, controls, offers, checked_stop=stop)
    result.update(source=source, registration=args.registration, design_sha256=sha256(design).hexdigest(),
                  producer_order=order_ref, producer_scan=scan_ref, authorized_stop=stop)
    agreement = reconcile(physical, controls, result, scanned)
    emit(HERE / f"replay_through_{stop}.json.gz", result | {"same_stopping_decision": agreement})
    print(json.dumps({"first_match": result["first_match"], "statistics": result["statistics"],
                      "same_stopping_decision": agreement, "seconds": perf_counter()-clock}, indent=2))


if __name__ == "__main__":
    main()
