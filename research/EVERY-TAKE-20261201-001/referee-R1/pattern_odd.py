"""Look for one sign missed by every scheduled read on the 21 known positive starts."""

import argparse
import json
from pathlib import Path
import resource
from time import perf_counter, process_time

from lower import read_stage
from pattern_search import positive_rows
from pattern_states import RawStates, sign_pairs
from replay_growth import iter_saved, replay


ODD = (5, 7, 9, 11)
SCHEDULED = (4, 6, 8, 10, 12)


def candidates():
    starts = {row["start"] for row in positive_rows()}
    ordered_arms = ("W1", "ROUTES")
    result = []
    for row in iter_saved(ordered_arms):
        if row["start"] not in starts or "rounds" not in row:
            continue
        measured = [s for s in row["rounds"] if s["round"] in SCHEDULED]
        if measured and all(s.get("sign pairs") == 0 for s in measured):
            result.append(row)
    return sorted(result, key=lambda r: (r["start"], ordered_arms.index(r["mode"]), r["history"]))


def positive(stage, rosters):
    pairs = list(sign_pairs(rosters))
    with RawStates(stage.rows) as states:
        states.check_pair(pairs[0])
    return len(pairs), pairs[0]


def read(stage):
    if stage.n_distinctions < 15:
        return {"sign_pairs": 0, "triples": ()}
    return read_stage(stage.rows, stage.n_start, check_carriers=False)


def complete_witness(row, growth, t, found, previously, pair):
    timeline, verified = [], {}
    for current, stage in growth.stages.items():
        result = previously.get(current)
        if result is None:
            result = read(stage)
        if current in SCHEDULED:
            assert result["sign_pairs"] == 0
        if result["sign_pairs"]:
            count, example = positive(stage, result["triples"])
            assert count == result["sign_pairs"]
            verified[current] = example
        timeline.append({"round": current, "sign_pairs": result["sign_pairs"],
                         "stage_hash": stage.stage_hash, "distinctions": stage.n_distinctions,
                         "knots": len(stage.rows)})
    return {"mode": row["mode"], "census_entry": row["start"], "history": row["history"],
            "first_hit_searched_order": t, "sign_pairs_at_that_round": found["sign_pairs"],
            "pair": pair, "complete_timeline": timeline, "verified_examples": verified}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--max-distinctions", type=int, default=40)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    t0, cpu0 = perf_counter(), process_time()
    rows = candidates()
    attempts, above_size = [], []
    witness = None
    stop = "end of list"
    for row in rows[:args.limit]:
        growth = replay(row)
        old = {}
        for t in ODD:
            if t not in growth.stages:
                continue
            # Check the stated 15 CPU minute cap between stages of the fixed order.
            if process_time() - cpu0 >= 15 * 60:
                stop = "CPU cap at a completed stage"
                break
            stage = growth.stages[t]
            if stage.n_distinctions > args.max_distinctions:
                above_size.append([row["start"], row["mode"], row["history"], t, stage.n_distinctions])
                continue
            found = read(stage)
            old[t] = found
            attempts.append([row["start"], row["mode"], row["history"], t, found["sign_pairs"]])
            if found["sign_pairs"]:
                count, pair = positive(stage, found["triples"])
                assert count == found["sign_pairs"]
                witness = complete_witness(row, growth, t, found, old, pair)
                stop = "first verified sign absent on every scheduled read"
                break
        if witness or stop == "CPU cap at a completed stage":
            break
    if not witness and stop == "end of list" and args.limit is not None and args.limit < len(rows):
        stop = "pilot prefix"
    out = {"eligible_draws": len(rows), "order": "ascending census entry, W1 then ROUTES, ascending draw, rounds 5/7/9/11",
           "maximum_distinctions_in_witness_search": args.max_distinctions,
           "stages_passed_over_for_size": len(above_size), "outside_size": above_size,
           "tested_stages": len(attempts), "tested_draws_with_odd_round": len({tuple(a[:3]) for a in attempts}),
           "stop": stop, "witness": witness, "attempts": attempts,
           "seconds": round(perf_counter()-t0,5), "cpu_seconds": round(process_time()-cpu0,5),
           "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    args.output.write_text(json.dumps(out, indent=2) + "\n")
    print({k:v for k,v in out.items() if k not in ("attempts", "outside_size", "witness")})
    if witness:
        print([(item["round"], item["sign_pairs"]) for item in witness["complete_timeline"]])


if __name__ == "__main__":
    main()
