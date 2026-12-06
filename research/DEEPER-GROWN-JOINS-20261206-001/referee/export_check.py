"""Signed, native and paid replay of one specified copy after the intact archived seven-name join."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output
import sys

from pysat.solvers import Glucose4

ROOT = Path(__file__).resolve().parents[3]
PREVIOUS = "research/COMPOSE-GROWN-JOINS-20261206-001/referee"
sys.path.insert(0,str(ROOT/PREVIOUS))
from replay import base_input, candidates_for_anchor, fixed, GateFailure, laws, missing, model_original, replay, signed_models
from paid_checks import equal_public_words, matched_lower, matched_old
from top_replay import paid_earlier
from verify_donor import native_cnf

DESIGN = "9c8750b2ab"
AXES = (0,2,11,3,5,7,33)
ORIGINAL = AXES[:-1]+(8,)
AXIS_SIGN = "0001111"
CUTS = (5,10,3,9)
SITES = (3,7,8)
OUTPUTS = (29,32)
FEEDERS = (27,28,30,31)
PHYSICAL = OUTPUTS+FEEDERS+(3,18)
FIRST_COPIED_PAYER = (18,31)
FORMER_READINGS = [((0,11,3,7,29),"00110"),((2,11,5,8,32),"00110"),(ORIGINAL,AXIS_SIGN)]


def complement(word):
    return "".join(str(1-int(bit)) for bit in word)


def read_history():
    path = PREVIOUS+"/top_seven.json"
    data = check_output(["git","show",DESIGN+":"+path],cwd=ROOT)
    digest = sha256(data).hexdigest()
    assert digest=="89a6dadb379935239d0bace373e970d8d41157a81fbcf6296a76375212233229"
    return tuple((tuple(p),third,fresh) for p,third,fresh in json.loads(data)["all_nine_offers"])


def model_under_reimposition(stage,word,spec):
    names,original_exclusion=spec
    clauses=native_cnf(stage)
    for excluded in (original_exclusion,complement(original_exclusion)):
        clauses.append([v+1 if bit=="0" else -v-1 for v,bit in zip(names,excluded,strict=True)])
    pins=[v+1 if bit=="1" else -v-1 for v,bit in zip(AXES,word,strict=True)]
    with Glucose4(bootstrap_with=clauses) as board:
        if not board.solve(assumptions=pins):
            return None
        model=hex(sum(1<<(v-1) for v in board.get_model() if v>0))
    n=int(model,16)
    for signed in clauses:
        assert any(((n>>(abs(v)-1))&1)==(v>0) for v in signed)
    return model


def matched_fresh(prefixes,anchor):
    """Same new measured letter in both arms, with two separately paid private names."""
    rows=[]
    for prefix in prefixes:
        first=max(set().union(*prefix))+1
        assert first==33
        introduced=first+2
        prep=((anchor,first,True),((anchor[0],first),first+1,True))
        true=prep+((FIRST_COPIED_PAYER,introduced,True),)
        neutral=prep+(((first,first+1),introduced,True),)
        real_cash=replay(prefix,true)
        fresh_cash=replay(prefix,neutral)
        encoded=AXES[:-1]+(introduced,)
        tables=equal_public_words(prefix+laws(true),prefix+laws(neutral),prefix+laws(((FIRST_COPIED_PAYER,33,True),)),
                                  prefix,AXES,encoded)
        rows.append({"native_real_and_fresh":[real_cash,fresh_cash],"tables":tables})
    return {"paid":True,"common_anchor":anchor,"arms":rows}


def common_inputs(base,prep):
    pins=fixed(ORIGINAL,AXIS_SIGN[:-1]+"0")
    if prep:
        candidates=signed_models(base,prep,pins)
        available=next((v for w,v in candidates.items() if w in ("01","10")),None)
        assert available is not None
    else:
        available=next(iter(signed_models(base,(8,),pins).values()))
    U=int(available,16)&((1<<27)-1)
    return [U,U^((1<<27)-1)]


def trial(prep):
    base=base_input()
    old=read_history()
    trials=old+(((prep,33,True),) if prep else ())+((FIRST_COPIED_PAYER,33,not bool(prep)),)
    if prep:
        assert tuple(sorted(prep+(8,))) in base
    variants=[("intact",None,base,trials)]
    variants.extend(("source",index,base,trials[:index]+trials[index+1:]) for index in SITES)
    variants.extend(("lower",index,base[:index]+base[index+1:],trials) for index in CUTS)
    originals=common_inputs(base,prep)
    results=[]
    prefixes=[]
    for kind,index,lower,seq in variants:
        prefix=lower+laws(seq[:-1])
        prefixes.append(prefix)
        now=lower+laws(seq)
        table=missing(prefix,now,AXES)
        cash=replay(lower,seq)
        if kind=="intact":
            assert table["lost"]==[AXIS_SIGN,complement(AXIS_SIGN)]
            assert len(table["before"])==128 and table["full_proper_projections"]
        else:
            assert len(table["after"])==128
        comparisons=[]
        for sign,U in zip((AXIS_SIGN,complement(AXIS_SIGN)),originals,strict=True):
            t=int(sign[-1])
            d=1-t
            original_pins=model_original(hex(U))[1]
            pins=fixed(AXES,sign)
            read_before=signed_models(prefix,(33,),original_pins)
            read_after=signed_models(now,(33,),original_pins)
            actual=signed_models(now,PHYSICAL,pins)
            same=signed_models(now,PHYSICAL,pins+original_pins)
            if kind=="intact":
                assert set(read_before)=={"0","1"} and set(read_after)=={str(d)} and not actual
            if kind=="lower":
                role=CUTS.index(index)
                expected=(d,t) if role<2 else (t,d)
                assert actual and not same
                for values,model in actual.items():
                    digits=tuple(map(int,values))
                    assert digits[:2]==expected and digits[6]==t
                    assert digits[2:6]==tuple(t if i==role else d for i in range(4))
                    n=int(model,16)
                    assert len({n>>v&1 for v in base[index]})==1
            if kind=="source":
                expected={3:(d,t),7:(t,d),8:(t,t)}[index]
                assert actual and same
                for values in actual:
                    digits=tuple(map(int,values))
                    assert digits[:2]==expected and digits[6]==t
            relation=None
            if kind=="source":
                spec=FORMER_READINGS[SITES.index(index)]
                relation=model_under_reimposition(now,sign,spec)
                assert (relation is None)==(index==3)
            comparisons.append({"word":sign,"complete_original":hex(U),"g_pre_and_post_at_original":[read_before,read_after],
                                "output_feeder_third_hidden_roles":PHYSICAL,"all_at_word":actual,"at_same_original":same,
                                "after_reimposing_old_registered_source_reading":relation})
        results.append({"kind":kind,"index":index,"cash":cash,"signed":comparisons,"table":table})
    excluded=set(AXES+ORIGINAL+PHYSICAL)|{21,19,22}|set(prep or ())
    comp=[]
    for anchor in candidates_for_anchor(prefixes,excluded,None):
        try:
            final=(matched_old(prefixes,trials[-1],excluded,anchor,True,AXES) if prep else matched_fresh(prefixes,anchor))
            if not final["paid"]:
                continue
            earlier=[paid_earlier(base,trials,i,excluded,anchor,AXES) for i in SITES]
            lower=[matched_lower(base,i,trials,excluded,anchor,True,AXES) for i in CUTS]
            if all(earlier) and all(a["paid"] for a in lower):
                comp=[final,earlier,lower]
                break
        except GateFailure:
            continue
    assert comp,"No common external anchor for all compensated comparisons"
    return {"design":DESIGN,"case":"previously present" if prep else "first exposure",
            "preparation":prep,"copied_original":8,"closing_payer":FIRST_COPIED_PAYER,"all_offers":trials,
            "real_measurement_before_last_write":bool(prep),"case_order":["intact","upper 4","upper 8","upper 9","D5","D10","D3","D9"],
            "word_order":AXES,"original_pairs_mixed_on_common_input":prep,"common_U_by_sign":list(map(hex,originals)),
            "variants":results,"all_eight_matched_top":comp[0],"three_matched_earlier":comp[1],"four_matched_lower":comp[2],
            "common_price_anchor":anchor}


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--prep",nargs=2,type=int)
    args=parser.parse_args()
    print(json.dumps(trial(tuple(args.prep) if args.prep else None),separators=(",",":")))
