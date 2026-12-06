"""Price the final copy inside every earlier paid arm of the two exact appendix histories."""

from hashlib import sha256
import json
from pathlib import Path

from export_check import AXES, CUTS, SITES, base_input, candidates_for_anchor, equal_public_words, GateFailure, laws, replay


HERE=Path(__file__).resolve().parent


def sponsors(anchor,pivot):
    return ((anchor,pivot,True),((anchor[0],pivot),pivot+1,True))


def lift(events,pivot):
    move=lambda v:v+2 if v>=pivot else v
    return tuple((tuple(sorted(map(move,p))),move(third),kind) for p,third,kind in events)


def early_inputs(record):
    base=base_input()
    steps=tuple((tuple(p),v,fresh) for p,v,fresh in record["all_offers"])
    anchor=tuple(record["common_price_anchor"])
    for label,index,paid in ([("source",i,a) for i,a in zip(SITES,record["three_matched_earlier"],strict=True)]
                             +[("lower",i,a) for i,a in zip(CUTS,record["four_matched_lower"],strict=True)]):
        if label=="source":
            start=base+laws(steps[:index])
            payer,third,_=steps[index]
            remain=steps[index+1:]
            without=base+laws(steps[:index]+steps[index+1:-1])
        else:
            start=base[:index]+base[index+1:]
            payer=tuple(paid["true_lower_payer"])
            third=paid["true_lower_third"]
            remain=steps
            without=start+laws(steps[:-1])
        pivot=max(set().union(*start))+1
        future=lift(remain,pivot)
        for is_true,inner_pair in [(True,payer),(False,(pivot,pivot+1))]:
            seq=sponsors(anchor,pivot)+((inner_pair,third,False),)+future[:-1]
            replay(start,seq)
            ref=base+laws(steps[:-1]) if is_true else without
            yield {"label":label,"value":index,"true":is_true,"prefix":start+laws(seq),"terminal":future[-1],
                   "literal_before":ref,"literal_after":ref+laws(steps[-1:]),
                   "encoded_axes":tuple(v+2 if v>=pivot else v for v in AXES)}


def check(record):
    prices=list(early_inputs(record))
    excludes={0,2,3,5,7,8,11,18,19,21,22,27,28,29,30,31,32,33}
    excludes.update(record["preparation"] or ())
    for anchor in candidates_for_anchor([p["prefix"] for p in prices],excludes,None):
        receipts=[]
        try:
            for row in prices:
                prefix=row["prefix"]
                pivot=max(set().union(*prefix))+1
                payer,z,fresh=row["terminal"]
                if fresh:
                    assert z==pivot
                effective=z+2 if fresh else z
                encoded=tuple(v+2 if fresh and v>=pivot else v for v in row["encoded_axes"])
                true=sponsors(anchor,pivot)+((payer,effective,fresh),)
                neutral=sponsors(anchor,pivot)+(((pivot,pivot+1),effective,fresh),)
                cash=[replay(prefix,arm) for arm in (true,neutral)]
                tables=equal_public_words(prefix+laws(true),prefix+laws(neutral),
                                          row["literal_after"],row["literal_before"],AXES,encoded)
                receipts.append({k:row[k] for k in ("label","value","true")}|{"real_and_fresh":cash,"tables":tables})
        except GateFailure:
            continue
        return {"number_of_nested_paid_comparisons":len(receipts),"number_of_paid_terminals":2*len(receipts),
                "common_nested_original_anchor":anchor,"receipts":receipts}
    raise ArithmeticError("No common original anchor for nested comparisons")


if __name__=="__main__":
    records={}
    for name in ("export_one","export_two"):
        raw=(HERE/(name+".json")).read_bytes()
        records[name]={"source_sha256":sha256(raw).hexdigest(),"nested":check(json.loads(raw))}
    print(json.dumps(records,separators=(",",":")))
