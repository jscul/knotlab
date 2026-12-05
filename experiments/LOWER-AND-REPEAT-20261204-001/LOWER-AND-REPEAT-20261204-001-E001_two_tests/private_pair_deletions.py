"""Pair the source-layer two-knot omissions with the first matched private roster."""

from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from pysat.solvers import Glucose4

from all_lower_diagnostic import (
    FAMILY, HISTORY_DIGEST, HOLDER, ORIGINALS, ROOT, SOURCE, TICKET, allowed_state,
    clauses, input_pins, literal, violated,
)


OUT = ROOT / "artifacts" / TICKET / FAMILY
CONTROL = OUT / "lower" / "controls"


def load(path):
    return json.loads(path.read_bytes())


def first_matched_control(rank):
    descriptor = load(CONTROL / f"support-{rank:02d}.json")
    for arm in descriptor["arms"]:
        if arm["matched"]:
            selected = load(CONTROL / arm["file"])
            assert selected["matched"] and all(selected["conditions"].values())
            core = load(CONTROL / selected["core_file"])
            return arm["file"], selected, core
    return None


def compare(record, diagnostic, order, rank):
    match = first_matched_control(rank)
    if match is None:
        return {"order": order, "matched_control": False}
    arm_name, arm, core = match
    rows = [r for r in diagnostic["cases"] if r["order"] == order]
    assert len(rows) == 2 and all(row["retained_originals"] == arm["support"] for row in rows)
    lower = record["base"]
    context = record["births"][:-1] if arm["context"] == "full pre-use context" else []
    assert len(context) == arm["retained_original_births"]
    before = context + core["private_laws"] + ([arm["sponsor"]] if arm["sponsor"] else [])
    private_join = core["private_ports"][1:]
    assert private_join == arm["joined_private_names"]
    width = max(max(law) for law in lower + before + [private_join]) + 1
    switches = [width + 1 + i for i in range(len(lower))]
    formula = list(clauses(before))
    for law, switch in zip(lower, switches):
        formula.extend([-switch] + clause for clause in clauses([law]))
    observations = []
    lifted = []
    with (Glucose4(bootstrap_with=formula) as pre,
          Glucose4(bootstrap_with=formula + list(clauses([private_join]))) as post):
        for pair in combinations(range(len(lower)), 2):
            selectors = [-sw if i in pair else sw for i, sw in enumerate(switches)]
            outcome_masks = []
            for original, row in zip(ORIGINALS, rows):
                pins = selectors + input_pins(arm["support"], original)
                outcome_masks.append(sum(1 << sign for sign in (0, 1)
                                         if post.solve(assumptions=pins + [literal(HOLDER, sign)])))
                for item in row["all_minimum_pairs"]:
                    if tuple(item["indices"]) != pair:
                        continue
                    state = int(item["state"], 16)
                    assert (state >> HOLDER) & 1 == row["losing_sign"]
                    assert tuple(i for i, law in enumerate(lower) if violated(law, state)) == pair
                    assert all(not violated(law, state) for law in record["births"])
                    raw_pins = [literal(j, (state >> j) & 1) for j in range(record["terminal_names"])]
                    extension = allowed_state(pre, selectors + raw_pins, width)
                    excluded_after = not post.solve(assumptions=selectors + raw_pins)
                    if extension is not None:
                        assert extension & ((1 << record["terminal_names"]) - 1) == state
                        assert not any(violated(law, extension) for law in before)
                    lifted.append({"omitted_original_indices": pair, "original_target_bin": hex(original),
                                   "released_full_original_word": item["original_word"], "actual_state": item["state"],
                                   "private_pre_extension": hex(extension) if extension is not None else None,
                                   "private_post_excluded": excluded_after})
            observations.append([*pair, *outcome_masks])
    assert len(observations) == 496
    positives = [v[:2] for v in observations if v[2:] != [1, 2]]
    passed = not positives and all(row["private_pre_extension"] and row["private_post_excluded"] for row in lifted)
    return {"order": order, "support": arm["support"], "selected_private_arm": arm_name,
            "private_arm_sha256": sha256((CONTROL / arm_name).read_bytes()).hexdigest(),
            "context": arm["context"], "private_laws": len(core["private_laws"]), "private_join": private_join,
            "matched_control": True, "all_496_pair_results": observations, "private_releasing_pairs": positives,
            "actual_released_states_checked": len(lifted), "release_state_matches": lifted,
            "double_omission_comparison_passed": passed}


def main():
    assert sha256(SOURCE.read_bytes()).hexdigest() == HISTORY_DIGEST
    source = load(SOURCE)
    diagonal = OUT / "all_lower_diagnostic.json"
    diagnostic = load(diagonal)
    results = [compare(source, diagnostic, order, rank) for rank, order in ((46, "ascending"), (47, "descending"))]
    out = {"actual_source_sha256": HISTORY_DIGEST, "diagnostic_sha256": sha256(diagonal.read_bytes()).hexdigest(),
           "selection": "First legal private control per final support, in the registered order, before considering any two-knot result.",
           "comparisons": results}
    (OUT / "private_pair_deletions.json").write_text(json.dumps(out, indent=2) + "\n")
    for row in results:
        print(row["order"], row.get("selected_private_arm"), row.get("private_releasing_pairs"),
              row.get("actual_released_states_checked"), row.get("double_omission_comparison_passed"))


if __name__ == "__main__":
    main()
