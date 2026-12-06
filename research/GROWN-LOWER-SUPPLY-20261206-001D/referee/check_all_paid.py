"""Independently reconstruct the before and after word set for every paid winner."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import gzip
import hashlib
import json
import sys


HERE = Path(__file__).resolve().parent
EPIC = HERE.parent.name[:-1]
sys.path.insert(0, str(HERE.parents[1] / EPIC))
import verify_native_tops as physical


def verify_one(pack):
    source, signed = pack
    term = source.removesuffix(".json.gz").split("-")
    first, second = map(int, term[-2:])
    row = physical.verify(signed["roster"], first, second, require_full_before=False)
    proof = signed["witness"]
    assert row["before"] == proof["before_count"]
    assert row["after"] == proof["after_count"]
    assert sorted(row["lost"]) == sorted(proof["losses"])
    assert row["canonical"]["is_knot"] and proof["strict_crossed_lowers_verified"]
    return {
        "case": signed["case_id"], "source": source, "roster": row["history"],
        "steps": row["minimum_steps"], "steps_avoiding_shared": row["minimum_without_shared_original"],
        "parents": row["parent_widths"], "before": row["before"], "after": row["after"],
        "new_word_and_complement": row["lost"], "upper_births": len(row["births"]),
    }


if __name__ == "__main__":
    rollup = physical.DATA / "paid_native/rollup.json.gz"
    raw = rollup.read_bytes()
    report = json.loads(gzip.decompress(raw))
    assert report["unreplayed"] == 0 and len(report["wins"]) == 214
    cases = [(key, val) for key, val in report["by_file"].items() if val["disposition"] == "existence_witness"]
    with ProcessPoolExecutor(max_workers=4) as workers:
        verified = list(workers.map(verify_one, cases))
    assert len(verified) == 214
    summary = {
        "count": len(verified), "ledger_sha256": hashlib.sha256(raw).hexdigest(),
        "by_minimum_steps": dict(Counter(c["steps"] for c in verified)),
        "all_minima_unchanged_avoiding_shared": all(c["steps"] == c["steps_avoiding_shared"] for c in verified),
        "checks": "Original paid ledger, two full native projections by a second solver, signed literal and parental omissions, payer history, fixed-original siblings, and the public KnotLab command per case.",
        "cases": verified,
    }
    (HERE / "all_paid_word_tables.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(summary["count"], summary["by_minimum_steps"])
