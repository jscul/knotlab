"""Compare the explicit pairs with the independent full-width namings."""
import argparse
from collections import Counter
import json
from pathlib import Path
from time import perf_counter

from pattern import HERE, pair_labels, rows, sign_families


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE/"recount_wide.jsonl.gz")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pilot", action="store_true")
    args=parser.parse_args()
    tic=perf_counter()
    counts=json.loads((HERE/"pattern_counts.json").read_text())
    found={(s["start"],s["round"]):s["pattern"] for s in counts["stages"]}
    totals=Counter()
    by_round=Counter()
    for stage in rows(args.input):
        if stage["form"]!="MN":
            continue
        key=stage["start"],stage["round"]
        if args.pilot and key!=(1565,8):
            continue
        pattern=found.get(key)
        expected=sign_families(pattern) if pattern is not None else set()
        observed=pair_labels([{"blocks":t} for t in stage["triples"]])
        assert observed==expected
        totals["compared_stages"]+=1
        totals["compared_lower_rosters"]+=len(stage["triples"])
        totals["matched_sign_pairs"]+=len(observed)
        totals["matched_positive_stages"]+=bool(observed)
        if observed:
            by_round[key[1]]+=1
    assert totals["compared_stages"]>0
    result=dict(counts=dict(totals),positive_rows_by_round=dict(sorted(by_round.items())),
                runtime_seconds=round(perf_counter()-tic,4))
    args.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result))

if __name__=="__main__":
    main()
