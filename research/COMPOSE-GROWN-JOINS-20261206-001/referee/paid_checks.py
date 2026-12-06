"""Paid checks on a common physical anchor, extending the frozen initial replay."""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import combinations
import json

from replay import (Source, base_input, candidates_for_anchor, check_source as initial_check, GateFailure,
                    held, laws, replay, shifted, signed_models)

def equal_public_words(true,neutral,physical,omitted,axes,encoded):
    true_words=list(signed_models(true,encoded))
    neutral_words=list(signed_models(neutral,encoded))
    assert true_words==list(signed_models(physical,axes)) and neutral_words==list(signed_models(omitted,axes))
    return {"decoded_axes":axes,"encoded_axes":encoded,"true_public_count":len(true_words),"fresh_public_count":len(neutral_words),
            "true_public_table_sha256":sha256(" ".join(true_words).encode()).hexdigest(),
            "fresh_public_table_sha256":sha256(" ".join(neutral_words).encode()).hexdigest()}


def matched_old(prefixes,real,excluded,preferred=None,only=False,axes=()):
    anchors=candidates_for_anchor(prefixes,excluded,preferred)
    for anchor in anchors[:1] if only else anchors:
        trials=[]
        try:
            for prefix in prefixes:
                new=max(set().union(*prefix))+1
                sponsor=((anchor,new,True),((anchor[0],new),new+1,True))
                real_seq=sponsor+(real,)
                fresh_seq=sponsor+(((new,new+1),real[1],False),)
                true=replay(prefix,real_seq)
                neutral=replay(prefix,fresh_seq)
                row={"true":true,"neutral":neutral}
                if axes:
                    row["decoded_tables"]=equal_public_words(prefix+laws(real_seq),prefix+laws(fresh_seq),prefix+laws((real,)),prefix,axes,axes)
                trials.append(row)
        except GateFailure:
            continue
        return {"paid":True,"common_anchor":anchor,"arms":trials,
                "projection_lift":"first private = opposite first anchor; second private = opposite real offered third"}
    return {"paid":False}


def matched_lower(base,index,steps,excluded,prefer=None,only=False,axes=()):
    origin=base[:index]+base[index+1:]
    row=base[index]
    payers=sorted(held(origin).intersection(combinations(row,2)))
    anchors=candidates_for_anchor((origin,),excluded,prefer)
    for anchor in anchors[:1] if only else anchors:
        for payer in payers:
            third,=set(row)-set(payer)
            sponsor=((anchor,27,True),((anchor[0],27),28,True))
            future=shifted(steps,2)
            try:
                real_seq=sponsor+((payer,third,False),)+future
                fresh_seq=sponsor+(((27,28),third,False),)+future
                true=replay(origin,real_seq)
                neutral=replay(origin,fresh_seq)
            except GateFailure:
                continue
            result={"paid":True,"anchor":anchor,"true_lower_payer":payer,"true_lower_third":third,
                    "true":true,"neutral":neutral,"public_lift":[f"27=1-bit({anchor[0]})",f"28=1-bit({third})"]}
            if axes:
                encoded=tuple(v+2 if v>=27 else v for v in axes)
                result["decoded_tables"]=equal_public_words(origin+laws(real_seq),origin+laws(fresh_seq),base+laws(steps),
                                                           origin+laws(steps),axes,encoded)
            return result
    return {"paid":False,"remaining_original_donors":payers}



def check_source(spec):
    record=initial_check(spec)
    base=base_input()
    steps=spec.steps()
    axes=spec.external+spec.private+(29,)
    bases=(base,*(base[:i]+base[i+1:] for i in spec.cuts))
    stages=[origin+laws(steps[:-1]) for origin in bases]
    excluded=set(axes)|set(spec.pair_roots)|set().union(*(set(base[i]) for i in spec.cuts))
    for anchor in candidates_for_anchor(stages,excluded,spec.anchor):
        closing=matched_old(stages,steps[-1],excluded,anchor,True,axes)
        if not closing["paid"]:
            continue
        lower=[matched_lower(base,i,steps,excluded,anchor,True,axes) for i in spec.cuts]
        if all(row["paid"] for row in lower):
            return record | {"closing_matched":closing,"lower_matched":lower}
    raise AssertionError("No common original anchor passes all true/fresh source and lower controls")

if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--roots",nargs=4,type=int,default=(2,20,5,22),metavar=("u","h","v","j"))
    parser.add_argument("--private",nargs=2,type=int,default=(2,5))
    parser.add_argument("--public",nargs="+",type=int,default=(1,10))
    parser.add_argument("--cuts",nargs=2,type=int,default=(6,7))
    parser.add_argument("--anchor",nargs=2,type=int)
    args=parser.parse_args()
    spec=Source(tuple(args.roots),tuple(args.private),tuple(args.public),tuple(args.cuts),
                tuple(args.anchor) if args.anchor is not None else None)
    print(json.dumps(check_source(spec),separators=(",",":")))
