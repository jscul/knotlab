"""Exhaust the registered W menus using forced partners on each prior signed word."""

from collections import defaultdict
from fractions import Fraction
from itertools import combinations, product
from argparse import ArgumentParser
from hashlib import sha256
import json
from subprocess import check_output
from time import perf_counter

from pysat.solvers import Glucose4

from replay_w import ARM, CAP, DESIGN, FAMILY, FIRST_RAW, ROOT, START, base_and_prefix
from signed_w import RESTORES, names, table
from grown_census import cnf, pins
from grown_controls import held_pairs, originals, payment_row, read_state
from grown_inputs import ancestry, at, digest, remember, require
from physical_q import raw_mass


def fraction(w):
    return w.numerator, w.denominator


def word_order(text, before, after):
    return "".join(text[before.index(v)] for v in after)


def panel_key(panel):
    original = tuple(panel["axes"])
    ordered = tuple(sorted(original))
    return panel["holder"], panel["slot"], ordered, tuple(sorted(word_order(w, original, ordered) for w in panel["words"]))


def panel_matches(internal, published):
    index, slot, axes, missing = panel_key(published)
    source_axes = tuple(published["axes"])
    require(panel_key(internal) == (index, slot, axes, missing) and internal["holder_birth"] == published["holder_birth"],
            "A preoffer conclusion changes the exact eligible holder, slot or complementary loss")
    review = internal["controls"]
    comparisons = []
    for producer_sign, row in published["signed"].items():
        current = word_order(producer_sign, source_axes, axes)
        siblings = review["complete_original_siblings"][current]
        mate = review["fixed_original_mate"][current]
        require(review["alignment"][current] == row["source_word"] and all(row["checks"].values())
                and set(siblings["complete_before_originals"]) == {e["original_input"] for e in row["intact_siblings"]["rows"]}
                and set(mate["paired_originals"]) == set(row["fixed_mates"]["omit_41"]["proof"]["rows"])
                and mate["post_mate_count"] == row["fixed_mates"]["omit_41"]["count"],
                "An eligible spelling changes the complete original siblings or fixed-original mate set")
        for role, restoration in row["restorations"].items():
            require(restoration["expected_source_word"] == row["source_word"] and restoration["only_aligned"] and not restoration["bypass"]
                    and set(review["originals_by_comparison"][role][current]) == set(restoration["originals"]),
                    "A prospective signed restoration changes an original input or permits an unaligned bypass")
        comparisons.append({"word": current, "complete_original_siblings": siblings["before_count"],
                            "complete_original_mates": mate["post_mate_count"],
                            "original_counts_by_cut": {k: len(v["originals"]) for k, v in row["restorations"].items()}})
    return comparisons


def forced_partners(pre, axis, expected, h, width):
    these = pins(axis, expected)
    canon = expected[axis.index(h)]
    possible = pre.solve(assumptions=these)
    require(possible, "A full four-word preoffer reading lacks its tested anchored word")
    state = set(pre.get_model())
    equal = [v for v in range(width) if v != h and (v+1 if canon == "1" else -v-1) in state]
    opposite = "0" if canon == "1" else "1"
    return [v for v in equal if not pre.solve(assumptions=these + pins((v,), opposite))]


def compiled_menu(observer):
    stage = observer.layouts["physical"][0]
    all_payers = held_pairs(stage)
    source, old = observer.source["axes"], observer.source["signs"][0]
    age, newest = observer.age, max(observer.born)
    width = newest + 1
    born = {h: born for h, born in observer.born.items() if born > observer.source["birth"]}
    incident = sum(newest in p for p in all_payers)
    recipe = {"age": age, "stage_sha256": digest(stage), "width": width, "held_pairs": len(all_payers), "grown": born,
              "newest_upper": newest, "held_incident": incident}
    irreversible = observer.obstructions()
    if irreversible:
        return recipe | {"structural_laws": [], "signed": {}, "paid": {}, "refusals": {}, "actual_raw_mass": Fraction(),
                         "uniform_raw_mass": Fraction(), "irreversible": irreversible}
    candidates = defaultdict(set)
    with Glucose4(bootstrap_with=cnf(stage)) as pre:
        for h, slot in product(sorted(born), range(4)):
            axis = tuple(sorted((*[v for i, v in enumerate(source) if i != slot], h)))
            if len(table(stage, axis)) != 16:
                continue
            expected = dict(zip(source, old, strict=True))
            for b in "01":
                current = "".join(b if v == h else expected[v] for v in axis)
                # A written law closes this input iff its other two names are
                # both forced to agree with h in every prior realization.
                forced = forced_partners(pre, axis, current, h, width)
                for x, y in combinations(forced, 2):
                    if x in axis and y in axis:
                        continue  # A measured written triple immediately excludes at least four words.
                    law = tuple(sorted((h, x, y)))
                    if any(p in all_payers for p in combinations(law, 2)):
                        require(law not in stage, "A written knot still admits the all-equal forced sector")
                        candidates[law].add((h, slot, axis))
    semantic, paid, failed = {}, {}, {}
    for law, panels in sorted(candidates.items()):
        future = stage + (law,)
        support = []
        for h, i, axis in sorted(panels):
            after = table(future, axis)
            if len(after) != 14:
                continue
            before = table(stage, axis)
            missing = tuple(sorted(set(before) - set(after)))
            layouts = {r: (paid_stage + (names(law, shift),), shift) for r, (paid_stage, shift) in observer.layouts.items()}
            verified = observer.exact(stage, future, layouts, axis, missing, h, source[i])
            if verified["complete_literal_controls"]:
                support.append({"holder": h, "holder_birth": born[h], "slot": i, "axes": axis, "words": missing, "controls": verified})
        if not support:
            continue
        semantic[law] = support
        for p in combinations(law, 2):
            if p not in all_payers:
                continue
            seen = {}
            for role in ("physical", "omit_41", "omit_D", "omit_J", "fresh_true_41", "fresh_null_41"):
                roster, shift = observer.layouts[role]
                seen[role] = payment_row(roster, names(law, shift), names(p, shift), age + 1)
                if not seen[role]["passes"]:
                    break
            record = {"payments": seen, "panels": support, "third": next(v for v in law if v not in p)}
            if all(c["passes"] for c in seen.values()):
                paid[law, p] = record
            else:
                failed[law, p] = record
    def total(which):
        return sum((raw_mass(which, p, v["third"], width, len(all_payers), incident, newest) for (law, p), v in paid.items()), Fraction())

    return recipe | {"structural_laws": sorted(candidates), "signed": semantic, "paid": paid, "refusals": failed,
                     "actual_raw_mass": total(ARM), "uniform_raw_mass": total("uniform"), "irreversible": None}


def key(row):
    return tuple(row["knot"]), tuple(row["payer"])


def compare_one(observer, result, seen):
    want = (result["age"], result["age"] + 1, result["stage_sha256"], result["width"], result["held_pairs"], result["newest_upper"], result["held_incident"])
    keys = ("before_birth", "next_birth", "pre_stage_sha256", "width", "distinct_held_pairs", "newest_real_upper", "incident_held_pairs")
    require(want == tuple(seen[k] for k in keys) and {int(v): w for v, w in seen["postmark_holders"].items()} == result["grown"],
            "A sealed prospective menu is attached to the wrong real roster, holder age or proposal support")
    require(tuple(seen["exact_raw_mass"]) == fraction(result["actual_raw_mass"])
            and tuple(seen["uniform_counterfactual_mass"]) == fraction(result["uniform_raw_mass"]),
            "An independent exact Q mixture or uniform comparison mass differs")
    require(bool(result["irreversible"]) == bool(seen.get("permanent_zero")), "A source-dependent permanent empty menu is misclassified")
    signed_knot, paid_spellings, refused_spellings = result["signed"], result["paid"], result["refusals"]
    require(set(signed_knot) == {tuple(row["knot"]) for row in seen["pure_signed"]} and set(paid_spellings) == {key(row) for row in seen["qualified"]}
            and set(refused_spellings) == {key(row) for row in seen["paid_refusals"]}, "A complete signed, paid or refused spelling is missing or extra")
    receipt = {"before_birth": result["age"], "stage_sha256": result["stage_sha256"], "structural_laws": result["structural_laws"],
               "original_cohorts": [], "refusals": [], "paid_spellings": [],
               "actual_weight": fraction(result["actual_raw_mass"]), "uniform_weight": fraction(result["uniform_raw_mass"])}
    for law in seen["pure_signed"]:
        offered = tuple(law["knot"])
        own = {panel_key(row): row for row in signed_knot[offered]}
        require(set(own) == {panel_key(v) for v in law["panels"]}, "The pure signed knot has different tied holder/slot panels")
        for v in law["panels"]:
            receipt["original_cohorts"].append({"knot": offered, "panel": panel_key(v), "complete_sets": panel_matches(own[panel_key(v)], v)})
    for row in seen["qualified"]:
        law, payer = key(row)
        own = paid_spellings[law, payer]
        require({panel_key(v) for v in own["panels"]} == {panel_key(v) for v in row["panels"]} and own["third"] == row["third"],
                "A qualified spelling changes its direct signed cases or actual third")
        prob = raw_mass(ARM, payer, row["third"], result["width"], result["held_pairs"], result["held_incident"], result["newest_upper"])
        require(tuple(row["newest_pair_raw_mass"]) == fraction(prob), "The exact recorded mixture price of a paid spelling differs")
        details = {}
        for label, recorded in row["paid"].items():
            physical = own["payments"][label]
            require((tuple(recorded["mapped_pair"]), recorded["donor_indices"], recorded["after_sha256"]) ==
                    (physical["payer"], physical["payer_indices"], physical["after_sha256"]), "A paid option differs on its held native funding or whole stage")
            details[label] = {"payer": physical["payer"], "indices": physical["payer_indices"], "stage": physical["after_sha256"]}
        receipt["paid_spellings"].append({"knot": law, "payer": payer, "third": own["third"], "mass": fraction(prob), "paid": details})
    for row in seen["paid_refusals"]:
        law, payer = key(row)
        own = refused_spellings[law, payer]
        role, first = next((r, check) for r, check in own["payments"].items() if not check["passes"])
        require(role == row["role"] and row["third"] == own["third"], "An independent hypothetical payer refusal identifies a different first role")
        gate = row.get("gate")
        if gate:
            before, shift = observer.layouts[role]
            after = before + (names(law, shift),)
            missing = tuple(gate["missing_triple"])
            w = gate["missing_word"]
            require(digest(after) == gate["ordered_stage_sha256"] and (missing not in after or len(set(w)) > 1)
                    and read_state(after, pins(missing, w)) is None, "The recorded whole-stage refusal lacks a genuinely required missing word")
        else:
            require(not first["payer_indices"], "A refusal of an actually held payer has no whole-stage proof")
        receipt["refusals"].append({"knot": law, "payer": payer, "first_role": role, "confirmed_gate": gate})
    return receipt


def exact_old_cohorts(layouts, observer, reported):
    source_axes, signs = observer.source["axes"], observer.source["signs"]
    proven = {}
    for role, values in reported.items():
        roster, shift = layouts[role]
        absolute_axes = names(source_axes, shift)
        proof = {w: [hex(o) for o in sorted(originals(roster, pins(absolute_axes, w)))] for w in signs}
        require({w: set(z) for w, z in proof.items()} == {w: set(v) for w, v in values.items()},
                "W's exact b41 or b51 complete original input set differs")
        proven[role] = proof
    return proven


def verify_actual(before_layouts, published, own):
    require((published["birth"], published["raw_draw"], tuple(published["knot"]), tuple(published["payer"]), published["third"])
            == (own["birth"], own["raw_draw"], own["knot"], own["actual_payer"], own["third"]),
            "A published native reading is attached to a different actual payer, knot or age")
    for role, row in published["arms"].items():
        got = own["paid"][role]
        roster, _ = before_layouts[role]
        require(row["before_sha256"] == digest(roster) and tuple(row["mapped_knot"]) == got["knot"]
                and tuple(row["required_payer"]) == got["payer"] and row["passes"] == got["passes"],
                "A published real payee or exact mapped payment differs")
        if row["passes"]:
            require(row["drawn_used"] and row["gate"]["ordered_stage_sha256"] == got["after_sha256"]
                    and any(p["held_pair"] == row["required_payer"] and [e["index"] for e in p["donors"]] == got["payer_indices"] for p in row["aliases"]),
                    "An actual paid layout uses a different ordered gate or exact donor list")
    indexed = {(r["holder"], r["slot"]): r for r in own["panels"]}
    for row in published["panels"]:
        their_axes = tuple(row["axes"])
        ours = indexed.pop((row["holder"], row["slot"]))
        masks = tuple(sum(1 << int(word_order(w, ours["axes"], their_axes), 2) for w in ours[x]) for x in ("before", "after"))
        words = tuple(sorted(word_order(w, ours["axes"], their_axes) for w in ours["lost"]))
        require((ours["holder_birth"], ours["retired"], masks, words) ==
                (row["holder_birth"], row["retired_name"], (row["before_mask"], row["after_mask"]), tuple(row["words"])),
                "A birth age, holder slot or pre/post word table differs")
    require(not indexed, "A published accepted birth leaves out a genuinely later participant")


def explain_stop(observer, prior, last):
    required = observer.core["first_source_word_lost"]
    if not required:
        return None
    require(set(required) == {"omit_D"} and required["omit_D"]["birth"] == observer.age and not observer.core["first_unpaid"],
            "A supposedly terminal lower loss was caused by a different path")
    old, shift = prior["omit_D"]
    now, _ = observer.layouts["omit_D"]
    actual_knot = names(last["knot"], shift)
    axes = names(observer.source["axes"], shift)
    by_sign = {}
    for w, necessarily in zip(observer.source["signs"], ("000", "111"), strict=True):
        assignments = {f"{b:03b}": read_state(old, pins(axes, w) + pins(actual_knot, f"{b:03b}")) for b in range(8)}
        require([v for v, witness in assignments.items() if witness is not None] == [necessarily]
                and read_state(now, pins(axes, w)) is None, "The actual knot does not force the reported terminal signed loss")
        by_sign[w] = {"only_actual_written_word_before": necessarily, "prewrite_full_witness": assignments[necessarily],
                      "permitted_by_intact_stage_after_lower_omission": False,
                      "all_prior_complete_originals": [hex(o) for o in sorted(originals(old, pins(axes, w)))]}
    return {"birth": observer.age, "actual_knot": actual_knot, "actual_payer": last["actual_payer"],
            "compatible_words_before_b61": by_sign, "lower_index": observer.source["lower_index"], "lower_knot": observer.source["D"]}


def run(science, code):
    ancestry(DESIGN, code, science)
    _, events, _, observer, _, inherited = base_and_prefix()
    folder = f"artifacts/{FAMILY}"
    physical, a = at(science, f"{folder}/physical.json.gz")
    read, b = at(science, f"{folder}/readings.json.gz")
    menus, c = at(science, f"{folder}/menus.json.gz")
    summary, d = at(science, f"{folder}/summary.json")
    raw = physical["raw"][FIRST_RAW - 1:]
    require(summary["authority"] == read["authority"] == physical["authority"] and summary["authority"]["code"] == code
            and summary["authority"]["design"] == DESIGN and summary["end"] == physical["terminal_birth"]
            and summary["start"] == menus["initial_age"] == START and summary["cap"] == physical["absolute_cap"] == CAP,
            "A W artifact or authority belongs to another released trajectory")
    for label, actual in (("physical", a), ("menus", c), ("readings", b)):
        require((actual["path"], actual["sha256"]) == (summary["artifacts"][label]["path"], summary["artifacts"][label]["sha256"]),
                "The W summary does not sign the archived physical, reading or menu receipt")
    for bindings in (summary["authority"]["registered_files"], summary["authority"]["dependencies"]):
        for spec in bindings.values():
            ancestry(spec["seal"], science)
            blob = check_output(["git", "show", f"{spec['seal']}:{spec['path']}"], cwd=ROOT)
            require(sha256(blob).hexdigest() == spec["sha256"], "The scientific result changes a frozen executable or predecessor")
    source = read["source_calibration"]
    original_sets = {"b41": exact_old_cohorts(observer.source["layout"], observer, source["source_sets_at_41"]),
                     "b51": exact_old_cohorts(observer.layouts, observer, source["source_sets_at_51"])}
    known_steps = read["all_actual_results"]["steps"][:START - observer.source["birth"]]
    known = observer.__class__(observer.source)
    known_matches = []
    for issued, recorded, event in zip(known_steps, source["known_menus"], events[observer.source["birth"]:START], strict=True):
        own = compiled_menu(known)
        require(recorded["at"] == own["age"] and recorded["qualified"] == len(own["paid"])
                and tuple(recorded["exact_raw_mass"]) == fraction(own["actual_raw_mass"]) and issued["raw_draw"] == recorded["actual_raw_draw"],
                "A known archived prefix has an unverified prospective price")
        save_layout = known.layouts
        result = known.advance(event)
        verify_actual(save_layout, issued, result)
        known_matches.append({"before_birth": own["age"], "qualified": len(own["paid"]), "mass": fraction(own["actual_raw_mass"])})
    compare_one(observer, compiled_menu(observer), source["pre_raw_109_menu"])
    all_attested, all_raw = [], []
    counts, menu_mass, raw_mass_sum, raw_pos = {}, Fraction(), Fraction(), 0
    for serial, (reported, issued, event) in enumerate(zip(menus["menus"], read["all_actual_results"]["steps"][len(known_steps):],
                                                    physical["new_accepted_events"], strict=True), 1):
        before = observer.layouts
        wanted = compiled_menu(observer)
        accepted = reported["accepted"]
        require(reported["serial"] == serial and reported["before_birth"] == wanted["age"]
                and reported["next_birth"] == wanted["age"] + 1 and reported["menu_sha256"] == digest(reported["menu"]),
                "A proposed receipt is priced at another stable stage")
        all_attested.append(compare_one(observer, wanted, reported["menu"]))
        menu_mass += wanted["actual_raw_mass"]
        open_now = bool(wanted["paid"])
        option_seen = 0
        for offer in raw[raw_pos:event["raw_draw"] - FIRST_RAW + 1]:
            d_id, birth, pair, third, law, status, reason = offer
            nominated = (tuple(law), tuple(pair)) in wanted["paid"]
            require(birth == event["birth"] and (not nominated or status == "accepted"),
                    "A qualified pre-offer spelling was drawn on another stage or physically refused")
            all_raw.append({"raw_draw": d_id, "menu_serial": serial, "birth": birth, "qualified": nominated})
            raw_mass_sum += wanted["actual_raw_mass"]
            option_seen += open_now
        raw_pos = event["raw_draw"] - FIRST_RAW + 1
        observed = observer.advance(event)
        verify_actual(before, issued, observed)
        require(accepted["raw_draw"] == event["raw_draw"]
                and accepted["actual_spelling"] == [event["knot"], event["held_pair"], event["third"]]
                and accepted["in_menu"] == ((tuple(event["knot"]), tuple(event["held_pair"])) in wanted["paid"]),
                "The scored menu attaches its acceptance to an unoffered realized spelling")
        counts["offers_at_option"] = counts.get("offers_at_option", 0) + option_seen
    totals = {"stages": len(all_attested), "stages_with_options": sum(bool(row["paid_spellings"]) for row in all_attested),
              "raw_offers": len(all_raw), "offers_at_option": counts.get("offers_at_option", 0),
              "qualified_offers": sum(row["qualified"] for row in all_raw), "accepts": len(all_attested),
              "mass_over_stages": list(fraction(menu_mass)), "mass_over_raw_offers": list(fraction(raw_mass_sum))}
    require(totals == menus["totals"] == summary["exposure"] and all_raw == menus["raw_to_menu"] and raw_pos == len(raw),
            "The stable-stage Q mixture exposure or actual accepted selection differs")
    terminal = compare_one(observer, compiled_menu(observer), menus["undrawn_terminal_menu"])
    own_stop = observer.first_stop
    require(own_stop and own_stop["status"] == summary["stop"]["status"] and own_stop["birth"] == summary["stop"]["birth"]
            and summary["stop"] == menus["stop"] == physical["decision"] and own_stop["raw_draw"] == len(physical["raw"]),
            "A physically stopped tape, restored signs or native decision disagree at W's terminal stage")
    if own_stop["status"] == "irreversible":
        lost = own_stop["permanent"]["source_words_closed"]
        require(all({role: set(w["source_word"] for w in row["blocked"] if w["role"] == role) for role in lost}
                    == {r: set(words) for r, words in lost.items()} for row in summary["terminal_source_slot_witnesses"].values()),
                "One retirement slot has no independently verified permanent closure through the assigned lower")
    return {"references": {"Q41_and_51": inherited, "raw": a, "readings": b, "menus": c, "summary": d},
            "source_originals": original_sets, "known_stage_menus": known_matches, "reconstructed_new_menus": all_attested,
            "raw_bindings": all_raw, "undrawn_final_menu": terminal, "summary": totals,
            "confirmed_terminal_stage": own_stop, "decisive_knot": explain_stop(observer, before, observed), "new_physical_draws_issued": 0}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--science-seal", required=True)
    parser.add_argument("--code-seal", required=True)
    opts = parser.parse_args()
    begun = perf_counter()
    output = run(opts.science_seal, opts.code_seal)
    elapsed = perf_counter() - begun
    print(json.dumps({"receipt": remember(ROOT / "research" / f"{FAMILY.split('/')[0]}" / "independent", "menus_and_signed.json.gz", output,
                                         {"elapsed_s": elapsed}), "elapsed_s": elapsed,
                      "summary": output["summary"], "decisive_knot": output["decisive_knot"]}, separators=(",", ":")))
