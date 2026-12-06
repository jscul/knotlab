"""Verify the 54 saved historical height-four roles and their 33 eligible comparisons."""

from collections import Counter
from itertools import combinations
import json
import sys

from audit import HERE, ROOT, digest, read

sys.path.insert(0, str(ROOT / "research/GROWN-LOWER-SUPPLY-20261206-001/referee"))
from lower_supply import Snapshot, validate_receipt


HISTORICAL = ROOT / "artifacts/ALTERNATE-THINNINGS-20261206-001C/ALTERNATE-THINNINGS-20261206-001C-E001_native4/calibration-screen-h4.json.gz"


def main():
    archived = read(HISTORICAL)
    s = Snapshot({"physical_name_for_original_index":archived["physical_name_for_original_index"], "roster":archived["base"],
                  "roster_sha256":digest(archived["base"]),"physical_roster_sha256":archived["physical_roster_sha256"]})
    counts = Counter()
    bank, masks, checks = archived["retained_eight_roles"], [], []
    try:
        assert len(bank) == 54
        for item in bank:
            proof = item["proof"]
            checked = validate_receipt(s, proof)
            pins = s.pins(proof["signed_original_pins"])
            axes = {v for v,_ in pins}
            assert s.permits(pins) and s.permits(tuple((n,1-b) for n,b in pins))
            assert all(s.permits(tuple(zip(sorted(axes),word,strict=True)))
                       for word in ((tuple((i>>j)&1 for j in range(len(axes)))) for i in range(1<<len(axes))))
            cuts = {i for parent in checked["parents"] for i in parent["cuts"]}
            assert len(cuts) == 8
            masks.append((axes,cuts))
        for (i,(left,a)),(j,(right,b)) in combinations(enumerate(masks),2):
            if len(left&right) != 1:
                counts["wrong_measured_overlap"] += 1
            elif a&b:
                counts["reused_lower_knots"] += 1
            else:
                cover = [r for r in s.roster if set(r) <= left|right]
                assert cover
                assert all(not s.permits(tuple((n,b) for n in cover[0])) for b in (0,1))
                counts["one_measured_shared_and_sixteen_distinct"] += 1
                checks.append({"role_indices":(i,j),"raw_knot_refutation":cover[0]})
    finally:
        s.close()
    saved = archived["sixteen_role_search"]["counts"]
    assert all(saved.get(k,0)==v for k,v in counts.items())
    assert len(checks) == saved["contained_original_knot"] == 33
    result = {"calibration":str(HISTORICAL.relative_to(ROOT)),"eight_cause_bank":len(bank),
              "pair_counts":counts,"all_eligible_projection_certificates":checks}
    (HERE/"calibration_bank.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(counts))


if __name__ == "__main__":
    main()
