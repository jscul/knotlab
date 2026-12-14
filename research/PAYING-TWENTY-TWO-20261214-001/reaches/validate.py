"""Check the saved catalogue, named weights and restart coverage."""

import argparse
from collections import Counter
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def read(filename):
    return json.loads((HERE/filename).read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay",action="store_true")
    options = parser.parse_args()
    data = read("discovery.json")
    found = data["candidates"][134:]
    assert [c["type"] for c in data["candidates"]] == list(range(150))
    assert all(len(c["prepayment_names"])==26 for c in found)
    detail = data["discovery"]
    total = detail["totals"]
    paid = Counter()
    for first in detail["first_payments"]:
        assert first["counts"]["named_choices"]==325
        paid.update(first["counts"])
    assert paid==total and len(detail["first_payments"])==75
    assert total["named_choices"]==24375 and total["losing_payments"]==total["reached_payments"]==15780
    assert not total.get("unavailable") and not total.get("refused on omission")
    scopes = detail["by_number_of_inputs_from_first_receipt"]
    assert [scopes[str(k)]["named_choices"] for k in range(3)] == [14250,9000,1125]
    assert [scopes[str(k)].get("reached_payments",0) for k in range(3)] == [9660,6120,0]
    path = Fraction(detail["one_named_route_probability"])
    assert path == Fraction(detail["frozen_named_prefix_probability"])*Fraction(1,399)*Fraction(1,525)
    probabilities = detail["probability_from_35_of_each_type"]
    assert all(Fraction(probabilities[k])==path*total[k] for k in probabilities)
    assert sum(map(Fraction,probabilities.values()))==Fraction(1052,45578964556125)
    receipts = detail["raw_controls"]
    assert set(receipts)==set(map(str,range(134,150)))
    for c in found:
        raw = receipts[str(c["type"])]
        assert raw["family_rows"]==c["correspondence"]
        assert raw["actual"]==["written","refused"] and raw["withheld_35"]==["written","written"]
    ranks = read("ranks.json")["restarts"]
    assert ranks.keys()==receipts.keys()
    for result in ranks.values():
        assert [Fraction(x) for x in result["exact"]["fresh_means"]]==[0,0,0,0]
        up = result["reservation"]
        if up["applied"]:
            assert Fraction(up["largest_upper"])<1
            if up["first_inconclusive"] is not None:
                n,bound = up["first_inconclusive"]
                assert n==up["through"]+1 and Fraction(bound)>=1
            else:
                assert up["through"]==1024
    control = read("exterior.json")
    assert control["cross_distinct_fives"]["withheld_35"]["watch_before_after"] == ["written","refused"]
    assert control["use_original_receipt"]["withheld_35"]["blocked"]["status"] == "unavailable"
    if options.replay:
        spec = spec_from_file_location("reserved_cut_124_full_catalogue",HERE/"scan.py")
        native = module_from_spec(spec)
        spec.loader.exec_module(native)
        base, book = native.FRESH.reload_candidates(data)
        assert len(base)==35 and len(book.entries)==150
    print("Verified all 150 catalogue records, the route probabilities and the 16 restart ledgers.")


if __name__ == "__main__":
    main()
