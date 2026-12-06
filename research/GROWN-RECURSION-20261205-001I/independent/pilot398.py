"""Measure and check the closed H introduction, signed near case and genuine stop."""

from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from source398 import H_SCIENCE, RETAINED, ROUTES, W_WORDS, archive_h, fresh_status, opening, save, spellings
from chronology370 import names, replay
from relations370 import Project, digest, held, require, word
from replay385 import equal
from score398 import exact_payments, menu


FIRST = (12, 26, 48)
ALTERNATE = (12, 47, 48)
ALTERNATE_WORDS = ("0000", "1111")


def sparse(counter):
    return {k: v for k, v in counter.items() if v}


def compare_archive_menu(own, known):
    equal((len(own["structural"]), sparse(own["signed_counts"]), sparse(own["rejections"]), own["mass"], own["qualified"]),
          (known["structural_candidate_knots"], sparse(known["signed_counts"]), sparse(known["rejections"]), known["exact_raw_mass"], known["qualified"]),
          "the complete necessary and exact signed menu at the actual H introduction")
    near, = (r for r in own["exact"] if r["knot"] == ALTERNATE)
    issued = known["nearest_signed_miss"]
    equal((near["knot"], near["axes"], near["words"], near["gates"]), (issued["knot"], issued["axes"], issued["words"], issued["gates"]),
          "the independently implemented six signed omissions and amended mate calibration")
    require(near["words"] == ALTERNATE_WORDS and [k for k, v in near["gates"].items() if not v] == ["omit_mark_only_aligned"],
            "The benchmark alternate is no longer the named signed miss")
    for val, r in near["signed"].items():
        compare = issued["signed"][val]
        equal((r["source_sign"], r["intact_siblings"]["cohort"], r["intact_siblings"]["all_survive"]),
              (compare["source_sign"], 43, compare["intact_siblings"]["all_survive"]), "the 43 complete sibling assignments on both benchmark signs")
        for role, f in r["fixed_mates"].items():
            old = compare["fixed_mates"][role]
            desired = old["post_dual_reversal_count"] if role == "omit_64" else old["counts"]["same_h_reversal"]
            equal(f["count"], desired, "the complete count of paired original inputs on each fixed-mate requirement")
            if role == "omit_64":
                equal(f["pre_same_h_count"], old["pre_same_h_count"], "the separate newest prewrite sensitivity")
        for role, detail in r["restorations"].items():
            old = compare["restorations"][role]
            equal((detail["expected_source_word"], detail["only_aligned"], sorted(detail["states"])),
                  (old["expected_source_word"], old["only_aligned"], sorted(old["originals"])), "restoring original identities and one-sign-only necessity")
    payment = [v for v in own["raw_unpaid"] if v["knot"] == ALTERNATE]
    require(payment and all(not v["payments"]["physical"]["passes"] for v in payment),
            "The closed H near case appears to succeed at the physical whole-stage gate")
    return near, payment


def stop_replay(src, archive):
    physical = archive["physical"]
    actual = tuple(map(tuple, physical["births"]))
    clock = replay(src["stage"], actual, physical["raw"], physical["refusals"], physical["seed"], 0.9)
    equal(clock["dispositions"], {"accepted": 10, "rejected": 28}, "all raw and accepted offers on the already-closed H tape")
    now = src["stage"]
    paid = {k: v.clone() for k, v in src["arms"].items()}
    settings, prefixes = src["configuration"], []
    born, changed = {}, []
    for age, (law, event) in enumerate(zip(actual, physical["accepted_events"], strict=True), 65):
        payer = tuple(event["held_pair"])
        require(age == event["birth"] == event["absolute_birth"] and tuple(event["knot"]) == law
                and event["payer_roster_indices"] == spellings(now)[payer], "An archived actual H payer or birth is misplaced")
        for h in set(law) - names(now):
            born[h] = age
        moved, opened = exact_payments(paid, age, law, payer)
        require(all(r["passes"] for r in opened.values()), "An actual H accepted birth has an unpaid comparison")
        after = now + (law,)
        require(digest(after) == event["stage_sha256"], "An actual H accepted birth changes its roster digest")
        lost_sources, coverage = [], {}
        for role, basis in ROUTES.items():
            with Project(moved[role].arm.bare) as q:
                for sig in W_WORDS:
                    val = settings["alignment"][sig][basis]
                    state = q.obtain(settings["axes"][basis], val, held(RETAINED, sig[0] + sig[2:]))
                    coverage.setdefault(role, {})[sig] = None if state is None else hex(state)
                    if state is None:
                        lost_sources.append((role, sig))
        if age < 74:
            require(not lost_sources, "An ancestral return stopped before the recorded H last choice")
        else:
            equal(lost_sources, [("omit_D", sig) for sig in W_WORDS], "both signs of the one original-knot cut stop, while J stays live")
        for h in sorted(set(law) & born.keys()):
            if born[h] >= age:
                continue
            axes = (45, h, 44, 46)
            with Project(now) as before, Project(after) as final:
                changed.append({"birth": age, "holder": h, "before": len(before.table(axes)), "after": len(final.table(axes))})
        prefixes.append({"birth": age, "physical_payer": payer, "all_twenty_pass": True, "source_states": coverage})
        now, paid = after, moved
    require(digest(now) == clock["terminal_roster_sha256"] == archive["readings"]["first_irrevocable"]["stage_sha256"]
            and all(r["before"] == r["after"] == 16 for r in changed), "The H control claims a transfer or a different stop")
    return {"raw_clock": clock, "prefixes": prefixes, "actual_direct_reuses": changed,
            "exact_last_unavailable": archive["readings"]["first_irrevocable"]["unavailable_source_signs"]}


def benchmark(*, full_h=False):
    t0 = perf_counter()
    case = opening()
    t1 = perf_counter()
    h, _ = archive_h()
    law, arms, initial, cost = fresh_status(case, FIRST[:2], crosscheck_all=True)
    require(law == FIRST and all(v["passes"] for v in initial.values()), "A closed H archived introduction is not independently payable")
    stage = case["stage"] + (law,)
    t2 = perf_counter()
    own = menu(stage, arms, case["configuration"], 48, compute_pilot_payments=True)
    near, payment = compare_archive_menu(own, h["exposure"]["menus"][1]["menu"])
    t3 = perf_counter()
    summary = {"source_setup_s": round(t1 - t0, 3), "full_all_twenty_intro_s": round(t2 - t1, 3),
               "archive_exact_eight_knot_menu_s": round(t3 - t2, 3), "archived_direct_offer_universe": own["all_direct_offers"],
               "archive_raw_counterfactual_paid_checks": len(own["raw_unpaid"]) * 20,
               "memory_KiB": getrusage(RUSAGE_SELF).ru_maxrss}
    extra = stop_replay(case, h) if full_h else None
    return {"archive": H_SCIENCE, "intro_checks": initial, "total_intro_solver_calls": cost, "known_nearest_signed_miss": near,
            "nearest_independent_gates": payment, "chronology": extra, "benchmark": summary, "new_random_draws": 0}


if __name__ == "__main__":
    result = benchmark(full_h=True)
    print(save("H_calibration_referee.json.gz", result, compressed=True))
    print(result["benchmark"])
