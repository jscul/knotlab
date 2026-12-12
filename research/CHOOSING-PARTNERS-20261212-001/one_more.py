"""One extra five-birth round, including the independently proposed local choices."""
from pathlib import Path
import sys
from replay.check import check as replay

sys.path.insert(0, str(Path(__file__).resolve().parent / "local"))
from check import offers

for key, history in replay(4)["reference_histories"].items():
    count = pairs = nominated = 0
    for snap in history["snapshots"]:
        rows = history["final_roster"][:snap["physical_knots"]]
        assert offers(rows) == set(map(tuple, snap["complete_target_orbit"]))
        count += 1
        pairs += snap["partitions_all_available_pairs"]
        nominated += len(snap["complete_target_orbit"])
    print(key, count, len(rows), pairs, nominated)
