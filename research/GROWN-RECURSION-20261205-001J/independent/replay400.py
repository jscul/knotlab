"""Authenticate the chronology and reproduce the pre-offer opportunities from sealed J files."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
import gzip
import json
from subprocess import check_output
from time import perf_counter

from inputs400 import ARTIFACT, GROUPS, HERE, ROOT, check_tape, digest, equal, require, sealed, save, seed_bank
from menu400 import pane, spelling
from source381 import first_M
from study400 import ReceivingReplay, SourceReplay


def phases_in(commit, group):
    location = f"{ARTIFACT}/streams/group-{group}"
    paths = check_output(["git", "ls-tree", "-r", "--name-only", commit, "--", location], cwd=ROOT).decode().splitlines()
    return {p.rsplit("/", 1)[1] for p in paths}


def signed_options(menu, label):
    return sorted((tuple(row["knot"]), pane(p)) for row in menu[label] for p in row["panels"])


def qualified_options(menu, phase):
    each = {}
    for row in menu["qualified"]:
        k = spelling(row)
        require(k not in each and row["panels"], "The same raw spelling is duplicated or has no complete reading")
        if phase == "R":
            each[k] = tuple(sorted((pane(p), p["holder_birth"], None if p["D_route"] is None else tuple(p["D_route"]),
                                   tuple(p["anchors"]), p["anchor_rank"]) for p in row["panels"]))
        else:
            each[k] = tuple(sorted((pane(p), p["holder_birth"]) for p in row["panels"]))
        require(pane(row) == pane(min(row["panels"], key=pane)) if "holder" in row else True,
                "One raw spelling uses a reading other than its registered first tie")
    return each


def no_exact_word_loss_with_fresh_third(row, width):
    require(row["third"] >= 0 and len(set(row["knot"])) == 3 and row["third"] < width,
            "A fresh third was counted as capable of removing an existing target word")


def close_comparison(claim, confirmed):
    if claim is None:
        return
    require(confirmed, "A producer-declared permanent zero has no independent cause")
    if "already_unpaid" in claim:
        equal(sorted(claim["already_unpaid"]), sorted(confirmed["past_unpayable_roles"]), "the permanent receiving payment failure")
    if claim.get("closed_signed_Q_roles") is True or claim.get("one_or_more_signed_source_words_closed"):
        require(confirmed.get("closed_literal_signs"), "A closed-sign declaration lacks a holder-independent lost sign")
    if isinstance(claim.get("closed_signed_Q_roles"), list):
        require(set(claim["closed_signed_Q_roles"]) <= {role for role, _ in confirmed.get("closed_literal_signs", ())},
                "A declared omitted original sign remains possible")


def check_menu(entry, own, phase, age, serial):
    recorded = entry["menu"]
    require(entry["menu_sha256"] == digest(recorded), "A saved pre-offer menu changed after its binding")
    if "menu_sha256" in recorded:
        require(recorded["menu_sha256"] == digest({k: v for k, v in recorded.items() if k != "menu_sha256"}),
                "The formation reader's nested menu authentication changed")
    for mapping in (entry, recorded):
        require(mapping["phase"] == phase and mapping["next_birth"] == age and mapping["pre_stage_sha256"] == own["stage_sha256"]
                and mapping["distinct_held_pairs"] == own["held"], f"A {phase} menu is not on the actual stage before {age}")
    require(entry["serial"] == serial and entry["present_names"] == recorded["width"] == own["width"] and recorded["before_birth"] == age - 1,
            "A stable-stage menu serial, width or proposer denominator differs")
    holders = recorded["postmark_holders"]
    holder_list = sorted(map(int, holders))
    equal(holder_list, sorted(own["born"]), f"{phase} postmark holders through {age-1}")
    if isinstance(holders, dict):
        equal({int(k): v for k, v in holders.items()}, own["born"], f"{phase} holder birth ages")
    close_comparison(recorded.get("permanent_zero"), own["certified_empty"])
    raw = signed_options(own, "raw")
    other_raw = signed_options(recorded, "pure_signed")
    require(other_raw == raw, f"{phase} literal menu before {age} has differing holder/slot/word tests: independent-only {set(raw)-set(other_raw)}, production-only {set(other_raw)-set(raw)}")
    qualified = qualified_options(own, phase)
    other_qualified = qualified_options(recorded, phase)
    require(other_qualified == qualified, f"{phase} paid menu before {age} differs: independent-only {qualified.keys()-other_qualified.keys()}, production-only {other_qualified.keys()-qualified.keys()}")
    excluded = "refused_signed_spellings" if phase == "R" else "paid_refusals"
    equal(sorted(spelling(x) for x in recorded[excluded]), sorted(spelling(x) for x in own["refused"]),
          f"{phase} funded-versus-refused signed spellings before {age}")
    equal(recorded["exact_raw_mass"], own["raw_mass"], f"exact raw opportunity weight before {age}")
    require(recorded["qualified_spellings"] == len(qualified), "A menu counts panels instead of nominated pair-third spellings")
    for row in own["qualified"]:
        no_exact_word_loss_with_fresh_third(row, own["width"])
    return qualified


def meter(report, before, terminal, tape, rows):
    stages, offers = Counter(), Counter()
    raw_mass, stage_mass = Fraction(), Fraction()
    for age, row in rows.items():
        require(before < age <= terminal, "A reached menu is outside the registered physical window")
        stage_mass += Fraction(*row["raw_mass"])
        stages.update(stages=1, stages_with_opportunity=bool(row["choices"]))
    links = []
    for draw, age, payer, third, knot, status, _ in tape["raw"]:
        if age <= before:
            continue
        row = rows[age]
        on_menu = (tuple(knot), tuple(payer), third) in row["choices"]
        require(not on_menu or status == "accepted", "A fully paid menu offer was refused by the physical stage")
        raw_mass += Fraction(*row["raw_mass"])
        links.append({"raw_draw": draw, "next_birth": age, "menu_serial": age - before, "qualified_choice": on_menu})
        offers.update(raw_offers=1, offers_at_opportunity=bool(row["choices"]), qualified_offers=on_menu,
                      qualified_accepts=on_menu and status == "accepted")
    require(report["raw_sha256"] == tape["raw_sha256"] and not report["disagreements"], "Raw linkage has discrepancies or uses another tape")
    equal(report["raw_to_menu"], links, "the checkpoint shared by every actual draw, repeat and refusal")
    total = dict(stages) | dict(offers) | {"sum_exact_raw_mass_across_stages": [stage_mass.numerator, stage_mass.denominator],
                                          "sum_exact_raw_mass_across_draws": [raw_mass.numerator, raw_mass.denominator]}
    equal(report["totals"], total, "actual path's cumulative opportunity and selections")
    return total


def chronology(reader, tape, report):
    phase, start, end = tape["phase"], tape["phase_start_birth"], tape["terminal_birth"]
    menus = report["menus"]
    require(report["phase"] == phase and len(menus) == end - start and reader.age == start,
            "A before-offer menu is absent, imputed outside a mark, or continued after stopping")
    rows = {}
    for serial, (entry, event) in enumerate(zip(menus, tape["new_accepted_events"], strict=True), 1):
        age = start + serial
        own = reader.menu()
        choices = check_menu(entry, own, phase, age, serial)
        actual = tuple(event["knot"]), tuple(event["held_pair"]), event["third"]
        law, payer, third = actual
        mark, confirmed = reader.advance(law, payer, third)
        matches = actual in choices
        equal(mark, entry["accepted"]["actual_reader_mark"], f"the direct earliest paid {phase} at {age}")
        equal({"raw_draw": event["raw_draw"], "knot": law, "payer": payer, "third": third,
               "qualified_choice": matches, "actual_reader_mark": mark}, entry["accepted"], f"{phase} actual selection at {age}")
        require(matches == bool(mark), "Independent signed read and complete menu differ on the realized physical spelling")
        if matches:
            equal(tuple(pane(row) for row in confirmed), [x[0] for x in choices[actual]], f"all qualifying readings tied on {age}")
            require(age == end, "This sealed history continued after its own first paid mark")
        rows[age] = {"raw_mass": own["raw_mass"], "choices": choices, "certificate": own, "raw_draw": event["raw_draw"],
                     "actual": actual, "mark": mark}
    equal(reader.mark, tape["decision"], f"{phase} physical terminal decision")
    return meter(report, start, end, tape, rows), rows


def origin(source, reported, tape):
    stage, mark = source["stage"], source["mark"]
    cfg = reported["configuration"]
    equal(stage, reported["stage"], "R's real receiving roster in original order")
    equal(mark, reported["marker"], "R's receiving mark")
    equal(tape["births"], reported["births"], "R's accepted chronology retained by receiving")
    equal(tape["accepted_events"], reported["events"], "R's actual paid offer history retained by receiving")
    equal(source["cuts"], reported["cuts"], "all receiving omission indices")
    require(reported["source_stage_sha256"] == digest(stage) and reported["source"] == cfg and reported["paid_layouts"] == reported["paid"],
            "A receiving layout or real stage has divergent aliases")
    equal(cfg["R"], mark["axes"], "the enrolled new reading")
    equal(cfg["R_words"], mark["words"], "the enrolled complementary old words")
    equal(cfg["Q"], source["Q"], "the enrolled original source axes")
    equal(cfg["Q_words"], source["Q_words"], "the enrolled original source words")
    equal(cfg["frozen_D_route"]["requested_pair"], source["D_route"], "R's frozen first demanded pair")
    equal(cfg["frozen_D_route"]["trigger_birth"], (source["first_D_request"] or {}).get("birth"), "R's frozen first demand birth")
    require(cfg["g"] == mark["holder"] and cfg["replaced_slot"] == mark["slot"]
            and set(reported["primary_paid"]) == set(source["arms"]) == set(reported["paid"]),
            "A first higher source changes its holder, original slot or required comparison set")
    for role, comparison in source["arms"].items():
        arm = comparison.arm
        actual = {"roster": arm.paid, "shifts": ((arm.pivot, arm.offset),) if arm.offset else (), "private_bits": arm.private_bits}
        equal(actual, reported["paid"][role], f"the exact paid roster and constructive private lift of {role}")
    prep = reported["matched_local"]
    for k, v in (("rank", "rank"), ("anchors", "anchors"), ("private_names", "private_names"),
                 ("true_knot", "true_knot"), ("null_knot", "null_knot"), ("drawn_third", "drawn_third")):
        equal(prep[k], source["preparation"][v], f"the smallest matching local preparation's {k}")
    return {k: v for k, v in source.items() if k not in ("arms", "stage")}


def source_readings(source, issued):
    equal(issued["M"], source.M, "source M in the marked reader")
    equal(issued["R"], source.mark, "source R in the marked reader")
    require(issued["birth"] == source.age and issued["stage_sha256"] == digest(source.stage)
            and not issued["historical_actual_only"], "The prospective source reader does not identify its final physical stage")
    actual = issued["actual"]
    require(len(actual) == len(source.steps), "The marked source has missing directly scored actual births")
    for step, independent in zip(actual, source.steps, strict=True):
        age = step["birth"]
        for key in ("birth", "knot", "payer", "exact"):
            equal(step[key], independent[key], f"direct source read {key} at {age}")
    claimed = issued["ancestral"]["first_D_request"]
    found = source.ancestry.request
    require(bool(claimed) == bool(found), "Only the actual first previously unsupported D payer can select a shadow comparison")
    if found:
        equal((claimed["birth"], claimed["payer"], claimed["knot"]), (found["birth"], found["pair"], found["law"]),
              "actual first lower payment request")
        equal(claimed["both_shadows_paid_actual"], bool(found["selected_first_write"]) and all(x["drew_actual"] for x in found["selected_first_write"].values()),
              "both selected shadows at the first request paid the actual spelling")


def receiving_readings(reader, issued):
    equal(issued["decision"], reader.mark, "first receiving decision in its direct signed record")
    require(issued["end"] == reader.age and issued["stage_sha256"] == digest(reader.stage)
            and len(issued["steps"]) == len(reader.steps), "The receiving evidence skips accepted writes")
    for shown, own in zip(issued["steps"], reader.steps, strict=True):
        age = own["birth"]
        equal((shown["birth"], shown["knot"], shown["payer"]), (age, own["knot"], own["payer"]), "actual receiving offer")
        equal({k: value["passes"] for k, value in shown["arms"].items()}, own["passed"], f"all exact payer verdicts at {age}")
    equal({k: f["birth"] for k, f in issued["first_failures"].items() if f},
          reader.steps[-1]["first_failures"], "first exact-payer obstruction in each receiving history")
    direct = sorted((p["birth"], pane(p), p["complete"]) for p in issued["losses"])
    own = sorted((step["birth"], pane(p), p["qualifies_literally"] and all(step["passed"].values()))
                 for step in reader.steps for p in step["independent_complete_signed_panels"])
    equal(direct, own, "the exact receiving signs, including pure losses when a paid history is closed")


def run_group(group, donor_seal, upper_seal, *, source_only=False, resume_source=False, complete_controls=False):
    path = f"{ARTIFACT}/streams/group-{group}"
    donor, lower_ref = sealed(donor_seal, f"{ARTIFACT}/donors/group-{group}.json")
    authority = donor["authority"]
    schedule, seed_ref = seed_bank(authority["design"])
    require(authority["group"] == group and authority["seeds"] == schedule[group]
            and authority["seed_reference"]["sha256"] == seed_ref["sha256"], "The upper stage reads a different prospectively enrolled donor")
    names, refs = phases_in(upper_seal, group), {}
    base = tuple(map(tuple, donor["base"])) if donor["base"] is not None else None
    previous = None
    if resume_source:
        p = HERE / f"group-{group}-source.json.gz"
        previous = json.loads(gzip.decompress(p.read_bytes()))["evidence"]
        require(previous["group"] == group and previous["stop"] == "R_only_pending_release" and previous["lower"] == lower_ref,
                "A receiving replay must resume its independently verified immutable source")

    def read(name):
        require(name in names, f"The explicitly released group lacks {name}")
        data, refs[name] = sealed(upper_seal, f"{path}/{name}")
        return data

    def tape(phase, earlier=None):
        data = read(phase + ".json")
        births, payers, replay = check_tape(base, data, group, phase, schedule[group]["upper_seed"], donor, earlier)
        return data, births, payers, replay

    group_record = {"group": group, "lower": lower_ref, "upper": refs}
    if base is None:
        stop = read("stop.json")
        require(names == {"stop.json"} and stop["stop"] == "spent_lower_group" and stop["winner"] is None
                and stop["draws"] == 0, "A spent group generated a physical upper tape")
        return group_record | {"stop": stop["stop"], "terminal_birth": 0, "menus": {}, "raw": 0}

    formed, births, payers, initial = tape("M")
    marks, all_menus, total, origin_proof, receiving_proof, ancestry = {}, {}, {}, None, None, None
    physical = {"M": initial}
    terminal, reason = formed, "no_M_at_cap"
    if formed["decision"]:
        source = SourceReplay(base, births, payers, complete_controls=complete_controls or resume_source)
        equal(source.M, formed["decision"], "earliest structurally and chronologically paid M")
        marks["M"], independent_m = source.M, source.M_proof
        r, _, _, raw = tape("R", formed)
        physical["R"] = raw
        terminal, reason = r, "no_drawn_R_at_cap"
        r_menu = read("R-menus.json.gz")
        if previous:
            require(all(refs[name]["sha256"] == previous["upper"][name]["sha256"] for name in ("M.json", "R.json", "R-menus.json.gz")),
                    "The final released tape changes an independently verified R prefix")
            total["R"], all_menus["R"] = previous["menu_totals"]["R"], previous["menus"]["R"]
            for event, checked in zip(r["new_accepted_events"], all_menus["R"].values(), strict=True):
                latter, _ = source.advance(tuple(event["knot"]), tuple(event["held_pair"]), event["third"])
                equal(latter, checked["mark"], "a resumed checked source's underlying chronology")
            equal(source.mark, previous["marks"]["R"], "the resumed independently checked source R")
        else:
            total["R"], all_menus["R"] = chronology(source, r, r_menu)
        ancestry = source.steps
        if source.mark:
            marks["R"] = source.mark
            origin_proof = origin(source.source, read("receiving-source.json.gz"), r)
            if previous:
                require(previous["upper"]["receiving-source.json.gz"]["sha256"] == refs["receiving-source.json.gz"]["sha256"],
                        "The receiving source layout differs from the verified source certificate")
            if source_only:
                reason = "R_only_pending_release"
            else:
                receiver = ReceivingReplay(source.source)
                u, _, _, raw = tape("use", r)
                physical["use"] = raw
                terminal = u
                total["use"], all_menus["use"] = chronology(receiver, u, read("use-menus.json.gz"))
                reason = "provisional_complete_use" if receiver.mark else "no_drawn_use_at_cap"
                receiving_readings(receiver, read("use-readings.json.gz"))
                receiving_proof = {"steps": receiver.steps, "winner": receiver.mark,
                                   "exact_payer_sensitivity": source.sensitivity() if receiver.mark else None}
                if receiver.mark or resume_source:
                    receiving_proof["complete_original_paid_controls"] = receiver.complete_original_paid_controls
        if "source-readings.json.gz" in names and not source_only:
            source_readings(source, read("source-readings.json.gz"))
    else:
        candidate, _, independent_m = first_M(base, births, payers)
        require(candidate is None, "The M cap hid a funded earlier all-original source")

    if not source_only:
        stop = read("stop.json")
        require(stop["authority"] == authority and stop["lower_donor_seal"] == donor_seal and stop["donor_sha256"] == digest(donor)
                and stop["stage_sha256"] == terminal["stage_sha256"] and stop["draws"] == len(terminal["raw"])
                and stop["end"] == terminal["terminal_birth"] and stop["stop"] == reason and names == refs.keys()
                and (stop["winner"] is not None) == (reason == "provisional_complete_use"),
                "The independent stop, registered chronological caps, or group coverage differ")
        equal(stop["marks"], marks, "all chronologically registered stops")
        equal(stop["winner"], receiving_proof["winner"] if receiving_proof else None, "final selected use")
        equal(stop["menu_totals"], total, "both path-specific menu exposures")

    for rows in all_menus.values():
        for row in rows.values():
            # The per-spelling rows retain the full evidence, while tuple keys are for in-memory lookup only.
            row.pop("choices", None)
    return group_record | {"stop": reason, "terminal_birth": terminal["terminal_birth"], "raw": len(terminal["raw"]),
                           "physical": physical, "marks": marks, "M_selection": independent_m, "menu_totals": total,
                           "menus": all_menus, "ancestral_births": ancestry, "received": origin_proof, "use": receiving_proof}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--lower-seal", required=True)
    cli.add_argument("--upper-seal", required=True)
    cli.add_argument("--group", type=int, choices=GROUPS, required=True)
    form = cli.add_mutually_exclusive_group()
    form.add_argument("--source-only", action="store_true")
    form.add_argument("--resume-source", action="store_true")
    cli.add_argument("--complete-controls", action="store_true")
    task = cli.parse_args()
    start = perf_counter()
    result = run_group(task.group, task.lower_seal, task.upper_seal, source_only=task.source_only,
                       resume_source=task.resume_source, complete_controls=task.complete_controls)
    elapsed = perf_counter() - start
    tag = "-source" if task.source_only else ""
    written = save(f"group-{task.group}{tag}.json.gz", result, {"elapsed_s": elapsed})
    print(json.dumps({"group": task.group, "stop": result["stop"], "end": result["terminal_birth"],
                      "raw": result["raw"], "controls": result.get("received", {}).get("mark") if result.get("received") else None,
                      "menu_totals": result.get("menu_totals", {}), "timing_s": elapsed, "receipt": written}), flush=True)


if __name__ == "__main__":
    main()
