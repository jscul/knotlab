"""Restart the newly reached marks and apply the checked reservation bound."""

import argparse
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent


def load(path,label):
    spec = spec_from_file_location(label,path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


S = load(HERE/"scan.py","bounded_rank_cut_124")
UPPER = load(S.OLDER/"ranks/upper.py","earlier_rank_reservation")


def restart(candidate, last, raw=False, base=()):
    first = S.FRESH.FixedRank(candidate,3,candidate.paid.output[-1]+1)
    short = first.run()
    if raw and first.first_hit:
        short["first_return"] = S.FRESH.raw_return(base,candidate,first.first_hit)
    if any(Fraction(x) for x in short["fresh_means"][1:3]):
        bound = {"applied":False,"reason":"Positive fresh mean within the initial two-service window."}
    else:
        bound = {"applied":True,**UPPER.examine(candidate,last)}
    return {"exact":short,"reservation":bound}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogue",type=Path,default=HERE/"discovery.json")
    parser.add_argument("--last",type=int,default=1024)
    parser.add_argument("--limit",type=int)
    parser.add_argument("--raw",action="store_true")
    options = parser.parse_args()
    base, catalogue = S.C.seed()
    root = catalogue.entries[0]
    data = json.loads(options.catalogue.read_text())
    new = [r for r in data["candidates"] if r["type"]>=data["baseline_size"]]
    results = {}
    for record in new[:options.limit]:
        value = S.actual_candidate(root,record)
        results[value.number] = restart(value,options.last,options.raw,base)
        bounded = results[value.number]["reservation"]
        print(value.number, bounded.get("through"), file=sys.stderr, flush=True)
    print(json.dumps({"requested_reservation_limit":options.last,"restarts":results},indent=2,default=str))


if __name__=="__main__":
    main()
