"""Independent checks of the two-state tests, archived counterstates and birth-193 truth tables."""
import json
from pathlib import Path

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESULTS = ROOT / "artifacts" / HERE.parent.name / HERE.name
FALLBACK = RESULTS / "birth193"


def plain_states_agree(state1, state2, variables):
    return all(((state1 ^ state2) >> v) & 1 == 0 for v in variables)


def state_allowed(x, knots):
    for knot in knots:
        if len({(x >> n) & 1 for n in knot}) == 1:
            return False
    return True


def validate_witness(hex_pair, knots, shared):
    a, b = (int(h, 16) for h in hex_pair)
    assert plain_states_agree(a, b, shared) and not plain_states_agree(a, b, [37])
    assert state_allowed(a, knots) and state_allowed(b, knots)


def may_differ(knots, shared):
    # Disjoint copies and explicit equality clauses. No selector variables or shared SAT numbering.
    width = 90
    clauses = []
    for knot in knots:
        assert max(knot) < width
        for offset in (0, width):
            lits = tuple(n + 1 + offset for n in knot)
            clauses.extend((lits, tuple(-v for v in lits)))
    for n in shared:
        clauses.extend(((-(n + 1), width + n + 1), (n + 1, -(width + n + 1))))
    with Solver(name="g4", bootstrap_with=clauses) as solver:
        return solver.solve(assumptions=(38, -(38 + width)))


def main():
    c = json.loads((FALLBACK / "cores.json").read_text())
    evidence = json.loads((FALLBACK / "cores_certificates.json").read_text())
    tables = json.loads((FALLBACK / "tables.json").read_text())
    offers = json.loads((FALLBACK / "offers.json").read_text())
    source = json.loads((ROOT / c["source"]).read_text())
    roster = source["base"] + source["births"][:193]
    assert roster == [row["knot"] for row in evidence["roster"]]
    by_name = {}
    for label, result in c["tests"].items():
        equal = result["equal_input_names"]
        saved = evidence["tests"][label]
        count = 0
        full_needed = []
        assert not may_differ(roster, equal) and may_differ(roster[:-1], equal)
        for i in range(len(roster)):
            without = roster[:i] + roster[i + 1:]
            if may_differ(without, equal):
                full_needed.append(i)
                validate_witness(saved["full_stage_single_removal_opposite_pairs"][str(i)], without, equal)
                count += 1
        actual = result["starting_indices_zero_based"] + [32 + j for j in result["births_one_based"]]
        assert full_needed == actual
        assert may_differ([roster[i] for i in full_needed], equal)
        for name, data in saved["inclusion_minimal_cores"].items():
            indices = data["global_rows"]
            assert not may_differ([roster[i] for i in indices], equal)
            for i in indices:
                laws = [roster[j] for j in indices if j != i]
                validate_witness(data["opposite_pairs_after_each_core_row_removal"][str(i)], laws, equal)
                count += 1
        by_name[label] = {"single_deletions_replayed": len(roster), "indispensable": len(actual),
                          "single_and_core_deletion_pairs_checked": count}

    for row in tables["rows"]:
        w = row["inputs"]
        assert set(row["before"]) == {str(x) for x in offers["before_table"].get(w, [])}
        assert set(row["after"]) == {str(x) for x in offers["actual_table"].get(w, [])}
        pair = row["opposite_outputs_on_same_input"]
        if pair is not None:
            good = int(pair["retained_hex"], 16)
            bad = int(pair["rejected_hex"], 16)
            assert state_allowed(good, roster) and state_allowed(bad, roster[:-1])
            assert not state_allowed(bad, roster)
            assert plain_states_agree(good, bad, tables["input_names_in_order"])
            assert not plain_states_agree(good, bad, (37,))
    prior_file = ROOT / c["source"]
    previous_checks = json.loads((prior_file.parent / "independent" / "off_catalogue_final_summary.json").read_text())
    first_binding = next(j for j in previous_checks["joins"] if j["birth"] == 200 and j["case"] == "h0078")
    earlier = c["tests"]["five_inputs"]
    assert first_binding["matched_support"] == earlier["equal_input_names"]
    assert earlier["starting_indices_zero_based"] == first_binding["original_needed_start_indices"]
    introduced = next(i for i, knot in enumerate(source["births"], 1) if 37 in knot)
    orig = len(source["base"]) + introduced - 1
    assert not may_differ(roster[:orig] + roster[orig + 1:], earlier["equal_input_names"])
    result = {"core_checks": by_name, "independently_matching_before_after_rows": len(tables["rows"]),
              "same_indispensable_lower_rows_at_193_and_200": earlier["starting_indices_zero_based"],
              "introducing_birth_of_37": introduced, "deleting_introducing_birth_preserves_determination_at_193": True,
              "gate_and_method_for_offers": offers["all_held_pairs"]["gate_scope"]}
    (FALLBACK / "crosscheck.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result["core_checks"])


if __name__ == "__main__":
    main()
