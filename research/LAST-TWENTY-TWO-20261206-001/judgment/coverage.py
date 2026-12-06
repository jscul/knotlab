"""Join the exact predecessor coverage to checked, grade-specific discoveries."""
from pathlib import Path
import gzip
import hashlib
import json

ROOT = Path(__file__).resolve().parents[3]
STUDY = "LAST-TWENTY-TWO-20261206-001"

def read(path):
    if path.suffix == ".gz":
        with gzip.open(path, "rt") as stream:
            return json.load(stream)
    return json.loads(path.read_text())

def main():
    previous = ROOT / "research/ALTERNATE-THINNINGS-20261206-001/next/coverage.json"
    referee = ROOT / "research" / (STUDY+"P") / "compulsory.json.gz"
    selector = next((ROOT / "proofs" / (STUDY+"Q")).glob("*/recheck.json"))
    union = read(previous)
    parents = read(referee)
    clauses = read(selector)
    expected = set(union["unresolved_fixed_source_ranks"])
    original_open = set(union["unresolved_original_fullness_ranks"])
    actual = {row["eligible_rank"] for row in parents["rows"]}
    confirmed = {row["rank"] for row in clauses["case_checks"]
                 if row["status"] == "selector_unsat" and row["fixed_source_independent_unsat"]}
    assert clauses["independently_verified_RUP_proofs"] == clauses["fixed_source_exclusions"] == 22
    assert actual == confirmed == expected and expected <= original_open
    source_free = {row["eligible_rank"] for row in parents["rows"] if row["original"]}
    source_free.update(clauses["coarse_only_exclusions_on_same_transcript"])
    assert source_free <= expected
    result = dict(
        input_sha256={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in [previous,referee,selector]},
        case_unit="One physical parent spelling, identified by eligible rank among the first 50,000.",
        paid_original_previously_excluded=union["first_50000_excluded_with_same_source_roles"],
        newly_excluded_same_source=sorted(confirmed),
        now_excluded_same_source=union["first_50000_excluded_with_same_source_roles"]+len(confirmed),
        fixed_source_undecided=sorted(expected-confirmed),
        cause_and_coarse_newly_excluded_in_two_independent_receipts=sorted(source_free),
        earlier_coarse_exclusions=union["first_50000_excluded_from_target_original_fullness"],
        cause_and_coarse_lower_bound_from_these_receipts=50000-len(original_open-source_free),
        scope="Every removal order from the same 292 physical knots. The coarse-only count given here is a lower bound.",
    )
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__=="__main__":
    main()
