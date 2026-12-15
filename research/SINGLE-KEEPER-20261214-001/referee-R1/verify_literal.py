"""Check the literal rule reduction and compare all small closed-set readings."""
import argparse
from itertools import product
import json
from time import perf_counter

from literal_reverse import HERE, LiteralDiagram, SEED, full_predicate_check, run

def local_check():
    d = LiteralDiagram()
    primitive = d.primitive(SEED)
    cases = 0
    for u in range(64):
        legal = [(x, y) for x,y in product(range(2),repeat=2)
                 if d.allows(primitive,(u << 2) | x | (y << 1))]
        allowed_parity = 1 ^ (u.bit_count() % 2)
        backward = {(x, x ^ allowed_parity) for x in range(2)}
        for before_parity in range(2):
            old = [(x,x ^ before_parity) for x in range(2)]
            for subset in range(4):
                missing = {p for i,p in enumerate(old) if subset & (1 << i)}
                projected_missing = all(p in missing for p in legal)
                assert projected_missing == (u not in (0,63) and backward <= missing)
                cases += 1
    return cases

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot",action="store_true")
    args = ap.parse_args()
    started = perf_counter()
    local = local_check()
    primary = {}
    for seed in (80,81):
        data = json.loads((HERE / f"tape_{seed}.json").read_bytes())
        primary[seed] = full_predicate_check(data["pairs"][:16])
    small = json.loads((HERE / "small_results.json").read_bytes())["events"]
    checks = []
    for event in small[:3] if args.pilot else small:
        for s in event["all_subsets"]:
            if "queries" not in s:
                continue
            pairs = [r["pair"] for r in s["queries"]]
            data = {"pairs":event["ordered_pairs"], "losses":pairs, "seed":event["seed"]}
            result = run(data,set(s["omitted"]))
            flags = {}
            for stage in ("before","after"):
                flags[stage] = [r["meets"] for r in result[stage]["queries"][1:]]
                assert flags[stage] == [r[f"{stage}_meets"] for r in s["queries"]]
            checks.append({"seed":event["seed"],"birth":event["birth"],"omitted":s["omitted"],
                           "pairs":pairs,**flags})
    receipt = {"primitive_slice_checks":local,"full_predicates_compared_to_direct_bdd":primary,
               "small_closed_tapes_checked":len(checks),"small_checks":checks,
               "seconds":round(perf_counter()-started,3)}
    if not args.pilot:
        (HERE / "literal_validation.json").write_text(json.dumps(receipt,indent=1)+"\n")
    print({k:v for k,v in receipt.items() if k!="small_checks"})

if __name__ == "__main__":
    main()
