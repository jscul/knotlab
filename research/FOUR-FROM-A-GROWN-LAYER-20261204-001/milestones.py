"""Read the fixed holder at its first appearance and first determination, before the selected use."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FAMILY = HERE.name + "-E001_independent_start"
DATA = ROOT / "artifacts" / HERE.name / FAMILY
sys.path.insert(0, str(ROOT / "experiments" / HERE.name / FAMILY))
from spacing import Stage, all_four


def opposite_outputs(prefix, shared, holder):
    width = 1 + max(holder, max(v for t in prefix for v in t))
    shared = set(shared)
    right = [x + 1 if x in shared else x + 1 + width for x in range(width)]
    left = list(range(1, width + 1))
    clauses = []
    for t in prefix:
        for names in (left, right):
            law = [names[x] for x in t]
            clauses.extend([law, [-v for v in law]])
    with Minisat22(bootstrap_with=clauses) as solver:
        if not solver.solve(assumptions=[left[holder], -right[holder]]):
            return None
        high = {v for v in solver.get_model() if v > 0}
        pair = [sum(1 << x for x in range(width) if m[x] in high) for m in (left, right)]
        if any(((pair[0] ^ pair[1]) >> x) & 1 for x in shared):
            raise ValueError("the comparison disagrees on an input")
        return [hex(v) for v in pair]


def first_determination(base, earlier_births, inputs, holder):
    lo, hi = 0, len(earlier_births)
    if opposite_outputs(base + earlier_births, inputs, holder) is not None:
        raise ValueError("the observed pre-use holder is not fixed by these inputs")
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if opposite_outputs(base + earlier_births[:mid], inputs, holder) is None:
            hi = mid
        else:
            lo = mid
    pair = opposite_outputs(base + earlier_births[:lo], inputs, holder)
    if pair is None or opposite_outputs(base + earlier_births[:hi], inputs, holder) is not None:
        raise ValueError("first determination failed to bracket")
    return {"after_birth": hi, "opposite_outputs_before": pair, "inputs": inputs}


def measure_stage(base, births, holder, i):
    stage = Stage(base + births[:i])
    try:
        names = sorted({v for t in base for v in t})
        by_name = {v: stage.measure(holder, v) for v in names}
        by_knot = [all_four([by_name[v] for v in t]) for t in base]
        return {"after_birth": i, "names": stage.n, "originals": names, "pairs": list(by_name.values()),
                "all_four_knot_indices": [j for j, verdict in enumerate(by_knot) if verdict == "yes"],
                "unresolved_knot_indices": [j for j, verdict in enumerate(by_knot) if verdict not in ("yes", "no")],
                "member_distances": dict(Counter(str(q["lower_distance"]) if q["status"] == "exact"
                                                 else q["status"] for q in by_name.values())),
                "name_order": stage.names, "full_state_hex": [hex(x) for x in stage.reader.states],
                "blockers": [{"support": stage.raw_support(t), "missing_word": w} for t,w in stage.new_blockers.items()]}
    finally:
        stage.reader.close()


def main():
    raw = (DATA / "growth" / "selection.json").read_bytes()
    selection = json.loads(raw)
    base, births, holder = selection["base"], selection["births"], selection["holder"]
    earlier = births[:selection["use"] - 1]
    if base + earlier != selection["pre_use_stage"]:
        raise ValueError("unexpected pre-use stage")
    first = next(i for i,t in enumerate(births,1) if holder in t)
    originals = sorted({v for t in base for v in t})
    all_inputs = first_determination(base, earlier, originals, holder)
    measured_inputs = first_determination(base, earlier, selection["support"], holder)
    indices = sorted({first, all_inputs["after_birth"], measured_inputs["after_birth"]})
    stages = [measure_stage(base, births, holder, i) for i in indices]
    result = {"source_sha256": sha256(raw).hexdigest(), "holder": holder, "first_appears": first,
              "first_determined_on_originals": all_inputs, "first_determined_on_selected_inputs": measured_inputs,
              "scope": "Retrospective timing on this holder; earlier distances alone establish no controlled binding.",
              "stages": stages}
    (HERE / "milestones.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"first": first, "determined_all": all_inputs["after_birth"], "determined_selected": measured_inputs["after_birth"],
                      "stages": [(x["after_birth"], x["member_distances"], x["all_four_knot_indices"], x["unresolved_knot_indices"]) for x in stages]}))


if __name__ == "__main__":
    main()
