"""Use previously recorded J writes to calibrate the independent receiving reader."""

from collections import Counter
from fractions import Fraction
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from origin402 import GROUPS, J_SEAL, bind_event, build_origin, load, write_output
from pilot394 import exact_fraction
from receiving402 import Reader, distinct_key
from relations370 import digest, require
from replay385 import equal


def spell(q):
    return tuple(q["knot"]), tuple(q["payer"]), q["third"]


def supports(menu):
    return {spell(r): r for r in menu["qualified"]}


def read_sets(entries):
    return sorted((tuple(r["knot"]), sorted(distinct_key(q) if isinstance(q, dict) else tuple(q) for q in r["panels"])) for r in entries)


def compare_menu(got, published):
    own, their = supports(got), supports(published)
    equal((got["before_birth"], got["pre_stage_sha256"], got["width"], got["held_pairs"], got["eligible_names"], got["raw_mass"], sorted(own)),
          (published["next_birth"], published["pre_stage_sha256"], published["width"], published["distinct_held_pairs"], published["postmark_holders"],
           published["exact_raw_mass"], sorted(their)), "the exact preoffer date, identities, count and once-per-spelling raw mass")
    equal(read_sets(got["literal"]), read_sets(published["pure_signed"]), "all purely signed closing knots and readings")
    equal(sorted(map(spell, got["refused"])), sorted(map(spell, published["paid_refusals"])),
          "all paying spellings refused by a chronological comparison")
    for key, recorded in their.items():
        equal(own[key]["panels"], sorted(map(distinct_key, recorded["panels"])), "every qualified reading on a matched payer aliases the same word")
    if "permanent_zero" in published:
        assert got["permanent"]
        if "already_unpaid" in published["permanent_zero"]:
            equal(sorted(got["permanent"]["already_unpaid"]), sorted(published["permanent_zero"]["already_unpaid"]),
                  "irreversible chronological refusals at the exact pre-offer age")
        else:
            require(got["permanent"]["closed_source_words"], "A declared permanent signed obstruction retains every independent ancestor word")
    else:
        require(got["permanent"] is None, "The independently reconstructed receiving history is blocked earlier")


def historical_without_sampling(group, origin):
    data = load(group, "use.json")
    published = load(group, "use-menus.json.gz")
    receiving = load(group, "use-readings.json.gz")
    milestone = origin["mark"]["birth"]
    r0 = origin["proof"]["actual_J_raw_draw"]
    reader = Reader(origin)
    checked = []
    marker = 78 if group == 4 else 56
    receipts = {a["next_birth"]: a["menu"] for a in published["menus"]}
    membership = {a["raw_draw"]: a for a in published["raw_to_menu"]}
    archived_steps = {r["birth"]: r for r in receiving["steps"]}
    raw, exposure, sums, active = 0, 0, Fraction(), Counter()
    for event in data["accepted_events"][milestone:marker]:
        k = tuple(event["knot"])
        payer = bind_event(reader.stage, k, reader.age + 1, event)
        menu = reader.menu()
        compare_menu(menu, receipts[event["birth"]])
        winner_set = supports(menu)
        accepted_draw = event["raw_draw"]
        weight = Fraction(*menu["raw_mass"])
        for row in data["raw"][r0:accepted_draw]:
            found = (tuple(row[4]), tuple(row[2]), row[3]) in winner_set
            require(row[1] == event["birth"] and row[0] in membership and found == membership[row[0]]["qualified_choice"] and not found,
                    "The old conditional recipient menu maps to a different actual raw offer")
            raw += 1
            sums += weight
            exposure += bool(winner_set)
            active[row[5]] += 1
        r0 = accepted_draw
        d = reader.advance(k, payer, event["third"])
        equal((d["panels"], {label: r["passes"] for label, r in d["payments"].items()}, d["stage_sha256"]),
              (archived_steps[event["birth"]]["panels"], {label: r["passes"] for label, r in archived_steps[event["birth"]]["arms"].items()}, event["stage_sha256"]),
              "every real paid step and directly reused holder in this old calibration")
        checked.append({"before_actual_birth": event["birth"], "eligible_spellings": len(winner_set), "per_raw_offer_mass": menu["raw_mass"],
                        "reached_raw_draw": accepted_draw, "qualified_spellings_sha256": digest(sorted(winner_set)), "actual": d})
    permanent = reader.find_permanent_empty()
    compare_menu(reader.menu(), receipts[marker + 1])
    equal(permanent, {"already_unpaid": {"omit_D": 78}} if group == 4 else {"already_unpaid": {"bare_R": 56, "fresh_null": 56}},
          "the first independently observed historical chronological closure")
    require(reader.age == marker and reader.winner is None, "The archived calibration unexpectedly observes a new positive or wrong deadline")
    return {"group": group, "start": milestone, "terminal": marker, "raw_before_first_failure": raw, "draw_dispositions": active,
            "raw_draws_whose_current_menu_was_nonempty": exposure, "exact_sum_of_reached_offer_mass": exact_fraction(sums),
            "steps": checked, "first_empty_forever": permanent}


if __name__ == "__main__":
    started = perf_counter()
    roots = [build_origin(group) for group in GROUPS]
    root_time = perf_counter() - started
    cases = [historical_without_sampling(group, root) for group, root in zip(GROUPS, roots, strict=True)]
    output = {"J_calibration_only": J_SEAL, "roots_seconds": round(root_time, 3), "full_seconds": round(perf_counter() - started, 3),
              "peak_KiB": getrusage(RUSAGE_SELF).ru_maxrss, "new_draws": 0, "archived_calibrations": cases}
    print(write_output("calibration402.json.gz", output, zipped=True))
    print({k: v for k, v in output.items() if k != "archived_calibrations"})
    for q in cases:
        print(q["group"], q["start"], q["terminal"], q["raw_before_first_failure"], q["raw_draws_whose_current_menu_was_nonempty"])
