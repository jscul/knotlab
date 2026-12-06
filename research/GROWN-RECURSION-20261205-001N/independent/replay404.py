"""Replay a released strict-N prefix from the sole exact historical R49 source."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from resource import RLIMIT_AS, RUSAGE_SELF, getrusage, setrlimit
from subprocess import run
from time import perf_counter

from source404 import GROUP, L_SCIENCE, ROOT, TICKET, save, source
from fixtures402 import compare_menu, supports
from origin402 import ROLES, bind_event, erase
from pilot394 import exact_fraction, spellings
from receiving402 import Reader, distinct_key
from relations370 import Project, blocked, digest, git_bytes, read_at, require
from replay385 import equal
from replay402 import audit_signed_row, local_trace, sum_opportunity


FAMILY = f"{TICKET}-E001_strict"
ARTIFACT = f"artifacts/{TICKET}/{FAMILY}"
CAP = 47


def authenticate(design, release, summary, known_source):
    for first, later in ((L_SCIENCE, design), (design, release)):
        run(["git", "merge-base", "--is-ancestor", first, later], cwd=ROOT, check=True)
    frozen = read_at(design, f"experiments/{TICKET}/{FAMILY}/contract.json")
    require(frozen["status"] == "Frozen" and frozen["ticket"] == TICKET, "The registered strict N protocol is not frozen")
    for path, expected in frozen["input_sha256"].items():
        revision = design if path == frozen["preregistration"] else frozen["input_revision"]
        require(sha256(git_bytes(revision, path)).hexdigest() == expected, f"Frozen strict input differs from its declared digest: {path}")
    binding = read_at(release, f"{ARTIFACT}/binding.json")
    require(digest(binding) == summary["authority_sha256"], "The reported N summary uses different precursor rosters or authority")
    reg = binding["registration"]
    for r in (reg["design"], reg["contract"], reg["source"], *reg["old_sampler_and_reader_adapter"],
              *[binding["inherited_frame"][k] for k in ("original_seed_register", "original_stop")]):
        run(["git", "merge-base", "--is-ancestor", r["seal"], release], cwd=ROOT, check=True)
        require(sha256(git_bytes(r["seal"], r["path"])).hexdigest() == r["sha256"], "One executable or supplied-history authority changed")
    s = binding["source"]
    equal((s["birth"], s["source_stage_sha256"], s["R"], s["R_words"], s["historical_alternates"], s["strict_through_R"]["all_exact"], binding["schedule"]),
          (known_source["mark"]["birth"], known_source["source_stage"], known_source["mark"]["axes"], known_source["mark"]["words"], [], True,
           known_source["unused_preassigned_plan"]), "the exact source, historical actual pairs and seven unused fixed seeds")
    equal({k: v["retained_actual_writes"] for k, v in s["strict_through_R"]["selected_roles"].items()},
          {k: v["with_exact_payer"] for k, v in known_source["exact_arms_through_R"].items()}, "separately proved historical payer counts per roster")
    old = s["sealed_L_source"]
    frozen_l = read_at(old["seal"], old["path"], old["sha256"])
    require(s["real_and_paid_rosters_sha256"] == digest(frozen_l["origin"]), "N reconstructs a different whole paid source than the sealed eligible L source")
    return binding


def chronology_vote(reader, role, row, knot, payer, birth):
    # The caller is still on the stage before this write.
    old = reader.arms[role].arm
    mapped, mapped_law = old.names(payer), old.names(knot)
    existing = spellings(old.paid)
    alias = [p for p in sorted(existing) if set(p) < set(mapped_law)]
    equal((row["birth"], row["mapped_drawn"], row["required_payer"], row["mapped_knot"], row["before_sha256"], row["drawn"], row["drawn_held"],
           sorted(tuple(q["held_pair"]) for q in row["aliases"])),
          (birth, mapped, mapped, mapped_law, digest(old.paid), payer, mapped in existing, alias),
          "the exact paid pair, full prior roster and alternate pair availability before each actual birth")
    if row["passes"]:
        require(row["drawn_used"] and row["gate"]["passes"] and row["gate"]["ordered_stage_sha256"] == digest(old.paid + (mapped_law,)),
                "An issued chronological success uses an alternate or checks a different whole stage")
    else:
        require(not row["drawn_used"], "A failed comparison claims the actual payer was used")
        if not row["drawn_held"]:
            require(row["reason"] == "actual_payer_unavailable", "A missing paying pair has a false reason")
        else:
            g = row["gate"]
            require(not g["passes"] and g["ordered_stage_sha256"] == digest(old.paid + (mapped_law,)), "The refused whole-stage gate uses another roster")
            tri, val = tuple(g["missing_triple"]), g["missing_word"]
            with Project(old.paid + (mapped_law,)) as q:
                require(q.obtain(tri, val) is None and (tri not in old.paid + (mapped_law,) or len(set(val)) == 2),
                        "An issued refusal does not show a truly required missing word")
    return alias


def trial(root, prior, plan, release):
    rep = plan["replicate"]
    prefix = f"{ARTIFACT}/suffixes/rep-{rep}"
    def get(item):
        return read_at(release, f"{prefix}/{item}")
    stop, tape, menus, readings, strict = (get(f) for f in ("stop.json", "physical.json.gz", "menus.json.gz", "readings.json.gz", "strict.json"))
    equal((stop["replicate"], stop["source_group"], stop["original_L_schedule_rank"], stop["seed"], stop["source_stage_sha256"]),
          (rep, GROUP, 2 * rep + 1, plan["seed"], prior["source_stage"]), "the original ordering and untouched strict source for this entropy stream")
    clock = local_trace(root, tape, stop)
    reader = Reader(root)
    accepts = tape["absolute_accepted_events"]
    require(len(accepts) == len(menus["menus"]) == len(readings["steps"]) and not menus["disagreements"]
            and tape["raw_sha256"] == menus["raw_sha256"] == stop["physical_raw_sha256"]
            and strict["historical_strict_on_all_eight"] and stop["start"] == reader.age == 49,
            "The observed menus, reads and actual strict clock do not have identical accepted coverage")
    equal(strict["through_R_counts"], {k: r["with_exact_payer"] for k, r in prior["exact_arms_through_R"].items()},
          "each trial separately inherits precisely the certified 388 real payers")
    mass, stage_mass = Fraction(), Fraction()
    raw_links, history, signed, failures = [], [], [], {}
    totals, exact_pay = Counter(), Counter()
    last_raw = 0
    for local, (event, looked, issued) in enumerate(zip(accepts, menus["menus"], readings["steps"], strict=True), 1):
        before = reader.stage
        law, age = tuple(event["knot"]), event["birth"]
        pair = bind_event(before, law, age, event)
        own_menu = reader.menu()
        require(own_menu["permanent"] is None and age == reader.age + 1 == looked["next_birth"] and looked["menu_sha256"] == digest(looked["menu"])
                and looked["serial"] == local and looked["pre_stage_sha256"] == digest(before), "A new raw attempt follows a permanent stop or a different pre-state")
        compare_menu(own_menu, looked["menu"])
        options = supports(own_menu)
        totals.update(stages=1, stages_with_opportunity=bool(options))
        w = Fraction(*own_menu["raw_mass"])
        stage_mass += w
        through = event["raw_draw"]
        for r, attempt, p, third, k, verdict, _ in tape["raw"][last_raw:through]:
            selected = (tuple(k), tuple(p), third) in options
            require(attempt == local and (not selected or verdict == "accepted"), "A fully paid spelling is refused, repeated or matched on the wrong stage")
            raw_links.append({"raw_draw": r, "next_birth": age, "menu_serial": local, "qualified_choice": selected})
            totals.update(raw_offers=1, offers_at_opportunity=bool(options), qualified_offers=selected, qualified_accepts=selected and verdict == "accepted")
            mass += w
        last_raw = through
        for k, row in issued["arms"].items():
            roles = chronology_vote(reader, k, row, law, pair, age)
            if row["passes"]:
                exact_pay[k] += 1
            else:
                require(k not in failures and local == len(accepts), "Later births occurred after an irreversible payer failure")
                failures[k] = {"birth": age, "actually_required_payer": pair, "knot": law, "mapped_other_payers": [p for p in roles if p != tuple(row["mapped_drawn"])],
                               "reason": row["reason"]}
        result = reader.advance(law, pair, event["third"])
        equal((result["panels"], result["stage_sha256"], {k: v["passes"] for k, v in result["payments"].items()}),
              (issued["panels"], event["stage_sha256"], {k: v["passes"] for k, v in issued["arms"].items()}), "all actual holder-slot relations and chronological payment verdicts")
        matches = (law, pair, event["third"]) in options
        equal((matches, reader.winner, through), (looked["accepted"]["qualified_choice"], looked["accepted"]["actual_reader_mark"], looked["accepted"]["raw_draw"]),
              "the actual raw draw's exact eligibility before selection")
        require(bool(reader.winner) == matches and (not matches or local == len(accepts)), "A branch fails strict stop at its first actual signed use")
        expected = {distinct_key(x): x for x in readings["losses"] if x["birth"] == age}
        equal(sorted(expected), sorted(distinct_key(x) for x in result["exact"]), "every actual fully free-to-14 reading, including nonwinning outcomes")
        for r in result["exact"]:
            x = expected[distinct_key(r)]
            equal(r["complete"], x["complete"], "the exact signed and payable outcome on this read")
            signed.append({"birth": age, "axes": x["axes"], "words": x["words"], "complete": x["complete"],
                           "signed_checks": audit_signed_row(reader, x, r, before, reader.stage)})
        history.append({"birth": age, "actual": (law, pair, event["third"]), "n_qualified": len(options), "weight": exact_fraction(w),
                        "qualified_spelling_hash": digest(sorted(options)), "all_same_payer": all(v["passes"] for v in result["payments"].values())})
    require(last_raw == len(tape["raw"]) and reader.age == stop["end"] == readings["end"] and digest(reader.stage) == stop["end_stage_sha256"] == readings["stage_sha256"],
            "The receipt leaves raw attempts unaccounted for or reaches the wrong stage")
    exposure = dict(totals) | {"sum_exact_raw_mass_across_stages": exact_fraction(stage_mass), "sum_exact_raw_mass_across_draws": exact_fraction(mass)}
    equal((exposure, raw_links, reader.winner, exact_pay), (menus["totals"], menus["raw_to_menu"], strict["accepted_registered_use"], strict["exact_payer_writes_after_R"]),
          "every repeated or rejected draw shares its pre-offer stage, mass and strict chronology")
    equal((exposure, reader.winner), (stop["exposure"], readings["decision"]), "the actual strict chronology and pre-offer exposure")
    equal({k: v["birth"] for k, v in failures.items()}, {k: v["birth"] for k, v in strict["terminal_first_funding_failures"].items()},
          "the exact first unavailable-payer transitions")
    close = menus["absorbing_screen_without_draw"]
    permanent = reader.find_permanent_empty()
    if stop["status"] == "permanent_loss":
        require(close and permanent and not reader.winner and close["next_birth"] == reader.age + 1 and len(accepts) < CAP
                and not any(x["next_birth"] == close["next_birth"] for x in raw_links), "The undrawn absorbing state is miscounted or its loss is still reversible")
        compare_menu(reader.menu(), close["menu"])
    elif stop["status"] == "accepted_cap":
        require(not close and not reader.winner and len(accepts) == CAP, "A cap stop is off by one or has another eligible birth")
    else:
        require(stop["status"] == "strict_primary" and reader.winner and not failures and not close
                and strict["winning_all_history_check"]["strict_full_history_on_same_frozen_comparisons"]
                and all(exact_pay[k] == len(accepts) for k in ROLES), "A reported strict primary uses an earlier or later alternate payer")
        equal(reader.winner, stop["decision"], "the first actual fully strict signed use")
        winner = next(r for r in readings["losses"] if r["complete"] and distinct_key(r) == distinct_key(reader.winner))
        for role, v in strict["winning_all_history_check"]["additional_older_semantic_sensitivity"].items():
            stage = erase(reader.stage, reader.origin["cuts"][role])
            axes = tuple(winner["axes"])
            with Project(stage) as q, Project(stage, blocked(reader.r, reader.r_signs)) as p:
                return_after = [[w for w in winner["words"] if board.obtain(axes, w) is not None] for board in (q, p)]
            equal(return_after, (v["restored"], v["restored_with_R_reimposed"]), "separate older source-only cutoff at the same native witness")
    return {"replicate": rep, "seed": plan["seed"], "end": reader.age, "status": stop["status"], "winner": reader.winner,
            "accepted": len(accepts), "rng": clock, "opportunity": exposure, "actual_exact_signed": signed,
            "earliest_payment_loss": failures, "signed_or_paid_absorption": permanent,
            "eight_exact_pay_counts_after_R": exact_pay, "absolute_birth_checks": history}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--design", required=True)
    parser.add_argument("--release", required=True)
    parser.add_argument("--through-rep", type=int, choices=range(1, 8), required=True)
    options = parser.parse_args()
    setrlimit(RLIMIT_AS, (3 << 30, 3 << 30))
    started = perf_counter()
    release = options.release
    summary = read_at(release, f"{ARTIFACT}/summary.json")
    require(summary["opened"] == len(summary["reached"]) == options.through_rep and summary["trials_registered"] == 7,
            "The available science seal contains a different prefix than the authorized reached range")
    root, proof = source()
    binding = authenticate(options.design, release, summary, proof)
    results = []
    for plan in binding["schedule"][:options.through_rep]:
        result = trial(root, proof, plan, release)
        results.append(result)
        require(not result["winner"] or plan["replicate"] == options.through_rep, "A later seed opened after the first independently qualifying result")
        print(plan["replicate"], result["end"], result["status"], result["opportunity"]["raw_offers"], flush=True)
    equal(summary["unopened_replicates"], list(range(options.through_rep + 1, 8)), "every remaining unused conditional seed")
    rollup = sum_opportunity(results)
    equal(summary["observed"], {"accepted_births": sum(k["accepted"] for k in results), "raw_offers": rollup["raw_offers"], "stages": rollup["stages"],
          "available_stages": rollup["stages_with_opportunity"], "raw_attempts_with_eligible_choice": rollup["offers_at_opportunity"],
          "signed_eligible_draws": rollup["qualified_offers"], "sum_predictable_raw_mass": rollup["sum_exact_raw_mass_across_draws"],
          "strict_hits": sum(r["winner"] is not None for r in results)}, "the entire ordered, conditional signed-and-payable opportunity denominator")
    data = {"design": options.design, "science_release": release, "source": proof, "summary": summary["observed"], "rollup": rollup,
            "independent_trials": results, "fresh_scored_streams_generated_by_referee": 0, "runtime_seconds": round(perf_counter() - started, 3),
            "resident_KiB": getrusage(RUSAGE_SELF).ru_maxrss}
    print(save(f"referee-through-rep{options.through_rep}.json.gz", data, zipped=True))
    print(rollup)
