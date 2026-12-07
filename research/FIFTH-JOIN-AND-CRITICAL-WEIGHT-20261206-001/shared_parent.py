"""Group the frozen 640-name signed successes by actual physical parent identity."""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEAF = HERE.name + "D"
SOURCE = HERE.parents[1] / "artifacts" / LEAF / (LEAF + "-E001_fifth_level") / "sources/w100-s00-n640-C-topology.json.gz"


def census():
    with gzip.open(SOURCE, "rt") as stream:
        data = json.load(stream)
    qualified = [r for r in data["fifth_signed"] if not r["failed"]]
    right = Counter(r["fourth_indices"][1] for r in qualified)
    left = {r["fourth_indices"][0] for r in qualified}
    return {
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "geometric_route_passes": data["fifth_geometry"]["both_directions"], "signed_rows_checked": len(data["fifth_signed"]),
        "qualified": len(qualified), "different_lefts": len(left),
        "right_frequency": [{"id":i,"eight_cause_sources":data["fourth_role_spellings"][i]["role_ids"],"count":n} for i,n in right.items()],
        "common_original_and_sign": {str(k):n for k,n in Counter(tuple(r["shared"]) for r in qualified).items()},
        "first_four_enrolled_positions":[v["position"] for v in qualified[:4]]
    }


if __name__ == "__main__":
    print(json.dumps(census(),indent=2))
