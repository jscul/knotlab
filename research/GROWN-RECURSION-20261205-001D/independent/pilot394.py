"""Verify the registered shortest possible first transfer on the closed B pilot."""

import json
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.append(str(ROOT / "research/FREE-READING-FROM-58-20261205-001/independent"))

from origin387 import MARK, OLD_STAGE, origin
from chronology370 import names, native_pairs, replay
from relations370 import Project, digest, git_bytes, read_at, require
from read387 import measured
from replay385 import equal
from retained_originals import gate

sys.path.append(str(ROOT / "research/GROWN-RECURSION-20261205-001B/independent_menu"))
from count import enumerate_menu, first_layout, independent_arms


B_SEAL = "e0e9af3e20433c6290795083fc3a2ed225125fa2"
B_TICKET = "GROWN-RECURSION-20261205-001B"
B_ARTIFACT = f"artifacts/{B_TICKET}/{B_TICKET}-E001_free/streams/stream-4"
INTRO_PAIR, INTRO_THIRD = (3, 12), 45
CLOSE_PAIR, CLOSE_THIRD = (3, 45), 44
INTRO, CLOSE = (3, 12, 45), (3, 44, 45)


def exact_fraction(value):
    return [value.numerator, value.denominator]


def output(filename, value):
    raw = (json.dumps(value, indent=2) + "\n").encode("utf-8")
    (HERE / filename).write_bytes(raw)
    return {"path": filename, "sha256": sha256(raw).hexdigest()}


def spellings(stage):
    out = {}
    for i, k in enumerate(stage):
        for pair in combinations(k, 2):
            out.setdefault(pair, []).append(i)
    return out


def raw_mass(stage, payer, third):
    held = spellings(stage)
    current = names(stage)
    require(payer in held and current == set(range(len(current))) and third in current | {len(current)}, "A draw changes the registered pair or fresh-name distribution")
    n, p = len(current), len(held)
    mass = Fraction(9, 10 * n * p) if third in current else Fraction(1, 10 * p)
    return {"width": n, "held_pairs": p, "pair": payer, "third": third, "sponsors": held[payer], "raw_mass": exact_fraction(mass)}


def fresh_obstruction(stage, pair):
    """All old projections survive. Read only newly exposed ternary obligations.

    With fresh 0, an unwritten old pair x,y is missing a required word only
    if it forces both sponsors to 0. Old full faithfulness forces a sponsor
    outside x,y to 0 only when x=y=1 and its old triple with x,y is written.
    This cannot conflict with a sponsor inside x,y. Thus both sponsors are
    outside x,y and have corresponding written triples.
    """
    present, laws = names(stage), set(stage)
    a, b = pair
    return [(x, y) for x, y in combinations(sorted(present - {a, b}), 2)
            if tuple(sorted((x, y, a))) in laws and tuple(sorted((x, y, b))) in laws]


def synthetic_gate_control():
    stage = ((0, 1, 2), (0, 1, 3), (0, 2, 3))
    payer = (2, 3)
    offered = (*payer, 4)
    exact = gate(stage + (offered,))
    require(gate(stage)["passes"] and payer in native_pairs(stage) and not exact["passes"] and fresh_obstruction(stage, payer) == [(0, 1)],
            "The deterministic fresh-gate negative does not isolate the new-name condition")
    with Project(stage + (offered,)) as q:
        words = q.table((0, 1, 4), tuple(f"{i:03b}" for i in range(8)))
    require(sorted(words) == ["000", "010", "011", "100", "101", "111"], "The natively inadmissible fresh law fails a different obligation")
    return {"stage": stage, "offered": offered, "actual_held_pair": payer, "all_old_states_project_back": True,
            "missing_new_words": ["001", "110"], "new_triple": (0, 1, 4), "exact_gate": exact}


def menu_after_intro(case, payer):
    arms = independent_arms(case, 1)
    law = (*payer, 45)
    statuses = {}
    for name, comparison in arms.items():
        offset = comparison.arm
        translated = offset.names(payer)
        roots = offset.paid
        supported = translated in native_pairs(roots)
        expected = bool(supported and not fresh_obstruction(roots, translated))
        verdict = comparison.write(59, law, payer, exact=True)
        require(verdict["passes"] == expected, "Exact native and new-ternary gates differ on a pilot trial")
        statuses[name] = verdict
    if not all(row["passes"] for row in statuses.values()):
        return statuses, None
    roster = case["stage"] + (law,)
    return statuses, enumerate_menu(roster, {45: 59}, arms, first_layout())


def two_named_negative_controls(case):
    physical = read_at(B_SEAL, f"{B_ARTIFACT.replace('stream-4', 'stream-3')}/physical.json")
    observed = physical["accepted_events"][0]
    payer = (15, 38)
    require(observed["birth"] == 59 and tuple(observed["held_pair"]) == payer and observed["third"] == 45,
            "The monitored negative must be a particular archived native introduction")
    clocks = {}
    for pair in (payer, (15, 44)):
        status, sheet = menu_after_intro(case, pair)
        clocks[pair] = {"historically_drawn_at_59": pair == payer, "native_physical": status["physical"]["passes"],
                        "all_eleven": all(r["passes"] for r in status.values()), "introducing_pair": pair,
                        "first_use_paid": None if sheet is None else sheet["qualified"],
                        "failed_comparisons": {name: v for name, v in status.items() if not v["passes"]}}
    require(clocks[payer]["all_eleven"] and clocks[payer]["first_use_paid"] == []
            and clocks[15, 44]["native_physical"] and not clocks[15, 44]["all_eleven"]
            and set(clocks[15, 44]["failed_comparisons"]) == {"bare_K", "fresh_null"},
            "The two known negative dispositions differ under independent checks")
    return [clocks[pair] for pair in (payer, (15, 44))]


def clock_calibration(case, physical):
    event = physical["accepted_events"][0]
    raws = physical["raw"][:event["raw_draw"]]
    negatives = [r for r in physical["refusals"] if r["raw_draw"] <= event["raw_draw"]]
    verified = replay(case["stage"], (INTRO,), raws, negatives, physical["seed"], .9)
    require(event["birth"] == MARK + 1 and tuple(event["held_pair"]) == INTRO_PAIR and event["third"] == INTRO_THIRD
            and tuple(event["knot"]) == INTRO and event["raw_draw"] == 3 and verified["dispositions"] == {"rejected": 2, "accepted": 1}
            and verified["terminal_roster_sha256"] == event["stage_sha256"] == digest(case["stage"] + (INTRO,)),
            "The archived starting draw is a different age, native payer or raw position")
    return verified


def verify_pilot(case, physical, published):
    ground = case["stage"]
    start, exposed = published["menus"][:2]
    require(digest(ground) == OLD_STAGE and physical["group"] == 4 and physical["seed"] == 202612053392004
            and start["before_birth"] == MARK + 1 and exposed["before_birth"] == MARK + 2
            and not start["menu"]["qualified"], "The pilot changes the known stage, stream, or first possible age")
    p0 = raw_mass(ground, INTRO_PAIR, INTRO_THIRD)
    p1 = raw_mass(ground + (INTRO,), CLOSE_PAIR, CLOSE_THIRD)
    q = Fraction(*p0["raw_mass"]) * Fraction(*p1["raw_mass"])
    require(p0["width"] == 45 and p0["held_pairs"] == 176 and p0["sponsors"] == [14] and p1["width"] == 46 and p1["held_pairs"] == 178
            and p0["raw_mass"] == [1, 1760] and p1["raw_mass"] == [9, 81880] and exact_fraction(q) == [9, 144108800],
            "The physical source or offer mass moves away from the reported earliest path")
    status, independent = menu_after_intro(case, INTRO_PAIR)
    require(all(q["passes"] for q in status.values()) and independent is not None and independent["mass"] == p1["raw_mass"],
            "The independently reopened b60 menu has a different fully paid mass")
    independent_pilot, = independent["qualified"]
    equal((independent_pilot["knot"], independent_pilot["payer"], independent_pilot["third"]),
          (CLOSE, CLOSE_PAIR, CLOSE_THIRD), "the first qualifying later offer in the pilot")
    observed = measured(case, (INTRO, CLOSE), (INTRO_PAIR, CLOSE_PAIR), collect_source=False)
    decision = observed["first_eleven_winner"]
    require(decision and decision["birth"] == MARK + 2 and decision["holder_birth"] == MARK + 1
            and decision["holder"] == 45 and decision["slot"] == 0 and decision["axes"] == (45, 4, 44, 25)
            and tuple(decision["lost"]) == ("0001", "1110"), "The monitored earliest path fails the full signed first-stage rule")
    exact, = observed["exact_rows"]
    siblings = {s: len(row["original_classes"]) for s, row in exact["complete_intact_sibling_cohorts"].items()}
    require(siblings == {"0001": 166, "1110": 166} and exact["all_eleven_paid"] and exact["conditions"]["joint_raw"],
            "The immediate use does not retain all complete-original siblings or comparison chronology")
    claimed, = exposed["menu"]["qualified"]
    equal((claimed["knot"], claimed["payer"], claimed["third"], exposed["menu"]["exact_raw_mass"]),
          (CLOSE, CLOSE_PAIR, CLOSE_THIRD, p1["raw_mass"]), "the known single exact earliest menu entry")
    require(not any(tuple(r[2]) == CLOSE_PAIR and r[3] == CLOSE_THIRD for r in physical["raw"] if r[1] == 2),
            "The archived tape actually drew the counterfactual second spelling")
    next_actual = physical["accepted_events"][1]
    require(next_actual["birth"] == MARK + 2 and next_actual["raw_draw"] == 4 and 45 not in next_actual["knot"],
            "The observed adjacent negative is not the recorded b60 use")
    physical_negative = measured(case, (INTRO, tuple(next_actual["knot"])), (INTRO_PAIR, tuple(next_actual["held_pair"])), collect_source=False)
    require(physical_negative["first_eleven_winner"] is None and not physical_negative["same_actual_payer_by_birth"][-1]["panels"],
            "The actually drawn aged-60 knot is spuriously marked as an h45 reuse")
    refusal_spelling = [raw_mass(ground, tuple(r[2]), r[3]) for r in physical["raw"][:2]]
    q_with_trace = q
    for refused in refusal_spelling:
        q_with_trace *= Fraction(*refused["raw_mass"])
    return {"earliest_two_births": {"observed_b59": physical["accepted_events"][0], "unoffered_b60": CLOSE,
                                    "observed_exact_pilot_clock": clock_calibration(case, physical),
                                    "first_offer": p0, "second_offer": p1, "conditional_monitored_first": decision,
                                    "all_eleven_at_b60": exact["all_paid_at_candidate"], "exact_siblings": siblings,
                                    "literal_omission_original_counts": {
                                        k: {s: len(row) for s, row in v.items()}
                                        for k, v in exact["literal_complete_original_restorations"].items()},
                                    "model_accepted_raw_sequence_mass": exact_fraction(q),
                                    "consecutive_raw_offers": 2,
                                    "mass_of_exact_archived_two_refusals_then_b59_then_alternate": exact_fraction(q_with_trace),
                                    "acceptance_clock_formula": "raw consecutive mass / (physical_acceptance_mass(stage58) * physical_acceptance_mass(stage59))",
                                    "physical_acceptance_normalizers_computed": False},
            "negative_controls": two_named_negative_controls(case),
            "recorded_exact_b60_other_draw": next_actual,
            "discrete_lemma_countermodel_without_a_gate": synthetic_gate_control()}


if __name__ == "__main__":
    source = origin()
    tape_path, menu_path = (f"{B_ARTIFACT}/{filename}" for filename in ("physical.json", "pre_offer_menus.json.gz"))
    science = verify_pilot(source, read_at(B_SEAL, tape_path), read_at(B_SEAL, menu_path))
    digests = {loc: sha256(git_bytes(B_SEAL, loc)).hexdigest() for loc in (tape_path, menu_path)}
    print(output("pilot_referee.json", {"source_seal": B_SEAL, "immutable_inputs": digests, "baseline_stage_sha256": OLD_STAGE,
                                      "minimum_added_births_for_one_two_three_strict_transfers": [2, 4, 6],
                                      "bounded_pilot": science, "new_random_draws": 0, "fresh_intro_census_executed": False}))
    print(science["earliest_two_births"]["model_accepted_raw_sequence_mass"])
