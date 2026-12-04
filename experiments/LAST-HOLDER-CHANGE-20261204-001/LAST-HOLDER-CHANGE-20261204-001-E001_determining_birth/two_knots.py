"""Replay birth 336 and birth 364 separately and together at two specified prefixes."""

from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
import json

from original_inputs import ADDED, HOLDER, ORIGINALS, OUT as INPUTS, ROOT, SOURCE, clauses_for, rosters, symmetry_half
from pysat.solvers import Minisat22


def classify(laws, half):
    result = {}
    all_input_bits = (1 << len(ORIGINALS)) - 1
    with Minisat22(bootstrap_with=clauses_for(laws)) as solver:
        for word in half:
            pins = [i + 1 if (word >> i) & 1 else -(i + 1) for i in ORIGINALS]
            signs = sum(1 << sign for sign, lit in enumerate((-HOLDER - 1, HOLDER + 1))
                        if solver.solve(assumptions=pins + [lit]))
            if signs:
                result[word] = signs
                result[word ^ all_input_bits] = ((signs & 1) << 1) | (signs >> 1)
    return result


def main():
    base, _ = rosters()
    births = json.loads(SOURCE.read_bytes())["births"]
    half = symmetry_half(base)
    enabling = births[335]
    if enabling != [40, 52, 123]:
        raise ValueError("incorrect neighboring determining law")
    reader_path = ROOT / "experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births/growth.py"
    spec = spec_from_file_location("joint_replay_gate", reader_path)
    gate = module_from_spec(spec)
    spec.loader.exec_module(gate)
    prefixes = [(335, base + births[:335]), (363, base + births[:335] + births[336:363])]
    result = {}
    for step, common in prefixes:
        baseline = classify(common, half)
        old_ambiguous = {w for w, mask in baseline.items() if mask == 3}
        first_law = enabling
        for label, extras in (("neither", []), ("336", [first_law]), ("364", [ADDED]), ("both", [first_law, ADDED])):
            mask = classify(common + extras, half) if extras else baseline
            if not all(value & baseline[word] == value for word, value in mask.items()):
                raise ValueError("an added law introduced a previously impossible sign")
            outcomes = Counter(mask.get(w, 0) for w in old_ambiguous)
            result[f"{step}_{label}"] = {
                "common_prefix_through": step, "added_relative_to_common": label,
                "common_omits_336": True, "possible_original_inputs": len(mask),
                "ambiguous_original_inputs": sorted(w for w, sign in mask.items() if sign == 3),
                "surviving_ambiguous_count": outcomes[3], "formerly_ambiguous_resolved": outcomes[1] + outcomes[2],
                "formerly_ambiguous_lost": outcomes[0], "formerly_unique_lost": len(baseline) - len(mask) - outcomes[0],
            }
            if step == 335:
                result[f"{step}_{label}"]["stage_passes_registered_gate"] = bool(gate.faithful(common + extras))
    output = INPUTS.parent / "timing/two_knots.json"
    output.write_text(json.dumps({"enabling_birth": enabling, "determining_birth": ADDED,
                                 "scope": "Single-law and joint counterfactuals on the same actual recorded history. The common stage for 363 retains every earlier birth except 336.", "panels": result}, indent=2) + "\n")
    print([(k, len(row["ambiguous_original_inputs"]), row["formerly_ambiguous_resolved"],
            row["formerly_ambiguous_lost"], row.get("stage_passes_registered_gate")) for k, row in result.items()])


if __name__ == "__main__":
    main()
