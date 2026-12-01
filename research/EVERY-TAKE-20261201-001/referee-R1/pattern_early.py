"""Read all previously unmeasured rounds before the first scheduled sign."""

import argparse
from collections import Counter
import json
from pathlib import Path
import resource
from time import perf_counter

from lower import read_stage
from pattern_search import positive_rows
from pattern_states import RawStates, sign_pairs
from replay_growth import replay


def examine(row):
    growth = replay(row)
    first = next(s["round"] for s in row["rounds"] if s.get("sign pairs"))
    reads = []
    for saved in row["rounds"]:
        t = saved["round"]
        if t >= first:
            break
        if "sign pairs" in saved:
            assert saved["sign pairs"] == 0
            continue
        stage = growth.stages[t]
        item = {"round": t, "stage_hash": stage.stage_hash, "distinctions": stage.n_distinctions}
        if stage.n_distinctions < 15:
            item.update({"sign_pairs": 0, "reason": "fewer than 15 distinctions"})
        else:
            t0 = perf_counter()
            found = read_stage(stage.rows, stage.n_start, check_carriers=False)
            pairs = list(sign_pairs(found["triples"]))
            assert len(pairs) == found["sign_pairs"]
            item.update({"strict_triples": len(found["triples"]), "sign_pairs": len(pairs)})
            if pairs:
                # Independently test one sign at each previously unmeasured positive stage.
                pair = pairs[0]
                with RawStates(stage.rows) as states:
                    states.check_pair(pair)
                item["independently_verified_pair"] = pair
            item["seconds"] = round(perf_counter() - t0, 5)
        reads.append(item)
    unmeasured = [r["round"] for r in reads if r["sign_pairs"]]
    return {
        "mode": row["mode"], "census_entry": row["start"], "history": row["history"],
        "first_scheduled": first, "first_actual": min([first, *unmeasured]), "read": reads,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    t0 = perf_counter()
    rows = positive_rows()
    results = []
    for row in rows[:args.limit]:
        result = examine(row)
        results.append(result)
        print("finished", len(results), result["mode"], result["census_entry"], result["history"],
              result["first_scheduled"], result["first_actual"], flush=True)
    reads = [r for case in results for r in case["read"]]
    summary = {
        "scheduled": dict(sorted(Counter(r["first_scheduled"] for r in results).items())),
        "actual": dict(sorted(Counter(r["first_actual"] for r in results).items())),
        "earlier": sum(r["first_actual"] < r["first_scheduled"] for r in results),
        "additional_stages": len(reads),
        "additional_stages_with_room_for_sign": sum(r["distinctions"] >= 15 for r in reads),
        "additional_stages_with_a_sign": sum(r["sign_pairs"] > 0 for r in reads),
        "pairs_on_additional_stages": sum(r["sign_pairs"] for r in reads),
    }
    out = {
        "summary": summary, "histories": results, "seconds": round(perf_counter() - t0, 5),
        "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    args.output.write_text(json.dumps(out, indent=2) + "\n")
    print(summary, out["seconds"], out["peak_rss_kib"])


if __name__ == "__main__":
    main()
