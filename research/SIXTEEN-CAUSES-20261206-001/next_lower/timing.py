"""Price the archived lower and verify that the existing thinning stopped legally."""
from pathlib import Path
from time import perf_counter
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EARLIER = "GROWN-LOWER-SUPPLY-20261206-001"
sys.path.insert(0,str(ROOT/"research"/EARLIER/"referee"))
import growth


def main():
    start = perf_counter()
    base = growth.base_input()
    units = growth.ordered_units(base)
    pools = growth.candidates(base,units)
    archived = growth.check(2,base,units,pools,None)
    replay_seconds = perf_counter()-start
    raw = json.loads((growth.FOLDER/"growth-2.json").read_text())
    endpoint, = [snapshot for snapshot in raw["snapshots"] if snapshot["target_sizes"] == ["thinned"]]
    names = endpoint["physical_name_for_original_index"]
    rows = [tuple(names[i] for i in row) for row in endpoint["roster"]]
    assert growth.digest(rows) == endpoint["physical_roster_sha256"]
    start = perf_counter()
    solver, bound = growth.bound_test(sorted({row for pool in pools for row in pool}))
    try:
        assert bound(rows,base) and growth.faithful(rows)
        deletable = []
        for i in range(len(rows)):
            other = rows[:i]+rows[i+1:]
            if bound(other,base) and growth.faithful(other):
                deletable.append(i)
    finally:
        solver.delete()
    assert not deletable and archived["retained"] == 292 and len(rows) == 165
    report = {"raw_originals":archived["appearing_before_thinning"],"raw_knots":archived["retained"],
              "terminal_originals":len(names),"terminal_knots":len(rows),"checked_single_deletions":len(rows),
              "legal_next_deletions":deletable,"full_archived_replay_seconds":replay_seconds,
              "terminal_pass_seconds":perf_counter()-start,"archived_source_sha256":archived["stored_sha256"],
              "endpoint_physical_sha256":endpoint["physical_roster_sha256"],"new_lower_histories":0}
    (HERE/"timing.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
