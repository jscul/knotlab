"""An exterior wait that ends odd support without consuming the old receipt."""

from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = spec_from_file_location("cut_124_exterior_control",HERE/"scan.py")
S = module_from_spec(SPEC)
SPEC.loader.exec_module(S)
C = S.C


def control(base,tail,watch,inputs,label,prior):
    row = C.R.step(label,inputs,tail[-1].output[-1]+1)
    # Place this service between the two local payments. Keep every
    # input and issued name of both local payments fixed.
    changed = base+tail[:-1]+(row,tail[-1])
    actual = C.CHECK.raw_tape(changed)
    alternate = C.CHECK.raw_tape(changed,("f",))
    assert actual[1] is None
    actual_walk = C.CHECK.raw_comparison(actual,len(changed),watch)["watch_before_after"]
    assert actual_walk == ["written","refused"]
    comparison = C.CHECK.raw_comparison(alternate,len(changed),watch)
    family_probability = prior*Fraction(2,42*15)*Fraction(2,46*25)
    return {"named_inserted_exterior_payment":C.serial(row),"inputs_fixed_in_both_local_payments":True,
            "actual":actual_walk,"withheld_35":comparison,
            "named_path_probability":family_probability}


def main():
    ledger = json.loads((HERE/"discovery.json").read_text())
    record = next(item for item in ledger["candidates"] if item["type"]>=ledger["baseline_size"])
    tail = S.record_rows(record)
    assert len(tail)==7
    _,_,watch = record["replacing_witnesses"][0]
    base,book = C.seed()
    root = book.entries[0]
    sixteen = next(p for p in root.children if len(p.names)==16)
    smaller = [group for group in sixteen.transpositions if len(group)==5]
    assert len(smaller)==2
    charged = ledger["discovery"]
    prefix = Fraction(charged["frozen_named_prefix_probability"])*Fraction(charged["first_pair_probability"])
    a = control(base,tail,watch,(smaller[0][0],smaller[1][0]),"cross the exterior fives",prefix)
    assert a["withheld_35"]["watch_before_after"]==["written","refused"], a
    b = control(base,tail,watch,root.paid.output[:2],"use the earlier receipt",prefix)
    assert b["withheld_35"]["blocked"]["status"]=="unavailable"
    print(json.dumps({"reference_type":record["type"],"watched_survivors":watch,
                      "cross_distinct_fives":a,"use_original_receipt":b},indent=2,default=str))


if __name__=="__main__":
    main()
