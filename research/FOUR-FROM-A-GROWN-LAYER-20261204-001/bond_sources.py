"""Trace the selected minimum bonds back to sufficient, deletion-minimal sets of earlier laws."""

import json
from pathlib import Path

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "artifacts" / HERE.name / (HERE.name + "-E001_independent_start")


def defining_laws(stage, names, expected_mask):
    width = max(x for law in stage for x in law) + 1
    guards = [width + 1 + i for i in range(len(stage))]
    clauses = []
    for law, guard in zip(stage, guards):
        literals = [x + 1 for x in law]
        clauses.extend(([-guard, *literals], [-guard, *(-x for x in literals)]))
    words = [format(i, "0%db" % len(names)) for i in range(1 << len(names))]
    pins = [[v + 1 if b == "1" else -(v + 1) for v, b in zip(names, w)] for w in words]
    # Each word and its complement have the same status for unsigned NAE laws.
    missing = [i for i in range(len(words) // 2) if not (expected_mask >> i & 1)]
    if not missing:
        raise ValueError("the measured relation has no missing word")
    with Minisat22(bootstrap_with=clauses) as solver:
        necessary = set()
        for i in missing:
            if solver.solve(assumptions=guards + pins[i]):
                raise ValueError("measured missing word has an extension")
            necessary.update(g for g in solver.get_core() if g > width)
        active = sorted(necessary)
        for g in reversed(active.copy()):
            trial = [x for x in active if x != g]
            if all(not solver.solve(assumptions=trial + pins[i]) for i in missing):
                active = trial
        observed = sum(1 << i for i in range(len(words)) if solver.solve(assumptions=active + pins[i]))
        if observed != expected_mask:
            raise ValueError("earlier laws alone do not give the measured relation")
        releases = {}
        for g in active:
            trial = [x for x in active if x != g]
            witness = next((i for i in missing if solver.solve(assumptions=trial + pins[i])), None)
            if witness is None:
                raise ValueError("the proposed explanation is reducible")
            releases[g - width - 1] = words[witness]
    return releases


def main():
    selected = json.loads((DATA / "growth" / "selection.json").read_text())
    distances = json.loads((DATA / "spacing" / "selected.json").read_text())
    stage = selected["pre_use_stage"]
    initial = len(selected["base"])
    results = []
    for pair in distances["pairs"]:
        bond = pair.get("bond")
        if bond is None:
            continue
        names = bond["support"]
        releases = defining_laws(stage, names, int(bond["allowed_mask"], 16))
        laws = []
        for idx, word in sorted(releases.items()):
            source = {"starting_index": idx} if idx < initial else {"birth": idx - initial + 1}
            laws.append({**source, "members": stage[idx], "word_released_from_explanation": word})
        results.append({"support": names, "allowed_mask": bond["allowed_mask"], "sufficient_laws": laws})
    record = {"case": selected["case"], "holder": selected["holder"], "selected_prefix_knots": len(stage),
              "meaning": "Each listed subset projects to the full measured relation. Removing one law from that subset admits the recorded word. Other sufficient subsets can exist in the full stage.",
              "relations": results}
    dest = HERE / "bond_sources.json"
    dest.write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({"relations": len(results), "defining_law_counts": [len(r["sufficient_laws"]) for r in results]}))


if __name__ == "__main__":
    main()
