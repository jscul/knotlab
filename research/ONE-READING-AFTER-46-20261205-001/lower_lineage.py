"""Follow individual starting-knot necessity on three actual growth points."""
from itertools import product
import json
from pathlib import Path
import subprocess
from pysat.solvers import Glucose3


ROOT = Path(__file__).resolve().parents[2]
PARENT = "FROM-UNSELECTED-LAYERS-20261205-001"
MOTHER = "FREE-FROM-BIRTH-24-20261205-001"
CURRENT = Path(__file__).resolve().parent.name
ARCHIVE = "0408e5ca0902bee45e9ebd83af0bdee48f8135af"
SCIENCE = "f65e70a10d694aef47c40fed98da8658ddb66b1d"
WORDS = ["".join(row) for row in product("01", repeat=4)]


def get(study, file, seal):
    path = f"artifacts/{study}/{study}-E001_free/{file}"
    return json.loads(subprocess.check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT))


def table(laws, axes):
    constraints = [[sign * (i + 1) for i in knot] for knot in laws for sign in (1, -1)]
    with Glucose3(bootstrap_with=constraints) as solver:
        return [w for w in WORDS if solver.solve(assumptions=[(v+1)*(1 if bit=="1" else -1)
                                                               for v,bit in zip(axes,w,strict=True)])]


def main():
    base = get(PARENT, "donors/group-2.json", ARCHIVE)["base"]
    parts = [get(PARENT, "formation/group-2.json", ARCHIVE),
             get(MOTHER, "streams/stream-6/K.json", ARCHIVE),
             get(CURRENT, "streams/stream-5/physical.json", SCIENCE)]
    births = [knot for part in parts for knot in part["births"]]
    events = [event for part in parts for event in part["accepted_events"]]
    rows = []
    for age, axes in [(24,(3,4,18,25)),(46,(3,4,29,25)),(77,(3,4,29,50))]:
        stage = base + births[:age]
        before, after = table(stage[:-1], axes), table(stage, axes)
        assert len(before) == 16 and len(after) == 14
        affected = []
        for index, lower in enumerate(base):
            opened = table(stage[:index] + stage[index+1:], axes)
            assert set(after) <= set(opened)
            if opened != after:
                assert opened == WORDS
                affected.append({"index_from_zero":index, "knot":lower})
        rows.append({"birth":age,"new_knot":stage[-1],"axes":axes,"absent":sorted(set(WORDS)-set(after)),
                     "single_lower_deletions_tested":len(base), "full_projection_restored_by":affected})
    alone = [base[21], births[45], births[76]]
    assert set(table(alone,(3,4,29,50))) == set(WORDS)-{"0111","1000"}
    assert all(table(alone[:i] + alone[i+1:], (3,4,29,50)) == WORDS for i in range(3))
    payments = []
    for age in (32,46,77):
        event = events[age-1]
        older = base + births[:age-1]
        payers = [i for i,knot in enumerate(older) if set(event["held_pair"]) <= set(knot)]
        assert payers == event["payer_roster_indices"] and len(payers) == 1
        index = payers[0]
        payments.append({"birth":age,"knot":event["knot"],"pair":event["held_pair"],
                         "sole_sponsor_knot":older[index], "sponsor_upper_birth":index-len(base)+1 if index>=len(base) else None})
    assert [p["sponsor_upper_birth"] for p in payments] == [None,32,32]
    return {"fresh_tape_seal":SCIENCE,"archived_prefix_seal":ARCHIVE,"fresh_draws_for_check":0,"stages":rows,
            "only_three_knot_reading":table(alone,(3,4,29,50)), "recorded_payments":payments}


if __name__ == "__main__":
    print(json.dumps(main(),indent=2))
