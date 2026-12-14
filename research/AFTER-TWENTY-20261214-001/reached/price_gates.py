"""Check the second-service price gates against each actual marked kind."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from math import comb
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
SPEC = spec_from_file_location("reached_discovery_for_price_gates", HERE/"discover.py")
D = module_from_spec(SPEC)
SPEC.loader.exec_module(D)
C = D.C


def read_actual(root, record):
    parts = root.children
    for index, names in enumerate(record["correspondence"], 1):
        row = C.R.step(f"family {index}", names["paid"], names["issued"][0])
        assert list(row.output) == names["issued"]
        acting = next(p for p in parts if set(row.pair) <= p.names)
        children, losses = D.step_factors(acting, row)
        parts = tuple(p for p in parts if p is not acting)+children
    assert sorted(acting.names) == record["prepayment_names"]
    assert acting.count == record["prepayment_missing_count"] and losses
    return acting


def all_whole(pre):
    old_names = pre.names
    start = max(old_names)+1
    whole,total = 0,0
    for pair,count in C.orbits(pre,pre.transpositions):
        row = C.R.step("gate probe", pair, start)
        children,_ = D.step_factors(pre,row)
        if len(children) == 1:
            whole += count
        total += count
    assert total == comb(len(old_names),2)
    return whole,total


def early(width, whole):
    if width == 22:
        return whole == 171
    if width == 24:
        return whole in (210,153,110,136,96)
    raise ValueError(width)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit",type=int)
    args = parser.parse_args()
    _,book = C.seed()
    root = book.entries[0]
    ledger = json.loads((HERE/"reachable.json").read_text())
    result = {}
    for record in ledger["candidates"]:
        width = len(record["prepayment_names"])
        if width not in (22,24):
            continue
        number = record["type"]
        pre = read_actual(root,record)
        whole,total = all_whole(pre)
        result[number] = {"acting_width":width,"whole_outcomes":whole,
                          "paid_pairs":total,"original_gate":early(width,whole),
                          "extended_gate":early(width,whole) or (width,whole) in {(22,75),(24,60)}}
        if args.limit is not None and len(result) >= args.limit:
            break
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
