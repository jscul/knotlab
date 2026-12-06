"""Compare one observed birth 99 with the released third-name alternative on its same payer."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json

from pysat.solvers import Minisat22

import observed
import source
import transition


TARGET=(46,4,44,58)
PAYER=(25,58)
ACTUAL=(25,34,58)
ALTERNATE=(25,46,58)
H=58


def certificate(a,stage,inputs):
    return {hex(u):hex(s) for u,s in sorted(inputs.items()) if a.valid(s,stage)}


def first_forced_34(a,pre,inputs,bit):
    earliest={}
    for age in range(34,99):
        stage=pre[:34+age]
        with Minisat22(bootstrap_with=a.cnf(stage)) as solve:
            for u in sorted(set(inputs)-earliest.keys()):
                pins=a.pins(a.O,a.word(u,a.O))
                source.require(solve.solve(assumptions=pins+a.pins((34,),bit)),"Projected U ceased to exist")
                if not solve.solve(assumptions=pins+a.pins((34,),a.complement(bit))):
                    other=tuple(n for n in stage[-1] if n!=34)
                    source.require(34 in stage[-1] and set(other)<=set(a.O) and
                                   a.word(u,other)==a.complement(bit)*2,"Unexpected first law forcing 34 on U")
                    earliest[u]=age
    source.require(set(earliest)==set(inputs),"Some alleged old 34 fixing was conditional on target values")
    return {str(age):{"written_law":pre[33+age],"originals":list(map(hex,sorted(u for u,t in earliest.items() if t==age)))}
            for age in sorted(set(earliest.values()))}


def run():
    a,tip,cuts,_,_=source.fixed()
    tape,ref=transition.tape(observed.RELEASE,7)
    since=tuple(map(tuple,tape["births"][:33]))
    pre=tip+since
    event=tape["accepted_events"][33]
    source.require(len(pre)==34+98 and event["birth"]==99 and tuple(event["knot"])==ACTUAL and tuple(event["held_pair"])==PAYER
                   and a.digest(pre+(ACTUAL,))==event["stage_sha256"] and [k for k in pre if H in k]==[(25,32,H)],
                   "Wrong actual chronology or participant")
    real,alt=pre+(ACTUAL,),pre+(ALTERNATE,)
    donors=[i for i,k in enumerate(pre) if set(PAYER)<=set(k)]
    source.require(donors==event["payer_roster_indices"] and donors,"The claimed payable pair differs")
    tables={label:a.full_table(stage,TARGET) for label,stage in (("before",pre),("actual",real),("alternate",alt))}
    source.require(tables["before"]==tables["actual"]==list(a.WORDS) and set(a.WORDS)-set(tables["alternate"])=={"1111","0000"},
                   "Signed physical tables differ")
    out={}
    nbits=1+max(max(k) for k in real)
    mask=(1<<nbits)-1
    for w,sw,qw in (("1111","1110","0110"),("0000","0001","1001")):
        b=w[0]
        ob=a.complement(b)
        y=a.pins(TARGET,w)
        before=a.projected(pre,y)
        after=a.projected(real,y)
        after_alt=a.projected(alt,y)
        removed=set(before)-set(after)
        source.require(len(before)==91 and len(after)==70 and len(removed)==21 and not after_alt,"Original totals differ")
        low=a.projected(pre,y+a.pins((34,),ob))
        high=a.projected(pre,y+a.pins((34,),b))
        required=set(high)-set(low)
        source.require(required==removed=={u for u in before if a.word(u,(12,22))==ob*2} and set(after)==set(low),
                       "Two-original conditional readout failed")
        sets={"only_34_opposes_h":set(low)-set(high),"either_34":set(low)&set(high),"only_34_equals_h":required}
        source.require([len(us) for us in sets.values()]==[53,17,21],"Unexpected 34 choice on original cohorts")
        feedback={}
        for key,stage in (("actual",real),("alternate",alt)):
            sibling=a.projected(stage,a.pins(TARGET,a.sibling(w,3)))
            proof=source.full_state_repair(a,pre,stage,y,H,before)
            source.require(set(before)<=set(sibling) and set(before)<=set(a.projected(stage,())),"Original or h sibling lost")
            feedback[key]={"all_pre_use_originals_have_h_sibling":len(before),"originals_erased_among_them":0,"full_state_flip_receipt":proof}
        cuts_t={}
        for role,world in cuts.items():
            c=world+since
            ac=c+(ACTUAL,)
            vc=c+(ALTERNATE,)
            own_axes=source.S if role=="omit_65" else source.R if role=="omit_58" else source.Q
            own_word=sw if role=="omit_65" else qw
            own_bad=source.S_BAD if role=="omit_65" else source.OLD_BAD
            x=a.projected(vc,y)
            incoming=a.projected(c,y)
            z=a.projected(ac,y)
            ret=a.projected(c,y+a.pins(source.S,sw))
            a_real=a.projected(ac,y+a.pins(source.S,sw))
            a_allow=a.projected(ac,y,a.forbid(source.S,source.S_BAD))
            source.require(x.keys()==ret.keys()==a_real.keys() and a_allow and
                           not a.projected(vc,y,a.forbid(own_axes,own_bad)) and
                           not a.projected(vc,y,a.forbid(source.S,source.S_BAD)) and
                           x.keys()==a.projected(vc,y+a.pins(own_axes,own_word)).keys(),
                           "An unrelated return or missing signed original was found")
            # The target itself pins both entries shared by the payer and the fixed 46.
            # Their values make moved 46 kill all allowed S rows, independent of the other old names.
            for candidate,stage in ((z,ac),(x,vc)):
                source.require(all(a.valid(m,stage) for m in candidate.values()),"Bad full witness")
            v=min(x)
            u=min(a_allow)
            cutrow={"before_U":len(incoming),"actual_after_U":len(z),"actual_missing_S_U":len(a_real),
                    "actual_allowed_S_U":len(a_allow),"actual_allowed_S_example":{"U":hex(u),"full":hex(a_allow[u])},
                    "alternate_return_U":certificate(a,vc,x),"aligned_source_word":own_word,
                    "alternate_return_after_old_only_reimposition":0,"alternate_allowed_S_U":0,
                    "alternate_example":{"U":hex(v),"full":hex(x[v]),"S":a.word(x[v],source.S),"older":a.word(x[v],own_axes)}}
            if role in ("omit_65","omit_58"):
                flip_idx=0 if role=="omit_65" else 2
                sibling_word=a.sibling(w,flip_idx)
                alt_mates=a.projected(alt,a.pins(TARGET,sibling_word))
                source.require(set(x)<=set(alt_mates),"An intact same-original mate with retained h/other holder is missing")
                cutrow["all_same_U_same_h_other_holder_mates"]=len(x)
                cutrow["alternate_same_input_mate_example"]={"U":hex(v),"full":hex(alt_mates[v]),"Y":sibling_word}
            cuts_t[role]=cutrow
        examples={}
        for label,us in sets.items():
            u=min(us)
            s=before[u]
            mate=s^(1<<H)
            source.require(a.valid(mate,real) and a.valid(mate,alt) and a.word(mate,TARGET)==a.sibling(w,3),"Bad concrete sibling")
            examples[label]={"U":hex(u),"pre":hex(s),"sibling_only_h_flipped":hex(mate),
                             "actual_post_same_word":None if u not in after else hex(after[u]),
                             "pre_25_32_34":a.word(s,(25,32,34)),"pre_12_22":a.word(u,(12,22))}
        out[w]={"physical_before_Us":list(map(hex,sorted(before))),"physical_actual_survivors":list(map(hex,sorted(after))),
            "physical_alternate_survivors":0,"U_by_feasible_34":{k:list(map(hex,sorted(v))) for k,v in sets.items()},
            "earliest_global_34_fix_on_each_removed_U":first_forced_34(a,pre,removed,b),
            "physical_siblings_and_origins":feedback,"physical_examples":examples,"cuts":cuts_t}
    for role in source.ROLES:
        v=out["1111"]["cuts"][role]; h=out["0000"]["cuts"][role]
        source.require({int(u,16)^a.ORIGINAL_MASK for u in v["alternate_return_U"]}=={int(u,16) for u in h["alternate_return_U"]},
                       "Cut-specific sign reversal mismatch")
        for uh,ss in v["alternate_return_U"].items():
            complement=int(ss,16)^mask
            c=cuts[role]+since+(ALTERNATE,)
            source.require(a.valid(complement,c) and a.word(complement,TARGET)=="0000","Invalid complete opposite-sign restored witness")
    return {"release":observed.RELEASE,"source_sha256":source.TIP_SHA,"group_zero_based":7,"age":99,"pre_SHA":a.digest(pre),
            "actual_SHA":a.digest(real),"alternate_SHA":a.digest(alt),"actual":ACTUAL,"one_authorized_alternate":ALTERNATE,
            "payer":PAYER,"payer_donors_zero_based":donors,"actual_raw_draw":event["raw_draw"],"observed_source":ref,
            "target":TARGET,"physical_tables":tables,"signed":out,
            "gate_scope":"This script checks actual payment at 98, relative states and reimpositions in the physical and four literal histories. The independent options payment census supplies alternate whole-stage and paid-history results.",
            "new_random_draws":0}


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    r=run()
    raw=(json.dumps(r,sort_keys=True,separators=(",",":"))+"\n").encode()
    dest=source.HERE/"birth99.json"
    if args.write and not dest.exists():
        with dest.open("xb") as f: f.write(raw)
    if dest.exists(): source.require(dest.read_bytes()==raw,"Saved signed endpoint receipt differs")
    print("Actual and single same-payer alternate",sha256(raw).hexdigest())
