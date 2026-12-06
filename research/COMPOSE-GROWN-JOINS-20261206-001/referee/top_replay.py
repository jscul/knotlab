"""Independent replay of the registered three-public-name top and its ten-write preparation."""

from argparse import ArgumentParser
import json
from pathlib import Path
import sys

from replay import Source, base_input, candidates_for_anchor, fixed, GateFailure, laws, missing, model_original, replay, signed_models
from paid_checks import check_source, equal_public_words, matched_lower, matched_old


def paid_earlier(origin,steps,index,excluded,anchor,axes):
    """Pay the actual earlier row or a fresh-pair substitute, then replay the actual future."""
    prefix=origin+laws(steps[:index])
    pivot=max(set().union(*prefix))+1
    pair,third,fresh=steps[index]
    assert not fresh and third<pivot
    move=lambda v:v+2 if v>=pivot else v
    future=tuple((tuple(sorted(map(move,p))),move(v),kind) for p,v,kind in steps[index+1:])
    for anchor in candidates_for_anchor((prefix,),excluded,anchor)[:1]:
        sponsors=((anchor,pivot,True),((anchor[0],pivot),pivot+1,True))
        try:
            real_seq=sponsors+((pair,third,False),)+future
            fresh_seq=sponsors+(((pivot,pivot+1),third,False),)+future
            true=replay(prefix,real_seq)
            neutral=replay(prefix,fresh_seq)
        except GateFailure:
            continue
        encoded=tuple(move(v) for v in axes)
        tables=equal_public_words(prefix+laws(real_seq),prefix+laws(fresh_seq),origin+laws(steps),
                                  origin+laws(steps[:index]+steps[index+1:]),axes,encoded)
        return {"anchor":anchor,"retained_site_index":index,"true":true,"neutral":neutral,"actual_public_tables":tables,
                "public_lift":[f"{pivot}=1-bit({anchor[0]})",f"{pivot+1}=1-bit({third})"]}
    return None


def projections_at_original(before,after,outputs,original):
    pins=tuple((i,(original>>i)&1) for i in range(27))
    return [signed_models(stage,outputs,pins) for stage in (before,after)]


def top(receive_shared_private=False,left=None,right=None,payer_side=0,prepare_on=None):
    base=base_input()
    left=left or Source((3,21,7,19),(3,7),(0,11),(5,10))
    right=right or Source((5,22,7 if receive_shared_private else 8,18),
                          (5,7 if receive_shared_private else 8),(2,11),(3,9))
    standalone=[check_source(src) for src in (left,right)]
    sources=left.steps()+right.steps(30)
    which=(left,right)[payer_side]
    third=which.pair_roots[0] if prepare_on is None else prepare_on
    offer=(tuple(sorted((third,(29,32)[payer_side]))),(32,29)[payer_side],False)
    prepare=() if prepare_on is None else ((((27,29),(30,32))[payer_side],third,False),)
    steps=sources+prepare+(offer,)
    axes=tuple(sorted(set(left.external+right.external)))+tuple(sorted(set(left.private+right.private)))
    if prepare_on is not None:
        assert third<27 and third not in axes
        axes+=(third,)
    all_laws=laws(steps)
    indices=left.cuts+right.cuts
    assert len(set(indices))==4 and not set(range(27,30))&set(range(30,33))
    before=base+all_laws[:-1]
    after=base+all_laws
    table=missing(before,after,axes)
    expected="0"*len(set(left.external+right.external))+"1"*(len(axes)-len(set(left.external+right.external)))
    signs=(expected,"".join(str(1-int(x)) for x in expected))
    assert len(table["before"])==2**len(axes) and table["full_proper_projections"] and set(table["lost"])==set(signs)
    source_sites=(3,7)
    excluded=set(axes)|set(left.pair_roots+right.pair_roots)|set().union(*(set(base[i]) for i in indices))
    variants=[("intact",None,base,steps)]
    variants += [("omit_source",s,base,steps[:index]+steps[index+1:]) for s,index in enumerate(source_sites)]
    variants += [("omit_lower",k,base[:i]+base[i+1:],steps) for k,i in enumerate(indices)]
    cases=[]
    earlier=[]
    for kind,role,origin,sequence in variants:
        old=origin+laws(sequence[:-1])
        current=origin+laws(sequence)
        earlier.append(old)
        actual=replay(origin,sequence)
        signed=[]
        for word in signs:
            t=int(word[-1])
            pins=fixed(axes,word)
            allold=signed_models(old,(29,32),pins)
            allnew=signed_models(current,(29,32),pins)
            original,original_values=model_original(next(iter(signed_models(before,(29,32),pins).values())))
            if kind=="intact":
                assert set(allold)=={str(t)*2} and not allnew
            else:
                side=role if kind=="omit_source" else role//2
                desired=(str(1-t)+str(t),str(t)+str(1-t))[side]
                assert set(allnew)=={desired},(kind,role,word,allnew)
                restored=int(allnew[desired],16)
                assert ((restored>>third)&1)==t
                if kind=="omit_lower":
                    require_same=(27,28,30,31)
                    assert tuple((restored>>v)&1 for v in require_same)==tuple(t if i==role else 1-t for i in range(4))
                    assert len({(restored>>v)&1 for v in base[indices[role]]})==1
                else:
                    at_same=signed_models(current,(29,32),pins+original_values)
                    assert set(at_same)=={desired}
            signed.append({"word":word,"actual_preclose_outputs":allold,"actual_retained_top_outputs":allnew,
                           "intact_complete_original":hex(original),
                           "returned_outputs_on_same_complete_original":signed_models(current,(29,32),pins+original_values)})
        cases.append({"kind":kind,"role":role,"cash":actual,"signed":signed,"table":missing(old,current,axes)})
    for anchor in candidates_for_anchor(earlier,excluded,None):
        closing=matched_old(earlier,offer,excluded,anchor,True,axes)
        if not closing["paid"]:
            continue
        earlier_matches=[paid_earlier(base,steps,i,excluded,anchor,axes) for i in source_sites]
        if not all(earlier_matches):
            continue
        lower_matches=[matched_lower(base,i,steps,excluded,anchor,True,axes) for i in indices]
        if all(row["paid"] for row in lower_matches):
            break
    else:
        raise AssertionError("No single original anchor passes the seven upper, two source and four lower matched tests")
    squares=[]
    for U in (511,((1<<27)-1)^511):
        views=projections_at_original(before,after,(29,32),U)
        miss=str((U>>third)&1)*2
        assert len(views[0])==4 and set(views[0])-set(views[1])=={miss}
        squares.append({"complete_original":hex(U),"actual_third":(U>>third)&1,"before_after":views})
    return {"J_source_sha256":standalone[0]["lower_hash"],"source_histories":standalone,"top_payer":offer[0],"top_third_distinction":third,
            ("all_nine_offers" if prepare_on is None else "all_ten_offers"):steps,"six_or_seven_measured_names":axes,"full_table":table,
            "signed_physical_cases":cases,"matched_top":closing,"compensated_source_cuts":earlier_matches,
            "compensated_lower_cuts":lower_matches,"separate_complete_original_four_to_three":squares,
            "same_original_sibling_on_the_top_word":False,"same_original_reason":"all measured top names refer to originals",
            "one_vs_two_common_publics":"one common public in the two source pairs","new_growth_draws":0}


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--shared-private",action="store_true")
    parser.add_argument("--prepare-on",type=int)
    args=parser.parse_args()
    print(json.dumps(top(args.shared_private,prepare_on=args.prepare_on),separators=(",",":")))
