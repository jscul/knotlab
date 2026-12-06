"""Calibrate the dynamic exact reader on the two closed four-grown refusals."""

import sys

from pilot394 import ROOT, output
from third394 import examine_menu
from relations370 import read_at, require


A = "GROWN-RECURSION-20261205-001A"
SEAL = "47e9b9bc00743268ea4eabe4e521611ef6acf05d"
sys.path.append(str(ROOT / f"research/{A}/independent"))
from origin391 import origin
from source391 import ALIGNED, READINGS, T_WORDS


def calibrated():
    case = origin()
    measured = {"axes": {k: v[0] for k, v in READINGS.items()}, "words": T_WORDS, "alignment": ALIGNED, "slot": 1,
                "h1": 46, "h2": 58}
    rename = {"bare_Y": "omit_use_two", "framed_Y_true": "fresh_true_use_two", "framed_Y_neutral": "fresh_null_use_two",
              "bare_X": "omit_mark", "framed_X_true": "fresh_true_mark", "framed_X_neutral": "fresh_null_mark"}
    data = []
    for group, age, h, siblings in ((6, 112, 63, 107), (7, 104, 60, 113)):
        loc = f"artifacts/{A}/{A}-E001_free/streams/stream-{group}/physical.json"
        tape = read_at(SEAL, loc)
        stage = case["stage"]
        roots = {rename.get(k, k): a.clone() for k, a in case["roots"].items()}
        earlier = tape["accepted_events"][:age - 100]
        for event in earlier:
            law, pair = tuple(event["knot"]), tuple(event["held_pair"])
            require(all(a.write(event["birth"], law, pair, exact=True)["passes"] for a in roots.values()),
                    "A closed archive pilot needs an unpaid comparator")
            stage += (law,)
        check = examine_menu(stage, roots, measured, h, tip_birth=age)
        law = (3, 4, h)
        raw, = check["pure_signed"][law]
        require(raw["raw_strongest"] and not check["paid"] and
                all(v["intact_siblings"]["same_original_all_other_names_fixed"] == siblings for v in raw["signed"].values()),
                "The independent third-level formulas do not retain the known archive negative with literal signed positives")
        reasons = [r for r in check["refused"] if r["offer"][0] == law]
        require(reasons and all(not r["payments"]["physical"] for r in reasons), "An old constrained ternary gate became legal")
        data.append({"stream": group, "birth": age, "reused": h, "raw": law, "count_per_signed_sibling": siblings,
                     "physical_payments": reasons, "licensed_offer_present": False, "test_scope": loc})
    return data


if __name__ == "__main__":
    print(output("six_calibration_referee.json", {"archive": SEAL, "new_draws": 0, "archive_cases": calibrated()}))
