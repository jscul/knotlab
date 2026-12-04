"""Post-selection check of whether any starting knot could have all three members at distance four."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FAMILY = HERE.name + "-E001_independent_start"
DATA = ROOT / "artifacts" / HERE.name / FAMILY
sys.path.insert(0, str(ROOT / "experiments" / HERE.name / FAMILY))
from spacing import Stage, all_four


def main():
    raw = (DATA / "growth" / "selection.json").read_bytes()
    selection = json.loads(raw)
    primary = json.loads((DATA / "spacing" / "selected.json").read_text())
    if sha256(raw).hexdigest() != primary["selection_sha256"]:
        raise ValueError("primary measurement does not match the sealed case")
    prefix = selection["base"] + selection["births"][:selection["use"] - 1]
    if prefix != selection["pre_use_stage"]:
        raise ValueError("wrong pre-use stage")
    stage = Stage(prefix)
    try:
        holder = selection["holder"]
        original = sorted({v for t in selection["base"] for v in t})
        pairs = {v: stage.measure(holder, v) for v in original}
        for old in primary["pairs"]:
            new = pairs[old["member"]]
            if (old["lower_distance"], old["upper_distance"]) != (new["lower_distance"], new["upper_distance"]):
                raise ValueError("recomputed minimum disagrees on a primary pair")
        decisions = [{"index": i, "members": t, "all_four": all_four([pairs[v] for v in t])}
                     for i, t in enumerate(selection["base"])]
        record = {"scope": "Post-selection diagnostic, all starting knots at the same intact pre-use stage, ignoring whether deletion released the binding.",
                  "case": selection["case"], "holder": holder, "selection_sha256": sha256(raw).hexdigest(),
                  "counts_by_exact_distance": dict(Counter(row["lower_distance"] for row in pairs.values()
                                                            if row["status"] == "exact")),
                  "counts_by_whole_knot": dict(Counter(d["all_four"] for d in decisions)),
                  "lower_knots": decisions, "pairs": list(pairs.values()),
                  "name_order": stage.names, "full_state_hex": [hex(x) for x in stage.reader.states],
                  "constrained_subsets": [{"support": stage.raw_support(t), "missing_word": w}
                                          for t, w in sorted(stage.new_blockers.items())]}
    finally:
        stage.reader.close()
    (HERE / "whole_start.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({k: record[k] for k in ("counts_by_exact_distance", "counts_by_whole_knot")}))


if __name__ == "__main__":
    main()
