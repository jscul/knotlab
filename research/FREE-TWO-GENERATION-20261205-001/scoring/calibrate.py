"""Exercise the generalized scorer on immutable positive and ancestry-only offers."""

import gzip
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCOPE = HERE.parent.name
ARCHIVE = "BOTH-GENERATIONS-AT-71-20261205-001"
PROOF = ROOT / "research" / ARCHIVE / "independent"
SEALED = "08cdc3ecfe4549e20f4367bcb6035cbe66310157"
PATH = ROOT / "experiments" / SCOPE / f"{SCOPE}-E001_free/score.py"
spec = spec_from_file_location("_calibration_free_scoring", PATH)
score = module_from_spec(spec)
spec.loader.exec_module(score)

for filename in ("audit377.py", "prefix377.py"):
    local = PROOF / filename
    old = subprocess.check_output(["git", "show", f"{SEALED}:{local.relative_to(ROOT)}"], cwd=ROOT)
    if local.read_bytes() != old:
        raise ValueError(f"The calibration checker changed: {local}")
sys.path.insert(0, str(PROOF))
try:
    from audit377 import ARM_NAMES, attest_payers, compare_paid, known_prefix, score_law
    from prefix377 import Q, Q_EXCLUDED, R, R_EXCLUDED, previous
finally:
    sys.path.pop(0)


class FrozenControls:
    def __init__(self, physical, cuts, controls):
        self.physical, self.cuts, self.controls = physical, cuts, controls
        self.paid = None

    def advance(self, birth, law, offer):
        self.law = law
        self.paid = attest_payers(self.physical, self.controls, law, tuple(offer["held_pair"]))
        return {"arms": {ARM_NAMES.get(k, k): row for k, row in self.paid.items()}}

    def snapshot(self):
        return {"first_failures": {k: r["first_refusal"] for k, r in self.paid.items() if r["first_refusal"]},
                "raw": {ARM_NAMES.get(k, k): laws + (self.law,) for k, laws in self.cuts.items()}}

    def prove(self, _snapshot, axes, words):
        panel, = [r for r in score_law(self.physical, self.cuts, self.law) if r["axes"] == axes and r["lost"] == words]
        covered = all(step["passes"] for step in self.paid.values())
        return {"paid_coverage": covered, "paid_both": covered and panel["raw_both"], "exact_16_to_14": panel["exact_shape"],
                "raw_local": panel["head_restoration"], "raw_ancestral": panel["ancestor_restoration"],
                "paid_local": covered and panel["head_restoration"], "paid_ancestral": covered and panel["ancestor_restoration"],
                "signed_tables": compare_paid(self.physical, self.controls, self.law, panel, self.paid)}


def main():
    start = perf_counter()
    physical, cuts, controls, _, ref, _ = known_prefix()
    tape, tape_ref = previous.git_record(SEALED, str((PROOF / "replay_through_134.json.gz").relative_to(ROOT)))
    base, births = physical[:-71], physical[-71:]
    source = {"Q": Q, "Q_words": Q_EXCLUDED, "R": R, "R_words": R_EXCLUDED, "M": 22, "K": 30,
              "J": 16, "D_index": 5, "N": births[50], "birth": 51, "g": 32}
    checks = []
    for rank in (126, 134):
        specified = tape["tested"][rank-1]
        law, pair = tuple(specified["knot"]), tuple(specified["payer"])
        h, = set(law) - set(pair)
        check = score.Scorer({"base": base, "births": births, "stage": physical, "source": source}, FrozenControls(physical, cuts, controls))
        offer = {"absolute_birth": 72, "held_pair": pair, "third": h, "stage_sha256": previous.stamp(physical + (law,))}
        verdict = check.observe(72, law, physical + (law,), offer=offer)
        retained = check.receipts()
        exact_rows = [r for r in retained["losses"] if r["holder"] == 46]
        original = {x["slot"]: x for x in specified["readings"] if x["exact_shape"]}
        for row in exact_rows:
            existing = original[row["slot"]]
            assert (row["raw_local"], row["raw_ancestral"], row["primary"]) == (existing["raw_local"], existing["raw_ancestral"], existing["qualifies"])
            assert [x["cohort"] for x in row["intact_originals"]] == [existing["original_support"][w]["support"] for w in row["words"]]
        assert len(exact_rows) == 2 and bool(verdict) == (rank == 134)
        if verdict:
            row, = [z for z in exact_rows if z["primary"]]
            assert row["holder_birth"] == 71 and row["holder_born_after_mark"] and verdict["slot"] == 3
            assert {key: [word["count"] for word in values.values()] for key, values in row["returning_original_inputs"].items()} == {
                "omit_51": [14, 14], "omit_M_K": [20, 20], "omit_D": [20, 20], "omit_J": [20, 20]}
        checks.append({"rank": rank, "verdict": verdict, "exact": [
            {"slot": r["slot"], "words": r["words"], "intact": [t["cohort"] for t in r["intact_originals"]],
             "raw_local": r["raw_local"], "raw_ancestral": r["raw_ancestral"], "both_paid": r["both_paid"]} for r in exact_rows]})
    receipt = {"archived_prefix": ref, "registered_offer_receipt": tape_ref, "checks": checks, "elapsed_s": perf_counter() - start}
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
