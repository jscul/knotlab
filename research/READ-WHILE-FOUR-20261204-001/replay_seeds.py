"""Regenerate the 100 frozen offer streams and compare all 60,000 accepted births."""

from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FAMILY = HERE.name + "-E001_free_overlap"
DATA = ROOT / "artifacts" / HERE.name / FAMILY
sys.path.append(str(ROOT / "experiments" / HERE.name / FAMILY))
from grow_cases import base_laws, origin


def replay(job):
    case, seed, expected_hash = job
    births, counts = origin.generate(base_laws(), "pair", 1, 0.9, seed, 600)
    if len(births) != 600 or counts["failed_intermediate_prefixes"]:
        raise ValueError("the frozen seed did not regenerate its complete legal history")
    if origin.digest(births) != expected_hash:
        raise ValueError(f"accepted birth sequence differed for {case}")
    return case, expected_hash


def main():
    source = DATA / "growth/eligibility.json"
    census = json.loads(source.read_bytes())
    if (len(census["histories"]), census["horizon"], census["old_probability"],
        census["cadence"], census["weighting"]) != (100, 600, 0.9, 1, "W_pair"):
        raise ValueError("the sealed census differs from the design")
    jobs = [(f"h{i:04d}", 202612040500000 + i, census["raw_hashes"][f"h{i:04d}"]["births_sha256"])
            for i in range(100)]
    with ProcessPoolExecutor(max_workers=8) as pool:
        checked = dict(pool.map(replay, jobs))
    result = {"histories_regenerated": len(checked), "accepted_births_compared": len(checked) * 600,
              "census_sha256": origin.file_digest(source), "matched_births_sha256": checked}
    (HERE / "replay_seeds.json").write_text(json.dumps(result, indent=2) + "\n")
    print("Regenerated", len(checked), "ordered histories.")


if __name__ == "__main__":
    main()
