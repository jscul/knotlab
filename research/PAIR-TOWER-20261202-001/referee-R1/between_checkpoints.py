"""Complete the first-layer yes/no count on histories negative at all saved checkpoints."""
import argparse
import json
from pathlib import Path
from time import perf_counter

from witness_rates import earlier_candidates, indices, RawReadings

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"


def first_missed(record):
    history = [tuple(k) for k in record["final stage"]]
    checkpoints = {r["knots"] for r in record["rows"]}
    checked = 0
    for j in range(1, len(history)+1):
        laws = history[:j]
        n = 1 + max(max(t) for t in laws)
        if n < 9 or j in checkpoints:
            continue
        checked += 1
        candidates = earlier_candidates(n,laws)
        if not candidates:
            continue
        raw = RawReadings(n,laws)
        for blocks in candidates:
            if raw.roster_reason(blocks) == "strict":
                return checked, {"knots":j, "blocks":[list(indices(b)) for b in blocks]}
    return checked,None


def high_bias_crossings(pilot):
    from rates_reader import witness_filtered_triples, screen

    eligible = []
    for path in sorted(OUT.glob("rates_b0.9_*.json")):
        for record in json.loads(path.read_text()):
            checkpoints = {r["knots"] for r in record["rows"]}
            for k in range(1, len(record["final stage"]) + 1):
                stage = record["final stage"][:k]
                held = len(set().union(*map(set,stage)))
                if k not in checkpoints and held >= 27:
                    eligible.append((record["run"], k, held, stage))
    selected = [eligible[0],max(eligible,key=lambda row:row[2])] if pilot else eligible
    rows = []
    for run, k, held, stage in selected:
        start = perf_counter()
        strict, _ = witness_filtered_triples(stage,256)
        found = screen(strict)
        rows.append({"run":run,"knots":k,"distinctions":held,**found,"seconds":round(perf_counter()-start,4)})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot',action='store_true')
    parser.add_argument('--two-layer',action='store_true')
    args = parser.parse_args()
    start = perf_counter()
    if args.two_layer:
        rows = high_bias_crossings(args.pilot)
        print("Seconds",round(perf_counter()-start,3),"new binding events",
              [(row['run'],row['knots']) for row in rows if row.get('binding sets',0)])
        name = "between_high_bias_pilot.json" if args.pilot else "between_high_bias.json"
        (HERE/name).write_text(json.dumps(rows,indent=2)+'\n')
        return
    result = {}
    for b in (0.3,0.6,0.9):
        runs = [r for f in sorted(OUT.glob(f"rates_b{b}_*.json")) for r in json.loads(f.read_text())]
        negatives = [r for r in runs if not r["one layer"]]
        if args.pilot:
            negatives = sorted(negatives,key=lambda r:-r["rows"][-1]["distinctions"])[:2]
        extra = []
        rows = 0
        for r in negatives:
            checked,witness = first_missed(r)
            rows += checked
            if witness:
                extra.append({"run":r["run"],**witness})
        result[str(b)] = {"checkpoint_negative_runs_checked":len(negatives),
                          "intermediate_eligible_prefixes_checked_until_first_hit":rows,
                          "additional_runs":extra,
                          "runs_with_first_layer_at_a_checkpoint":sum(r["one layer"] for r in runs)}
    print("Seconds",round(perf_counter()-start,3), "additional hits",
          {b:len(v["additional_runs"]) for b,v in result.items()})
    if not args.pilot:
        (HERE/'between_checkpoints.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
