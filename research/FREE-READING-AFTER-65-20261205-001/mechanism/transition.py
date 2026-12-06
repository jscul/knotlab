"""Read a named transition from an explicitly released B389 tape; never propose a law."""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from subprocess import check_output

from pysat.solvers import Minisat22

import source


ROLES=("intact",)+source.ROLES
BITS=tuple("".join(v) for v in product("01",repeat=2))


def tape(revision,group):
    if len(revision)!=40 or any(c not in "0123456789abcdef" for c in revision):
        raise ValueError("A complete released Git revision is required")
    ticket=source.HERE.parent.name
    path=Path("artifacts")/ticket/f"{ticket}-E001_free"/"streams"/f"stream-{group}"/"physical.json"
    raw=check_output(["git","show",f"{revision}:{path}"],cwd=source.ROOT)
    data=json.loads(raw)
    source.require(data["group"]==group and data["birth_offset"]==65,"Unrecognized tape")
    return data,{"revision":revision,"path":str(path),"sha256":sha256(raw).hexdigest()}


def side(a,stage,axes,word,source_word,partners):
    y=a.pins(axes,word)
    result={}
    solver_data=(("S_missing",a.pins(source.S,source_word),()),
                 ("S_allowed",(),a.forbid(source.S,source.S_BAD)))
    for label,units,extra in solver_data:
        with Minisat22(bootstrap_with=a.cnf(stage)+list(extra)) as solver:
            feasible={}
            for bits in BITS:
                model=a.state(solver,y+units+a.pins(partners,bits),stage,extra)
                if model is not None:
                    feasible[bits]=hex(model)
            result[label]=feasible
    return result


def availability(a,worlds,births,holder,first,last,orientation):
    changes=[]
    previous=None
    for k in range(first,last+1):
        rows={}
        with_intact=worlds["intact"]+births[:k-65]
        with Minisat22(bootstrap_with=a.cnf(with_intact)) as physical:
            for role in source.ROLES:
                cut=worlds[role]+births[:k-65]
                by_bit={}
                for value in ("0","1"):
                    source_units=a.pins(source.S,orientation)+a.pins((holder,),value)
                    cohort=a.projected(cut,source_units)
                    row={"restoring_originals":len(cohort)}
                    if role in ("omit_65","omit_58"):
                        reverse=0 if role=="omit_65" else 2
                        opposite=a.sibling(orientation,reverse)
                        mate_units=a.pins(source.S,opposite)+a.pins((holder,),value)
                        counted=sum(physical.solve(assumptions=mate_units+a.pins(a.O,a.word(u,a.O))) for u in cohort)
                        row["originals_with_intact_mate_same_h_and_other_holder"]=counted
                    by_bit[value]=row
                rows[role]=by_bit
        common={v for v in "01" if all(r[v]["restoring_originals"] for r in rows.values())}
        strong=[v for v in sorted(common) if rows["omit_65"][v]["originals_with_intact_mate_same_h_and_other_holder"]]
        older_strong=[v for v in strong if rows["omit_58"][v]["originals_with_intact_mate_same_h_and_other_holder"]]
        result={"source_cohorts":rows,"common_h_values":sorted(common),"with_required_65_mate":strong,
                "also_with_optional_58_mate":older_strong}
        if result!=previous:
            changes.append({"birth":k,"actual_knot":None if k==65 else births[k-66],"values":result})
            previous=result
    return changes


def run(revision,group,age,h,swapped,word):
    a,tip,cuts,_,_=source.fixed()
    real,reference=tape(revision,group)
    births=tuple(map(tuple,real["births"][:age-65]))
    source.require(len(births)==age-65 and 66<=age<=real["terminal_absolute_birth"],"Unreached target")
    actual_events=real["accepted_events"][:age-65]
    for j,(law,event) in enumerate(zip(births,actual_events,strict=True),66):
        source.require(event["birth"]==j and tuple(event["knot"])==law and
                       a.digest(tip+births[:j-65])==event["stage_sha256"],"Mismatched actual prefix")
    j=source.S.index(swapped)
    source.require(j in (1,3) and len(word)==4 and set(word)<={"0","1"},"Unregistered retained names")
    axes=tuple(h if index==j else n for index,n in enumerate(source.S))
    keep=tuple(n for n in source.S if n!=swapped)
    old=next((s for s in source.S_BAD if all(s[i]==word[i] for i in range(4) if i!=j)),None)
    source.require(old is not None,"Target sign already has no compatible source sector")
    last=births[-1]
    source.require(h in last and min(i for i,k in enumerate(births,66) if h in k)<age
                   and h>max(max(k) for k in tip),"Candidate is not an actual later use of a post-65 h")
    partners=tuple(n for n in last if n!=h)
    born={n:65 for knot in tip for n in knot}
    for i,k in enumerate(births,66):
        for n in k:
            born.setdefault(n,i)
    start=max(born[n] for n in last)
    if start==age:
        return {"archive":reference,"birth":age,"h":h,"N":last,"fresh_partner":True,
                "explanation":"Either sign of an old target extends over a fresh third by choosing a mixed word."}
    first_closed={}
    ledger=[]
    last_signature={}
    signed={}
    worlds={"intact":tip,**cuts}
    h_changes=availability(a,worlds,births,h,born[h],age,old)
    for w,s in ((word,old),(a.complement(word),a.complement(old))):
        summary={}
        earliest={}
        for k in range(start,age+1):
            hist=births[:k-65]
            stage={name:role+hist for name,role in worlds.items()}
            event={}
            for name,roster in stage.items():
                data=side(a,roster,axes,w,s,partners)
                ss={side:tuple(r) for side,r in data.items()}
                key=(w,name)
                if last_signature.get(key)!=ss:
                    event[name]=ss
                    last_signature[key]=ss
                for sector,poss in ss.items():
                    if not any(b != w[j]*2 for b in poss):
                        earliest.setdefault((name,sector,"any_mixed_final_knot"),k)
                    if not poss:
                        earliest.setdefault((name,sector,"any_target_value"),k)
                if k in (age-1,age):
                    summary.setdefault(str(k),{})[name]=data
            if event:
                ledger.append({"orientation":w,"birth":k,"actual_knot":None if k==65 else births[k-66],"changed":event})
        for name in ROLES:
            for sector in ("S_missing","S_allowed"):
                pre=summary[str(age-1)][name][sector]
                post=summary[str(age)][name][sector]
                source.require(set(post)==set(pre)-{w[j]*2},"Literal application of the last actual knot disagrees")
        first_closed[w]=[{"arm":role,"sector":sector,"availability":availability,"first_absent_since_all_partners_exist":at}
                         for (role,sector,availability),at in sorted(earliest.items())]
        signed[w]={"S_word":s,"final_h":w[j],"stages_with_concrete_states":summary}
    return {"archive":reference,"group":group,"birth":age,"first_all_final_names_exist":start,"N":last,
            "actual_payer":actual_events[-1]["held_pair"],"h":h,"partners":partners,"axes":axes,
            "dropped_original":swapped,"retained_names":keep,"signed":signed,"first_absent":first_closed,
            "all_changes_in_signed_partner_projections":ledger,"h_availability_on_reported_S_orientation":h_changes,
            "new_proposals":0}


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("release")
    p.add_argument("group",type=int)
    p.add_argument("age",type=int)
    p.add_argument("holder",type=int)
    p.add_argument("replaced_original",type=int,choices=(4,25))
    p.add_argument("signed_word")
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    row=run(args.release,args.group,args.age,args.holder,args.replaced_original,args.signed_word)
    raw=(json.dumps(row,sort_keys=True,separators=(",",":"))+"\n").encode()
    dest=source.HERE/f"g{args.group}_b{args.age}_h{args.holder}_slot{args.replaced_original}.json"
    if args.write and not dest.exists():
        with dest.open("xb") as f: f.write(raw)
    if dest.exists():
        source.require(dest.read_bytes()==raw,"Transition replay disagrees with the receipt")
    print("Signed actual transition",sha256(raw).hexdigest())
