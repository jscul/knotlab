"""Count which already held pairs an implied law uses in archived growth histories."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
import sys
import time

HERE = Path(__file__).resolve().parent
SOURCES = {"take":197,"take1_all":59,"take_born":65,"take_v1":65}


def check(name, cap):
    counts = Counter()
    examples = {}
    seen = set()
    with (HERE.parent / "out" / ("run_rates_" + name) / "results.jsonl").open() as rows:
        for raw in rows:
            row = json.loads(raw)
            if row["status"] != "ok" or row["case"] in seen:
                continue
            seen.add(row["case"])
            run = row["result"]
            originally_born = set(map(tuple,run["final born"]))
            held_pairs = set()
            current_birth = None
            extra = []

            def finish():
                if not extra:
                    return
                counts["births laying"] += 1
                reachable = set(held_pairs)
                rest = list(extra)
                while rest:
                    before = len(rest)
                    for law in rest.copy():
                        pairs = set(combinations(law,2))
                        if reachable & pairs:
                            reachable |= pairs
                            rest.remove(law)
                    if len(rest) == before:
                        break
                old = set(held_pairs)
                for law in extra:
                    pairs = set(combinations(law,2))
                    common = len(old & pairs)
                    counts[f"implied laws with {common} of their pairs already offered"] += 1
                    held_pairs.update(pairs)
                    if common < 3:
                        examples.setdefault(str(common), [run["b"],run["run"], current_birth, law])
                if rest:
                    counts["births producing a disconnected prefix"] += 1
                    examples.setdefault("disconnected", [run["b"],run["run"], current_birth,rest])
                extra.clear()

            for t in map(tuple,run["final stage"]):
                if t in originally_born:
                    finish()
                    pairs = set(combinations(t,2))
                    assert not held_pairs or held_pairs & pairs
                    held_pairs |= pairs
                    current_birth = t
                else:
                    extra.append(t)
            finish()
            if len(seen) == cap:
                break
    return {"successful rows in completion order":len(seen),"counts":counts,"examples":examples}


if __name__ == "__main__":
    pilot = "--pilot" in sys.argv
    start = time.monotonic()
    data = {name:check(name, min(cap,10) if pilot else cap) for name,cap in SOURCES.items()}
    output = {"elapsed seconds":round(time.monotonic()-start,3),"readings":data}
    if not pilot:
        (HERE/"pair_support.json").write_text(json.dumps(output,indent=2)+"\n")
    print(json.dumps(output))
