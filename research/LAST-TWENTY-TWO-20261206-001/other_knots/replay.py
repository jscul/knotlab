"""Literal model replay and independent hash enrollment on the archived terminal lower."""
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path

from pysat.solvers import Glucose4

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent

def load(path):
    with gzip.open(path, "rt") as f:
        return json.load(f)

def valid(state, assignment, rows):
    return all((state >> k) & 1 == v for k, v in assignment.items()) and all(
        len({(state >> i) & 1 for i in row}) == 2 for row in rows
    )

def main():
    data = load(HERE / "receipts.json.gz")
    bank = next((ROOT / "artifacts/SIXTEEN-CAUSES-20261206-001A").glob("*-E001_*"))
    enrollment = load(bank / "enrollment.json.gz")
    scan = load(bank / "scan.json.gz")
    prior = enrollment["prior_frame"]
    path = ROOT / prior["path"]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == prior["sha256"]
    previous = load(path)
    assert previous["base"] == enrollment["base"]
    full = {tuple(p["axes"]) for p in previous["original_projections"] + enrollment["eight_role_original_projections"]
            if p["status"] == "full"}
    names = data["name_order_compact_to_original"]
    physical = [[names[k] for k in row] for row in enrollment["base"]]
    def signed(k, value):
        return names[k]+1 if value else -names[k]-1
    index = {}
    strata = defaultdict(list)
    for entry in enrollment["old_roles"] + enrollment["new_roles"]:
        proof = entry["proof"]
        key = tuple(proof["physical_variant_indices"])
        hidden = {f["hidden"] for p in proof["parents"] for j in p["first_joins"] for f in j["feeds"]}
        measured = set(dict(proof["signed_original_pins"]))
        index[key] = hidden, measured
    for rank, _, a, b, shared, *_ in scan["eligible_pairs"]:
        lh, lm = index[tuple(a)]
        rh, rm = index[tuple(b)]
        hit = any(name in rm for name in lh) or any(name in lm for name in rh)
        digest = hashlib.sha256(f"LAST-TWENTY-TWO-20261206-001|extra-knots|{rank}".encode()).hexdigest()
        strata[hit].append((digest,rank))
    wanted = {(hit,rank) for hit, group in strata.items() for _,rank in sorted(group)[:256]}
    assert len(wanted) == len(data["observations"]) == 512
    assert wanted == {(r["hit"],r["rank"]) for r in data["observations"]}
    constraints = [tuple(s*(n+1) for n in row) for s in (-1,1) for row in physical]
    checks = Counter()
    with Glucose4(bootstrap_with=constraints) as solver:
        for row in data["observations"]:
            separate = [row["left_measured"],row["right_measured"]]
            assert all(tuple(side) in full for side in separate)
            checks["whole_parent_projection_receipts"] += 2
            full16 = row["all_joint_words_on_16"]
            sixteen = [enrollment["base"][i-1] for i in row["active_row_positions"]]
            for sign, w in enumerate(row["signed_extensions"]):
                word = {int(k):v ^ sign for k,v in row["word"].items()}
                assert not solver.solve(assumptions=[signed(k,v) for k,v in word.items()])
                checks["impossible_complete_word_on_full"] += 1
                for side, key in zip(separate, ("left_on_full","right_on_full"),strict=True):
                    assert valid(int(w[key],16),{k:word[k] for k in side},enrollment["base"])
                    checks["parent_extensions_on_full"] += 1
                if full16:
                    assert valid(int(w["joint_on_16"],16),word,sixteen)
                    checks["joint_extensions_after_other_knots_removed"] += 1
    print(json.dumps(dict(enrolled=len(wanted),physical_names=names,checks=dict(checks),source_sha256=prior["sha256"]),indent=2))
if __name__ == "__main__":
    main()
