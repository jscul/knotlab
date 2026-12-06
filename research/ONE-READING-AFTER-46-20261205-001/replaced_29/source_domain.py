"""Retrospectively locate where birth-46-returning originals disappeared."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from boundary import ORIGINALS, archive, model, pins, read_inputs, values


HERE = Path(__file__).resolve().parent


def run():
    blob = (HERE / "result.json").read_bytes()
    result = json.loads(blob)
    chron, _, _, _, _, _ = read_inputs()
    at45, at46 = chron[45], chron[46]
    cases = []
    with model(at45) as earlier, model(at46) as source:
        for group in result["groups"]:
            tape, ref = archive(group["physical"]["path"], result["release"])
            assert ref == group["physical"]
            suffix = tuple(map(tuple, tape["births"]))
            for row in group["result"]["candidates"]:
                before = at46 + suffix[:row["birth"] - 47]
                counts = {}
                with model(before) as before_use:
                    for sign, data in row["fixed_original"].items():
                        counts[sign] = Counter()
                        for item in data["rows"]:
                            constants = pins(ORIGINALS, values(item["original"], ORIGINALS))
                            at45_held, at46_held, pre_held = (solver.solve(assumptions=constants)
                                                              for solver in (earlier, source, before_use))
                            at_target = bool(item["intact_by_29_then_h"])
                            assert at45_held and at_target <= pre_held <= at46_held
                            label = ("intact_through_target" if at_target else "lost_at_target" if pre_held else
                                     "lost_after_46_before_target" if at46_held else "lost_at_46")
                            counts[sign][label] += 1
                assert counts[row["signs"][0]] == counts[row["signs"][1]]
                cases.append({"group": group["group"], "birth": row["birth"], "holder": row["holder"], "by_sign": counts})
    return {"primary_boundary_receipt_sha256": sha256(blob).hexdigest(), "retrospective_original_domain": cases, "new_draws": 0}


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, separators=(",", ":")))
