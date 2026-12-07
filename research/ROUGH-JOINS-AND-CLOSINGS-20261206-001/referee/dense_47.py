"""Read the three same-size predecessors on the immutable dense 47-name history."""

import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1] / "GROWN-LOWER-SUPPLY-20261206-001D"))
import trace_referee as original


def run():
    physical, names, case, winner, seed, files = original.inputs()
    proposal=winner["proposal"]
    result={}
    for age in (138,139,140):
        s=original.Lower(physical[:age], names)
        tape=s.offers(proposal["tape"])
        stage=original.stage_after(s.base,tape)
        axes=s.names_from_51(proposal["axes"])
        before=original.table(stage[:-1], axes)
        after=original.table(stage, axes)
        result[age]={"originals":s.n, "lower_knots":len(s.base), "lower_sha256":original.digest(s.base),
                     "before":sum(before), "after":sum(after), "absent":original.absent(after,len(axes))}
    actual=original.audit_age(physical, names, case, winner, 140, False)
    assert [entry["after"] for entry in result.values()] == [2048,2048,2046]
    assert actual["counts"]["matched_forks"] == 99
    return {"fixed_seed":seed, "physical_sources":files,"three_same_size_prefixes":result,
            "all_paid_controls_at_140":actual["counts"],
            "necessary_last_lower":original.earliest_bound(physical,names,case,proposal)}


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
