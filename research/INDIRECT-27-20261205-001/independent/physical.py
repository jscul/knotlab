"""Independent fixed-input projections and funding for the saved rank-1244 parent."""

from collections import defaultdict
from itertools import product
import json
from pathlib import Path
import sys

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = ROOT/"research/REUSE-QUARTET-25-20261205-001/independent"
sys.path.insert(0, str(PREVIOUS))
from gate_census import ExactGate, clauses, enumerate_offers, held, mask, obeys, require, solver_state, word
from readings import Project
from replay import digest, input_archive, read_at
sys.path.pop(0)


OLD_STAGE_DESIGN = "7ca515a217bc88a809a15cd9a5462d15188aebf3"
OLD_STOP = "c16b24cc70681d876f3b4c262ba2d44e4939b465"
OLD_STOP_FILE = "artifacts/SURVIVING-INPUT-25-20261205-001/SURVIVING-INPUT-25-20261205-001-E001_fixed_input/result.json"
OLD_STOP_SHA = "9c39d6f4a0454d3b03377967d67755350366b009727c0382e03c19e4c1b3866c"
COHORT_SEAL = "8bf8c0ff4057b446ad5202f7de34daa51df75770"
COHORT_FILE = "research/SURVIVING-INPUT-25-20261205-001/explanation/partner_reading.json"
COHORT_SHA = "3ba3a7d75a0e087a9c7b18987c404b9d8b9c9a82c2be6502d3aa921b65b5921f"
ORIGINALS = tuple(range(27))
GROWN = (27, 28, 29, 30)
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
H, B = 27, 30
J = (5, H, B)
ORDER = (H, B)
WORDS = ("00", "01", "10", "11")


def archive():
    """Bind the one issued actual candidate and the original cohort definition."""
    base, births, real, _, _ = input_archive(OLD_STAGE_DESIGN)
    summary = read_at(OLD_STOP, OLD_STOP_FILE, OLD_STOP_SHA)
    nominate, = [q for q in summary["losses"] if q["arm_rank"] == 1244]
    require(nominate["knot"] == list(J) and nominate["fixed_input"] and nominate["axes"] == [3, 22, 28, 27]
            and summary["winner"] is None, "The previous branch was not the fixed near case")
    cohort_record = read_at(COHORT_SEAL, COHORT_FILE, COHORT_SHA)
    require(cohort_record["fixed_offer_rank"] == 1244 and cohort_record["measured_pair"] == list(ORDER)
            and not cohort_record["any_overlap_with_the_two_measured_sectors"], "The published cohort uses a different reading")
    return base, births, real["A"], cohort_record


def build_menu(base, old_births):
    cut_menu = {row["knot"]: row["payers"] for row in enumerate_offers(base, old_births)}
    candidates = []
    for item in enumerate_offers(base, old_births + (J,)):
        law = item["knot"]
        if B not in law or H in law:
            continue
        intact, cut = item["payers"], cut_menu[law]
        require([q["pair"] for q in intact] == [q["pair"] for q in cut],
                "An old offer cannot be funded on its registered pair after deleting J")
        candidates.append({"rank": len(candidates) + 1, "knot": law, "intact_aliases": intact, "cut_aliases": cut})
    require(len(candidates) == 200, "The old-name menu containing 30 and omitting 27 differs")
    return candidates


def original_products(stage):
    """Enumerate each feasible start once and derive its exact four grown domains."""
    varied = defaultdict(list)
    for knot in stage:
        here = set(knot) & set(GROWN)
        require(len(here) <= 1, "The older laws correlate grown values even at fixed originals")
        if here:
            v, = here
            varied[v].append(tuple(k for k in knot if k != v))
    stage_masks = tuple(map(mask, stage))
    fixed = {}
    with Minisat22(bootstrap_with=clauses(stage)) as sat:
        while sat.solve():
            state = solver_state(sat)
            require(obeys(state, stage_masks), "A declared parent projection does not have a complete model")
            old = state & ORIGINAL_MASK
            require(old not in fixed, "The original projection contains a repeated input")
            domains = {}
            for v in GROWN:
                possible = {0, 1}
                for a, b in varied[v]:
                    lab, rab = (old >> a) & 1, (old >> b) & 1
                    if lab == rab:
                        possible &= {1 - lab}
                require(possible and ((state >> v) & 1) in possible,
                        "A SAT model disagrees with its exact independently computed grown domain")
                domains[v] = sorted(possible)
            fixed[old] = domains
            sat.add_clause([-v for v in held(ORIGINALS, word(old, ORIGINALS))])
    return fixed


def reconstruct_cohort(stage, published):
    inputs = original_products(stage)
    require(len(inputs) == 8608, "The archived 24-birth parent has a different original domain")
    opened = {}
    j_mask = mask(J)
    old_masks = tuple(map(mask, stage))
    with Project(stage + (J,)) as check:
        for u, options in sorted(inputs.items()):
            if options[H] != [0, 1] or options[B] != [0, 1]:
                continue
            possible = [u | sum((1 << v) for v, val in zip(GROWN, grown_bits, strict=True) if val)
                        for grown_bits in product(*(options[v] for v in GROWN))]
            require(all(obeys(s, old_masks) for s in possible), "The exact parent product contains an invalid complete state")
            j_states = [s for s in possible if obeys(s, (j_mask,))]
            psign = (u >> 5) & 1
            resolved = sorted({word(s, ORDER) for s in j_states})
            direct = sorted(check.table(ORDER, WORDS, complement=False, more=held(ORIGINALS, word(u, ORIGINALS))))
            require(resolved == direct == [w for w in WORDS if w != str(psign) * 2],
                    "The alleged open pair does not carry exactly the actual J restriction")
            opened[u] = {"sign_of_5": psign, "independent_parent_states": possible, "with_J_states": j_states}
    require(len(opened) == 302 and sum(len(x["independent_parent_states"]) for x in opened.values()) > 0
            and {str(s): sum(x["sign_of_5"] == s for x in opened.values()) for s in (0, 1)}
            == published["from_four_words_to_three_by_value_of_5"], "The bounded 302-input cohort changed")
    for sign, example in published["examples"].items():
        u = int(example["original_hex"], 16)
        row = opened[u]
        require(str(row["sign_of_5"]) == sign and all(
            int(st, 16) in row[key] and word(int(st, 16), ORDER) == bits for key, family in (
                ("independent_parent_states", example["pre"]), ("with_J_states", example["post"])
            ) for bits, st in family.items()), "An old cohort witness fails its exact parent or joined state")
    return opened


def direct_case(parent, proposal, cohort):
    """Use the exact product from before J, then filter only J and the offered knot."""
    law = proposal["knot"]
    law_mask = mask(law)
    j_mask = mask(J)
    changes = []
    rows = {}
    counts = {"indirect_resolution": 0, "resolution_with_other_30_values": 0, "input_ceases_to_have_a_completion": 0,
              "only_30_fixed": 0, "unchanged": 0, "other_loss": 0}
    for u, entry in cohort.items():
        actual = [s for s in entry["with_J_states"] if obeys(s, (law_mask,))]
        cut = [s for s in entry["independent_parent_states"] if obeys(s, (law_mask,))]
        actual_signs = {(s >> H) & 1 for s in actual}
        cut_signs = {(s >> H) & 1 for s in cut}
        require((not actual and not cut) or (actual and cut_signs == {0, 1}),
                "Removing J from the exact product does not give the expected holder domain")
        before_words = sorted({word(s, ORDER) for s in entry["with_J_states"]})
        kept_words = sorted({word(s, ORDER) for s in actual})
        omitted_words = sorted({word(s, ORDER) for s in cut})
        facts = {"before_words": before_words, "after_words": kept_words, "omitted_J_words": omitted_words}
        if len(actual_signs) != 1:
            outcome = ("input_ceases_to_have_a_completion" if not actual_signs else
                       "only_30_fixed" if len(set(w[1] for w in kept_words)) == 1 else
                       "unchanged" if kept_words == before_words else "other_loss")
            counts[outcome] += 1
            rows[u] = {**facts, "outcome": outcome}
            continue
        outcome = "indirect_resolution"
        counts[outcome] += 1
        rows[u] = {**facts, "outcome": outcome}
        survived, = actual_signs
        lost = 1 - survived
        representative = actual[0]
        raw = representative ^ (1 << H)
        witness_before = raw ^ (1 << B)
        require(raw in cut and witness_before in entry["with_J_states"]
                and not obeys(witness_before, (law_mask,)) and not obeys(raw, (j_mask,)) and survived == 1 - entry["sign_of_5"]
                and {((s >> B) & 1) for s in actual + cut} == {entry["sign_of_5"]},
                "The resolved holder does not follow the exact J exclusion")
        changes.append({"starting_input_hex": hex(u), "kept": survived, "lost": lost, "sign_of_5": entry["sign_of_5"],
                        "actual_holder_words": sorted(actual_signs), "omit_J_holder_words": sorted(cut_signs),
                        "before_lost_state_hex": hex(witness_before), "after_kept_state_hex": hex(representative),
                        "restored_lost_with_T_state_hex": hex(raw), "after_30_values": [entry["sign_of_5"]]})
    require(sum(counts.values()) == len(cohort), "The physical effect does not partition all registered inputs")
    with Project(parent + (J, law)) as intact, Project(parent + (law,)) as removed:
        for u, row in rows.items():
            fixed = held(ORIGINALS, word(u, ORIGINALS))
            require(list(intact.table(ORDER, WORDS, complement=False, more=fixed)) == row["after_words"]
                    and list(removed.table(ORDER, WORDS, complement=False, more=fixed)) == row["omitted_J_words"],
                    "Direct SAT disagrees with a complete original-input effect")
    require(not counts["input_ceases_to_have_a_completion"], "An offer containing an open 30 erased a registered original input")
    return {"counts": counts, "resolved_inputs": changes, "input_rows": rows}


def pilot():
    base, births, stage, issued = archive()
    menu = build_menu(base, births)
    cohort = reconstruct_cohort(stage, issued)
    actual = ExactGate(stage + (J,))
    cut = ExactGate(stage)
    return {"held_names": 31, "fixed_stage_sha256": digest(stage + (J,)), "registered_candidates": len(menu),
            "registered_starting_inputs": len(cohort), "intact_start_gate": actual.baseline, "cut_start_gate": cut.baseline}


if __name__ == "__main__":
    print(json.dumps(pilot(), indent=2))
