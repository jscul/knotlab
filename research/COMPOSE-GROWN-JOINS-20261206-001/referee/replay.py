"""Independent literal replay of a specified first joining on the fixed J lower."""

from argparse import ArgumentParser
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from subprocess import check_output
import sys


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT / "research/CHANGING-READINGS-20261206-001K/independent"))
from audit import J_PATH, J_SEAL, SOURCE_HASH, replay, signed_models
from verify_donor import GateFailure, gate


@dataclass(frozen=True)
class Source:
    pair_roots: tuple
    private: tuple
    external: tuple
    cuts: tuple
    anchor: tuple | None = None

    def steps(self, first=27):
        u,h,v,j = self.pair_roots
        a,b,o = range(first,first+3)
        return ((tuple(sorted((u,h))),a,True),(tuple(sorted((v,j))),b,True),
                (tuple(sorted((u,a))),o,True),(tuple(sorted((a,o))),b,False))


def base_input():
    raw=check_output(["git","show",J_SEAL+":"+J_PATH],cwd=ROOT)
    assert sha256(raw).hexdigest()==SOURCE_HASH
    return tuple(tuple(law) for law in json.loads(raw)["base"])


def laws(steps):
    return tuple(tuple(sorted((*pair,third))) for pair,third,_ in steps)


def fixed(names, word):
    return tuple(zip(names,map(int,word),strict=True))


def model_original(model):
    value=int(model,16)&((1<<27)-1)
    return value,tuple((i,(value>>i)&1) for i in range(27))


def missing(before,after,axes):
    pre=signed_models(before,axes)
    post=signed_models(after,axes)
    lost=sorted(set(pre)-set(post))
    proper=[len({w[:i]+w[i+1:] for w in post}) for i in range(len(axes))]
    return {"before":list(pre),"after":list(post),"lost":lost,"one_name_forgotten_counts":proper,
            "full_proper_projections":all(n==2**(len(axes)-1) for n in proper)}


def held(stage):
    return {pair for k in stage for pair in combinations(k,2)}


def shifted(steps,new_count):
    move=lambda v:v+new_count if v>=27 else v
    return tuple((tuple(sorted(map(move,pair))),move(third),fresh) for pair,third,fresh in steps)


def candidates_for_anchor(bases,excluded,preferred):
    eligible=sorted(pair for pair in set.intersection(*(held(stage) for stage in bases))
                    if max(pair)<27 and set(pair).isdisjoint(excluded))
    if preferred is not None:
        assert preferred in eligible
        eligible.remove(preferred)
        eligible.insert(0,preferred)
    return eligible


def matched_old(prefixes,real,excluded,preferred=None):
    for anchor in candidates_for_anchor(prefixes,excluded,preferred):
        trials=[]
        try:
            for prefix in prefixes:
                new=max(set().union(*prefix))+1
                sponsor=((anchor,new,True),((anchor[0],new),new+1,True))
                true=replay(prefix,sponsor+(real,))
                neutral=replay(prefix,sponsor+(((new,new+1),real[1],False),))
                trials.append({"true":true,"neutral":neutral})
        except GateFailure:
            continue
        return {"paid":True,"common_anchor":anchor,"arms":trials,
                "projection_lift":"first private = opposite first anchor; second private = opposite real offered third"}
    return {"paid":False}


def matched_lower(base,index,steps,excluded,prefer=None):
    origin=base[:index]+base[index+1:]
    row=base[index]
    payers=sorted(held(origin).intersection(combinations(row,2)))
    for anchor in candidates_for_anchor((origin,),excluded,prefer):
        for payer in payers:
            third,=set(row)-set(payer)
            sponsor=((anchor,27,True),((anchor[0],27),28,True))
            future=shifted(steps,2)
            try:
                true=replay(origin,sponsor+((payer,third,False),)+future)
                neutral=replay(origin,sponsor+(((27,28),third,False),)+future)
            except GateFailure:
                continue
            return {"paid":True,"anchor":anchor,"true_lower_payer":payer,"true_lower_third":third,
                    "true":true,"neutral":neutral,"public_lift":[f"27=1-bit({anchor[0]})",f"28=1-bit({third})"]}
    return {"paid":False,"remaining_original_donors":payers}


def check_source(spec):
    base=base_input()
    steps=spec.steps()
    upper=laws(steps)
    u,h,v,j=spec.pair_roots
    assert len({u,h,v,j})==4
    assert spec.private[0] in (u,h) and spec.private[1] in (v,j)
    assert set(spec.external).isdisjoint(spec.pair_roots) and set(spec.cuts) <= set(range(len(base))) and len(set(spec.cuts))==2
    axes=spec.external+spec.private+(29,)
    bases=(base,*(base[:c]+base[c+1:] for c in spec.cuts))
    stages=[origin+upper[:-1] for origin in bases]
    tables=[missing(pre,pre+upper[-1:],axes) for pre in stages]
    assert tables[0]["full_proper_projections"] and tables[0]["lost"]
    chosen=next(w for w in tables[0]["lost"] if w[0]=="0")
    signs=(chosen,"".join("1" if c=="0" else "0" for c in chosen))
    assert all(w in tables[1]["after"] and w in tables[2]["after"] for w in signs)
    source_laws=(upper[0:1]+upper[2:3],upper[1:2])
    first_part,second_part=steps[0:1]+steps[2:3],steps[1:2]
    assert not set().union(*source_laws[0]) & set().union(*source_laws[1])
    arms=[]
    for role,(origin,pre) in enumerate(zip(bases,stages,strict=True)):
        after=pre+upper[-1:]
        retained=replay(origin,steps)
        isolated=[replay(origin,first_part),replay(origin,second_part)]
        case={"omitted":None if role==0 else base[spec.cuts[role-1]],"full_replay":retained,
              "isolated_replays":isolated,"table":tables[role],"signs":[]}
        for word in signs:
            pins=dict(fixed(axes,word))
            bad=pins[29]
            wanted=1-bad
            pair=(27,28)
            branches=[]
            for side in (0,1):
                own=spec.external+(spec.private[side],29)
                models=signed_models(origin+source_laws[side],(pair[side],),tuple((name,pins[name]) for name in own))
                expected={str(bad)} if role!=side+1 else {"0","1"}
                assert set(models)==expected,(role,side,word,models)
                branches.append(models)
            common=tuple(pins.items())
            joint_pre=signed_models(pre,pair,common)
            joint_post=signed_models(after,pair,common)
            if role==0:
                assert set(joint_pre)=={str(bad)*2} and not joint_post
            else:
                expected=str(wanted)+str(bad) if role==1 else str(bad)+str(wanted)
                assert set(joint_post)=={expected}
                assert all(len({(int(model,16)>>v)&1 for v in base[spec.cuts[role-1]]})==1 for model in joint_post.values())
            orig,all_orig=model_original(next(iter(joint_pre.values())))
            hold=tuple((n,bit) for n,bit in common if n!=29)
            before_output=signed_models(pre,(29,),hold+all_orig)
            after_output=signed_models(after,(29,),hold+all_orig)
            if role==0:
                assert set(before_output)=={"0","1"} and set(after_output)=={str(wanted)}
                surviving_model=int(after_output[str(wanted)],16)
                assert ((surviving_model>>u)&1)==wanted
            case["signs"].append({"word":word,"own_and_cross_isolated_operands":branches,"preclose_operand_pairs":joint_pre,
                                  "postclose_operand_pairs":joint_post,"complete_original_hex":hex(orig),
                                  "both_source_omission_values_and_intact_output_on_that_original":[before_output,after_output]})
        arms.append(case)
    excluded=set(axes)|set(spec.pair_roots)|set().union(*(set(base[i]) for i in spec.cuts))
    closing_control=matched_old(stages,steps[-1],excluded,spec.anchor)
    assert closing_control["paid"]
    lower_controls=[matched_lower(base,i,steps,excluded) for i in spec.cuts]
    assert all(row["paid"] for row in lower_controls)
    return {"source_commit":J_SEAL,"lower_hash":SOURCE_HASH,"steps":steps,"axes":axes,"private_inputs":spec.private,
            "public_input_names":spec.external,"lower_indices":spec.cuts,"both_original_cuts":[base[i] for i in spec.cuts],
            "legal_same_sign_payer_for_top":(u,29),"actual_closing_payer":steps[-1][0],
            "signed_words":signs,"cases":arms,"closing_matched":closing_control,"lower_matched":lower_controls}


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
