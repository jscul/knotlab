"""Replay the one predeclared change of payer against the sealed third suffix."""
from contextlib import ExitStack
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDY = HERE.parent.name
FAMILY = ROOT / "experiments" / STUDY / (STUDY + "-E001_two_tests")
sys.path.insert(0, str(FAMILY))
import further
import fresh_pair

PLAN = "3beabcf38bd9de531c3ace083cbf651c2e09d737"
SOURCE = "1bf063ebf602413cba3251bb4f72175bc6d577b6"
AXES, LOST = (0, 3, 32, 46), ("0011", "1100")


def run():
    tape = further.OUT / "physical/group-2.json"
    further.check_seal(PLAN, (HERE / "plan.md",))
    further.check_seal(SOURCE, (tape, further.OUT / "readings/group-2.json.gz"))
    origin = further.branches.origin()
    stages = {"actual": origin["stage"], "omit_51": origin["stage"][:-1]}
    book = further.deep.paid.GateBook()
    private = fresh_pair.Control(origin)
    old_steps = further.archived(tape)["accepted_events"][:50]
    assert len(old_steps) == 50
    steps = []
    failed = {}
    changed = None
    for event in old_steps:
        age = event["absolute_birth"]
        law = tuple(event["knot"])
        drawn = tuple(event["held_pair"])
        payer = (6, 19) if age == 75 else drawn
        pre = stages["actual"]
        width = further.mask_of(pre).bit_length()
        arms = {}
        if age == 75:
            assert law == (6, 19, 32) and drawn == (19, 32)
            donors = {str(pair): [i for i,k in enumerate(stages["omit_51"]) if set(pair) <= set(k)]
                      for pair in combinations(law, 2)}
            assert [k for k,v in donors.items() if v] == [str(payer)]
            changed = {"birth": age, "real_knot": law, "drawn": drawn, "alternative": payer,
                       "original_physical_donors": event["payer_roster_indices"], "donors_after_51_omitted": donors}
        for label, roster in stages.items():
            if label in failed:
                continue
            pay = further.deep.paid.funding(roster, law, width, payer)
            gate = book.check(roster + (law,)) if pay["original_pair_retained"] else None
            good = bool(gate and gate["passes"])
            arms[label] = {"funding": pay, "gate": gate, "passes": good}
            if good:
                stages[label] = roster + (law,)
            else:
                failed[label] = age
        assert "actual" not in failed
        altered = dict(event, held_pair=payer, third=next(v for v in law if v not in payer),
                       payer_roster_indices=[i for i,k in enumerate(pre) if set(payer) <= set(k)])
        private.advance(law, altered)
        steps.append({"birth": age, "law": law, "drawn": drawn, "payer_used": payer, "arms": arms,
                      "altered": payer != drawn})
    assert changed and sum(row["altered"] for row in steps) == 1
    end = stages["actual"]
    bare = further.split(end, origin["donor"])
    assert end[-1] == (9,34,46) and steps[-1]["payer_used"] == (9,34)
    cohorts = [further.siblings(end[:-1], end, AXES, w, 3) for w in LOST]
    controls = {k: further.tables(v, AXES, LOST) for k,v in bare.items()}
    restoring = further.returning_inputs(bare["omit_51"], AXES, LOST)
    signed = private.compare(AXES, LOST)
    with ExitStack() as stack:
        before_after = {label: further.read.table_mask(further.read.Projection(stack, roster, further.mask_of(roster)).table(AXES))
                        for label,roster in (("before",end[:-1]),("after",end))}
    row = {"plan": PLAN, "physical_seal": SOURCE, "group": 2, "change": changed, "steps": steps,
           "public_first_failure": failed, "private": private.summary(), "matched_target": signed,
           "masks": before_after, "signed_fixed_input": cohorts, "raw_cuts": controls, "literal_51_restoring_inputs": restoring,
           "ancestry_raw": all(controls[k]["only_R"] and controls[k]["only_Q"] for k in ("MK","D","J"))
                           and all(not controls[k]["restores"] for k in ("M","K")),
           "local_paid": not failed and signed["passes"] and controls["omit_51"]["only_R"] and all(c["passes"] for c in cohorts),
           "unmodified_actual_knots": len(steps), "public_gate_certificates": book.proofs}
    further.write_compressed(HERE / "result.json.gz",row)
    print(row["local_paid"],row["ancestry_raw"],row["public_first_failure"],
          [(k,(v or {}).get("birth")) for k,v in row["private"]["first_refusal"].items()])


if __name__ == "__main__":
    run()
