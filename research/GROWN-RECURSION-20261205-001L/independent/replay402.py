"""Audit only an explicitly released prefix of the two-source conditional futures."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from resource import RLIMIT_AS, RUSAGE_SELF, getrusage, setrlimit
from subprocess import run
from time import perf_counter

from origin402 import GROUPS, J, J_SEAL, ORIGINAL_MASK, ROLES, ROOT, TICKET, bind_event, build_origin, change, erase, models, write_output
from chronology370 import names, replay
from fixtures402 import compare_menu, supports
from payment381 import audit_layout
from pilot394 import exact_fraction, spellings
from receiving402 import Reader, distinct_key
from relations370 import Project, blocked, digest, git_bytes, literal_state, mask, read_at, require, word
from replay385 import equal


FAMILY = f"{TICKET}-E001_free_marks"
ARTIFACT = f"artifacts/{TICKET}/{FAMILY}"
CAP = 47


def reference(commit, path):
    return {"path": path, "commit": commit, "sha256": sha256(git_bytes(commit, path)).hexdigest()}


def authority(design, release, progress):
    for before, after in ((J_SEAL, design), (design, release)):
        run(["git", "merge-base", "--is-ancestor", before, after], cwd=ROOT, check=True)
    file = f"experiments/{TICKET}/{FAMILY}/contract.json"
    frozen = read_at(design, file)
    require(frozen["status"] == "Frozen" and frozen["ticket"] == TICKET, "The L protocol is not the registered frozen experiment")
    for path, digest0 in frozen["input_sha256"].items():
        get_from = design if path.startswith(f"research/{TICKET}/") else frozen["input_revision"]
        require(sha256(git_bytes(get_from, path)).hexdigest() == digest0, f"One of the declared frozen inputs differs: {path}")
    release_binding = progress["reached"][0]["authority"]
    for v in (*[release_binding[k] for k in ("design", "seeds", "contract")], *release_binding["code"]):
        require(sha256(git_bytes(v["seal"], v["path"])).hexdigest() == v["sha256"], "The recorded executable or preregistration differs from its assigned seal")
        run(["git", "merge-base", "--is-ancestor", v["seal"], release], cwd=ROOT, check=True)
    for k in ("design", "contract", "seeds"):
        require(release_binding[k]["seal"] == design, "An active run changed part of the frozen configuration")
    data = read_at(design, f"research/{TICKET}/seeds.json")
    schedule = data["streams"]
    equal([(q["replicate"], q["source_group"]) for q in schedule], [(i, g) for i in range(8) for g in GROUPS], "all preordered rounds alternate the earlier and later actual sources")
    previous = read_at(J_SEAL, f"research/{J}/seeds.json")
    old = {z for item in previous["groups"] for z in (*item["lower_seeds"], item["upper_seed"])}
    new = {q["seed"] for q in schedule}
    require(len(new) == 16 and new.isdisjoint(old) and all(type(z) is int and z >= 0 for z in new), "Two conditional suffixes recycle a registered source seed")
    return schedule, release_binding


def check_issued_root(root, group, commit):
    path = f"{ARTIFACT}/sources/group-{group}.json.gz"
    source = read_at(commit, path)
    shown = source["origin"]
    expected = root["proof"]
    equal((shown["stage"], shown["base"], shown["births"], shown["events"], shown["marker"], shown["configuration"], shown["cuts"]),
          (root["stage"], root["base"], root["births"], root["events"], root["mark"], root["configuration"], root["cuts"]),
          "the entire actual lower and upper R state and its eight literal rosters")
    equal((source["birth"], shown["source_stage_sha256"], source["reference"]["stage_sha256"], source["strict_history_at_R"]["all_exact"], sorted(shown["paid"])),
          (root["mark"]["birth"], expected["reference"]["roster_sha256"], expected["reference"]["roster_sha256"], expected["all_payers_before_or_at_R_exact"], sorted(ROLES)),
          "the frozen source clock and order, comparison scope and earlier payer sensitivity")
    for role, layout in shown["paid"].items():
        a = root["arms"][role]
        n = len(names(root["stage"]))
        equal((layout["roster"], layout["private_bits"], [v + sum(d for p, d in layout["shifts"] if v >= p) for v in range(n)]),
              (a.paid, a.private_bits, a.names(range(n))), "the complete source context and reversible names of each chronological history")
    return reference(commit, path)


def local_trace(root, tape, ticket):
    original = root["stage"]
    offset = root["mark"]["birth"]
    births = tuple(map(tuple, tape["births"]))
    require(tape["seed"] == ticket["seed"] and tape["starting_accepted_position"] == 0 and tape["birth_offset"] == offset
            and tape["whole_source_stage"] == digest(original) and tape["terminal_birth"] == len(births)
            and tape["terminal_absolute_birth"] == offset + len(births) == ticket["end"]
            and tape["predecessor_rng_reused"] is False and tape["raw_sha256"] == digest(tape["raw"])
            and ticket["raw_offers"] == len(tape["raw"]) and ticket["accepted_births"] == len(births),
            "The raw trace shifts the source, uses the old RNG, or misstates either birth clock")
    states = replay(original, births, tape["raw"], tape["refusals"], tape["seed"], 0.9)
    equal((states["terminal_roster_sha256"], states["rng_state_sha256"], states["raw_draws"], states["all_refusals_verified"]),
          (tape["stage_sha256"], tape["checkpoint"]["rng_state_sha256"], tape["checkpoint"]["at_raw_draw"], len(tape["refusals"])),
          "the native randomly generated prefix after the exact fixed state")
    live = original
    for position, (law, local, absolute) in enumerate(zip(births, tape["accepted_events"], tape["absolute_accepted_events"], strict=True), 1):
        pair = bind_event(live, law, position, local)
        equal(absolute, local | {"birth": offset + position, "absolute_birth": offset + position, "birth_offset": offset, "local_birth": position},
              "the conversion from seed-local accepted birth to actual chronological age")
        require(local["raw_draw"] <= len(tape["raw"]) and tape["raw"][local["raw_draw"] - 1][:6] ==
                [local["raw_draw"], position, list(pair), local["third"], list(law), "accepted"], "An accepted birth is detached from its exact raw spelling")
        live += (law,)
    return states


def check_state(x, u, stage, axes, value):
    state = int(x, 16)
    require(state & ~mask(names(stage)) == 0 and state & ORIGINAL_MASK == int(u, 16), "A recorded complete state changes its original input or uses an absent name")
    literal_state(state, stage, axes, value)
    return state


def audit_signed_row(reader, issued, owned, before, after):
    axes, slot, signs = tuple(issued["axes"]), issued["slot"], tuple(issued["words"])
    counts, all_data = Counter(), {}
    local_role = "bare_R"
    for val in signs:
        show, independently = issued["signed"][val], owned["signed"][val]
        equal((show["source_R_word"], show["checks"]), (independently["source_R_word"], independently["checks"]), "each signed actual cut, ambiguity and exact older-holder mate")
        originals0 = models(before, axes, val)
        kept = models(after, axes, change(val, slot))
        equal((sorted(int(u, 16) for u in show["pre_originals"]), sorted(int(u, 16) for u in show["opposite_h_siblings"])),
              (sorted(originals0), sorted(originals0.keys() & kept.keys())), "separate exact sets of all 27-original inputs and siblings")
        for u, state in show["pre_originals"].items():
            check_state(state, u, before, axes, val)
            counts["complete_state_certificates"] += 1
        for u, state in show["opposite_h_siblings"].items():
            check_state(state, u, after, axes, change(val, slot))
            counts["complete_state_certificates"] += 1
        cut_cohorts, mate_set = {}, set()
        for role, archive in show["restorations"].items():
            branch = erase(after, reader.origin["cuts"][role])
            old_axis = reader.ancestors[role]
            ancestor = independently["restorations"][role]
            restored = models(branch, axes, val)
            equal((archive["exclusive"], archive["source_sign"], sorted(int(u, 16) for u in archive["originals"])),
                  (ancestor["exact"], ancestor["expected"], sorted(restored)), "signed counterfactual full originals and no-alternate-route requirement")
            cut_cohorts[role] = len(restored)
            for u, state in archive["originals"].items():
                value = check_state(state, u, branch, axes, val)
                if archive["exclusive"]:
                    require(word(value, old_axis) == archive["source_sign"], "A purported exact ancestral return has the wrong older word")
                counts["complete_state_certificates"] += 1
            if role == local_role and archive["exclusive"]:
                other = models(after, axes, change(val, axes.index(reader.g)))
                mate_set = restored.keys() & other.keys()
        equal(sorted(int(u, 16) for u in show["same_h_mates"]), sorted(mate_set), "fixed original and same-new-holder mate cohort")
        for u, row in show["same_h_mates"].items():
            check_state(row["returned_state"], u, erase(after, reader.origin["cuts"][local_role]), axes, val)
            check_state(row["intact_same_holder_reversed_source"], u, after, axes, change(val, axes.index(reader.g)))
            counts["complete_state_certificates"] += 2
        if issued["complete"]:
            lifted = issued["paid_witnesses"][val]
            # In each chronological comparison the inserted laws extend each complete
            # real state. Check both the issued witnesses and the exact lift formula.
            for side in ("restorations", "siblings"):
                for role, paid_witnesses in lifted[side].items():
                    arm = reader.arms[role].arm
                    audit_layout(arm)
                    rows = show[side][role]["originals"] if side == "restorations" else show["opposite_h_siblings"]
                    equal(sorted(paid_witnesses), sorted(rows), "the full original cohort survives in each relevant paid role")
                    for u, x in paid_witnesses.items():
                        expected = val if side == "restorations" else change(val, slot)
                        out = check_state(x, u, arm.paid, arm.names(axes), expected)
                        require(out == arm.lift(int(rows[u], 16)), "A comparison completion changes a real distinction")
                        counts["lifted_state_certificates"] += 1
            equal(sorted(lifted["fixed_h_true_and_neutral"]), sorted(show["same_h_mates"]), "every fixed-mate input is supported by true and neutral payers")
            for u, pair in lifted["fixed_h_true_and_neutral"].items():
                for flavor, name, wanted, n in (("true", "fresh_true", change(val, axes.index(reader.g)), "intact_same_holder_reversed_source"),
                                                ("neutral", "fresh_null", val, "returned_state")):
                    arm = reader.arms[name].arm
                    out = check_state(pair[flavor], u, arm.paid, arm.names(axes), wanted)
                    require(out == arm.lift(int(show["same_h_mates"][u][n], 16)), "A matched mate fails its full physical lift")
                    counts["lifted_state_certificates"] += 1
        all_data[val] = {"originals_before": len(originals0), "siblings": len(originals0.keys() & kept.keys()),
                         "cut_originals": cut_cohorts, "same_h_reversed_g_mates": len(mate_set)}
    return {"certificate_counts": counts, "two_signs": all_data}


def one_case(root, plan, rank, seal, auth):
    target = f"{ARTIFACT}/suffixes/rep-{plan['replicate']}-group-{plan['source_group']}"
    def get(filename):
        return read_at(seal, f"{target}/{filename}")
    stop, menus, readings = (get(f) for f in ("stop.json", "menus.json.gz", "readings.json.gz"))
    equal((stop["rank"], stop["replicate"], stop["source_group"], stop["seed"], stop["start"], stop["source_stage_sha256"], sorted(stop["receiving_arms"]), stop["authority"]),
          (rank, plan["replicate"], plan["source_group"], plan["seed"], root["mark"]["birth"], digest(root["stage"]), sorted(ROLES), auth),
          "the exact balanced order, RNG assignment and unchanged eight-arm trial entry")
    reader = Reader(root)
    physical = get("physical.json.gz") if stop["new_seed_used"] else None
    own_clock = local_trace(root, physical, stop) if physical else None
    accepted = physical["absolute_accepted_events"] if physical else []
    raw = physical["raw"] if physical else []
    require(len(accepted) == len(readings["steps"]) == len(menus["menus"]) and not menus["disagreements"], "Each accepted stage must have exactly one stable raw-opportunity reading")
    raw_links, acceptance, exact_reports, totals = [], [], [], Counter()
    draw_slice, recorded_mass, stage_mass = 0, Fraction(), Fraction()
    counts = Counter()
    for ordinal, (received, entry, issued) in enumerate(zip(accepted, menus["menus"], readings["steps"], strict=True), 1):
        k = tuple(received["knot"])
        before = reader.stage
        payer = bind_event(before, k, reader.age + 1, received)
        if reader.find_permanent_empty():
            raise ValueError("A locked comparison is already unavailable before a new raw offer")
        own = reader.menu()
        compare_menu(own, entry["menu"])
        require(entry["menu_sha256"] == digest(entry["menu"]) and entry["serial"] == ordinal and own["held_pairs"] == entry["distinct_held_pairs"]
                and reader.age + 1 == entry["next_birth"] and entry["pre_stage_sha256"] == digest(before), "An accepted-stage menu is not bound to its exact pre-offer state")
        possible = supports(own)
        exact_raw = Fraction(*own["raw_mass"])
        stage_mass += exact_raw
        totals.update(stages=1, stages_with_opportunity=bool(possible))
        next_draw = received["raw_draw"]
        for line in raw[draw_slice:next_draw]:
            draw, local, pair, third, item, verdict, _ = line
            hit = (tuple(item), tuple(pair), third) in possible
            require(local == ordinal and (not hit or verdict == "accepted"), "An exact menu membership was evaluated after this raw draw or not accepted physically")
            counts[verdict] += 1
            totals.update(raw_offers=1, offers_at_opportunity=bool(possible), qualified_offers=hit, qualified_accepts=hit and verdict == "accepted")
            recorded_mass += exact_raw
            raw_links.append({"raw_draw": draw, "next_birth": reader.age + 1, "menu_serial": ordinal, "qualified_choice": hit})
        draw_slice = next_draw
        found = reader.advance(k, payer, received["third"])
        equal((found["panels"], found["stage_sha256"], {r: v["passes"] for r, v in found["payments"].items()}),
              (issued["panels"], received["stage_sha256"], {r: v["passes"] for r, v in issued["arms"].items()}), "every actual holder-slot table and the exact payer chronology")
        current = (k, payer, received["third"]) in possible
        equal((current, reader.winner, received["raw_draw"]),
              (entry["accepted"]["qualified_choice"], entry["accepted"]["actual_reader_mark"], entry["accepted"]["raw_draw"]),
              "the actual accepted offer matches the prior exact signed panel")
        require(current == bool(reader.winner) and (not current or ordinal == len(accepted)), "Actual positive membership or chronological stopping differs")
        options = [(x, distinct_key(x)) for x in readings["losses"] if x["birth"] == reader.age]
        equal(sorted((key, x["complete"]) for x, key in options), sorted((distinct_key(x), x["complete"]) for x in found["exact"]), "every actual exact signed loss, including weaker outcomes")
        for shown, key in options:
            measured, = [q for q in found["exact"] if distinct_key(q) == key]
            report = audit_signed_row(reader, shown, measured, before, reader.stage)
            exact_reports.append({"birth": reader.age, "axes": key[2], "words": key[3], "complete": shown["complete"], **report})
        acceptance.append({"birth": reader.age, "raw_offer": next_draw, "payer": payer, "law": k,
                           "eligible_signed_spellings": len(possible), "raw_mass": own["raw_mass"],
                           "menu_identities_sha256": digest(sorted(possible)), "complete_qualified": current})
    require(draw_slice == len(raw) and reader.age == stop["end"] and readings["stage_sha256"] == digest(reader.stage), "An issued suffix omits raw events or scored stages")
    expected = dict(totals) | {"sum_exact_raw_mass_across_stages": exact_fraction(stage_mass), "sum_exact_raw_mass_across_draws": exact_fraction(recorded_mass)}
    equal((expected, raw_links, reader.winner), (stop["opportunity"], menus["raw_to_menu"], readings["decision"]), "exact stable-stage and raw-offer weighted denominators")
    equal(expected, menus["totals"], "the sealed raw-linked opportunity calculation")
    if physical:
        equal((menus["window_start_birth"], menus["terminal_absolute_birth"], menus["raw_sha256"]),
              (reader.initial_age, reader.age, physical["raw_sha256"]), "the exposure only includes observed raw draws on observed stages")
        equal(physical["decision"], stop["decision"], "the seed-local generator and registered observer stop simultaneously")
    permanent = reader.find_permanent_empty()
    closing = menus["absorbing_screen_without_draw"]
    if stop["status"] == "permanent_loss":
        require(permanent and closing and not reader.winner and stop["decision"]["birth"] == reader.age and len(accepted) < CAP,
                "The proposed early stop is neither genuinely permanent nor inside its finite cap")
        compare_menu(reader.menu(), closing["menu"])
        require(closing["next_birth"] == reader.age + 1 and closing["menu_sha256"] == digest(closing["menu"])
                and not any(q["next_birth"] == closing["next_birth"] for q in raw_links), "An undrawn permanently empty state was included in exposure")
    elif stop["status"] == "accepted_cap":
        require(len(accepted) == CAP and closing is None and reader.winner is None and stop["decision"] is None, "The registered cap is off by one")
    else:
        require(stop["status"] == "provisional_primary" and reader.winner is not None and closing is None, "An unverified outcome is treated as a receiving mark")
        equal(reader.winner, stop["decision"], "the first full registered primary")
        strict = get("winner-funding-sensitivity.json")
        require(strict["accepted_registered_J_predicate"] and strict["retained_post_R_exact"]
                and strict["strict_full_history_on_same_frozen_comparisons"] == root["proof"]["all_payers_before_or_at_R_exact"],
                "Reported use tears free of its historical earlier alias sensitivity")
        receipt = next(d for d in readings["losses"] if d["complete"] and distinct_key(d) == distinct_key(reader.winner))
        for role, v in strict["additional_older_semantic_sensitivity"].items():
            cut = erase(reader.stage, reader.origin["cuts"][role])
            axes = tuple(receipt["axes"])
            with Project(cut) as p, Project(cut, blocked(reader.r, reader.r_signs)) as q:
                ret, bypass = ([value for value in receipt["words"] if board.obtain(axes, value) is not None] for board in (p, q))
            equal((ret, bypass), (v["restored"], v["restored_with_R_reimposed"]), "the separate older omit-M signed sensitivity on the same actual use")
    return {"rank": rank, "plan": plan, "start": reader.initial_age, "end": reader.age, "result": stop["status"], "winner": reader.winner,
            "rng_replay": own_clock, "real_raw_births": counts, "opportunity": expected, "chronological_first_failures": permanent,
            "terminal_without_following_raw": closing is not None, "exact_actual_losses": exact_reports, "lookup_per_stage": acceptance,
            "issued_stop": reference(seal, f"{target}/stop.json")}


def sum_opportunity(rows):
    counts = Counter()
    stages, raw = Fraction(), Fraction()
    for row in rows:
        x = row["opportunity"]
        counts.update({k: v for k, v in x.items() if type(v) is int})
        stages += Fraction(*x["sum_exact_raw_mass_across_stages"])
        raw += Fraction(*x["sum_exact_raw_mass_across_draws"])
    return {**counts, "sum_exact_raw_mass_across_stages": exact_fraction(stages), "sum_exact_raw_mass_across_draws": exact_fraction(raw)}


if __name__ == "__main__":
    opt = argparse.ArgumentParser(description=__doc__)
    opt.add_argument("--design", required=True)
    opt.add_argument("--seal", required=True)
    opt.add_argument("--through-rank", type=int, required=True, help="Last independently authorized zero-based rank")
    arg = opt.parse_args()
    setrlimit(RLIMIT_AS, (3 << 30, 3 << 30))
    started = perf_counter()
    progress = read_at(arg.seal, f"{ARTIFACT}/progress.json")
    schedule, auth = authority(arg.design, arg.seal, progress)
    require(0 <= arg.through_rank < len(schedule), "Only the exact released ordered prefix may be audited")
    require(progress["count_opened"] == len(progress["reached"]) == arg.through_rank + 1 and progress["count_registered"] == len(schedule),
            "A released progress file contains a different prefix from the authorized ordered range")
    equal(progress["unopened"], [{"replicate": x["replicate"], "source_group": x["source_group"]} for x in schedule[arg.through_rank + 1:]],
          "no unissued seeds were opened or treated as failures")
    roots = {g: build_origin(g) for g in GROUPS}
    root_refs = {g: check_issued_root(roots[g], g, arg.seal) for g in GROUPS}
    out = []
    for serial, row in enumerate(schedule[:arg.through_rank + 1]):
        checked = one_case(roots[row["source_group"]], row, serial, arg.seal, auth)
        out.append(checked)
        require(not checked["winner"] or serial == arg.through_rank, "A later trial opened after the first independently verified signed use")
        print(serial, checked["result"], checked["end"], checked["opportunity"]["raw_offers"], flush=True)
    aggregate = sum_opportunity(out)
    by_group = {g: sum_opportunity([r for r in out if r["plan"]["source_group"] == g]) for g in GROUPS}
    equal(aggregate, {k: progress["totals"].get(k, 0) for k in aggregate}, "the complete aggregate of raw offer and accepted-stage exposure")
    for g, r in by_group.items():
        equal(r, {k: progress["by_source_group"][str(g)].get(k, 0) for k in r}, "each source's separate conditional exposure")
    result = {"design": arg.design, "scientific_seal": arg.seal, "J_source": J_SEAL, "source_refs": root_refs,
              "reached": len(out), "registered": len(schedule), "raw_conditional_opportunity": aggregate, "by_source": by_group,
              "rows": out, "physical_new_histories_proposed_by_referee": 0,
              "seconds": round(perf_counter() - started, 3), "max_KiB": getrusage(RUSAGE_SELF).ru_maxrss}
    proof_name = f"released-through-{arg.through_rank:02d}.json.gz"
    print(proof_name, write_output(proof_name, result, zipped=True))
    print(aggregate, by_group)
