"""Retrospective signed mechanism on the fixed fourth continuation through its birth 86 only."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22

import source


FRESH = "da45a66aab45f7ddc8043217a3207efe41bd1021"
TICKET = "FREE-READING-FROM-58-20261205-001"
DIGEST = "dd1a49fcdfa76ee2d90805413fc9b8e990a2e461fa0fd5d36d581b787abcd576"
T, N = (3,4,44,45), (3,12,45)
NAMES = (6,10,12,15,20,25,30,44,45)


def reconstruct(a,refs):
    base, physical = source.history(a,refs)
    path=f"artifacts/{TICKET}/{TICKET}-E001_free/streams/stream-3/physical.json"
    data=subprocess.check_output(["git","show",f"{FRESH}:{path}"],cwd=source.ROOT)
    refs[path]={"revision":FRESH,"sha256":sha256(data).hexdigest()}
    tape=json.loads(data)
    old=physical[:58]
    births=old+tuple(map(tuple,tape["births"][:28]))
    a.require(tape["seed"]==202612052387003 and tape["group"]==3 and a.digest(base+old)==tape["whole_source_stage"]
              and all(a.digest(base+births[:i])==e["stage_sha256"] and e["birth"]==i
                      for i,e in enumerate(tape["accepted_events"][:28],59))
              and births[85]==N and tape["accepted_events"][27]["held_pair"]==[3,12]
              and a.digest(base+births)==DIGEST,"Different actual fourth-stream prefix")
    a.require([(i,k) for i,k in enumerate(births,1) if 45 in k or 44 in k] ==
              [(56,(6,20,44)),(58,(6,15,44)),(59,(6,10,45)),(73,(6,25,44)),(83,(10,30,45)),(86,N)],
              "The incidences used by the two flip arguments changed")
    return base,births


def projected_words(a,solver,rows,units,ports):
    cells={}
    for bits in product("01",repeat=len(ports)):
        w="".join(bits)
        state=a.state(solver,units+a.pins(ports,w),rows)
        if state is not None:
            cells[w]=hex(state)
    return cells


def chronology(a,base,births):
    out=[]
    for age in range(59,87):
        stages=source.cut_stages(base,births[:age])
        mark={}
        for arm,rows in stages.items():
            with Minisat22(bootstrap_with=a.cnf(rows)) as solver:
                by_sign={}
                for w in source.SIGNS:
                    target=a.pins(T,w)
                    origin=a.pins(source.Q if arm in ("D","J") else source.R,w)
                    observed=a.projected(rows,origin)
                    crossed=a.projected(rows,origin+target)
                    port=projected_words(a,solver,rows,target,N)
                    by_sign[w]={"source_originals":list(map(hex,sorted(observed))),
                                "source_originals_also_on_target":list(map(hex,sorted(crossed))),
                                "last_knot_on_source":projected_words(a,solver,rows,origin,N),
                                "last_knot_on_target":port,
                                "44_and_45_on_source":projected_words(a,solver,rows,origin,(44,45))}
                    if age in (72,73,85):
                        mixed=target+a.pins((12,),w[1])
                        candidates=a.projected(rows,mixed)
                        by_sign[w]["target_with_opposite_12"]={hex(u):{"state":hex(s),"6_15_20_25":a.word(s,(6,15,20,25))}
                                                               for u,s in sorted(candidates.items())}
                for key in ("source_originals","source_originals_also_on_target"):
                    lo,hi=[by_sign[w][key] for w in source.SIGNS]
                    a.require({int(u,16)^a.ORIGINAL_MASK for u in lo}=={int(u,16) for u in hi},
                              "Complement original cohorts differ")
                mark[arm]=by_sign
        out.append({"age":age,"knot":births[age-1],"arms":mark})
    def row(b,arm):
        return out[b-59]["arms"][arm]["0110"]
    a.require(all(set(row(i,"intact")["last_knot_on_target"])==set(("000","010") if i<73 else ("000",) if i<86 else ())
                  for i in range(59,87)),"The first physical loss of the mixed word changed")
    a.require(all(len(row(i,"D")["source_originals"])==1 and not row(i,"D")["source_originals_also_on_target"]
                  and set(row(i,"D")["last_knot_on_source"])=={"001"} for i in range(59,87)),
              "D source or 45 polarity changed")
    a.require(all(len(row(i,"J")["source_originals"])==2 and len(row(i,"J")["source_originals_also_on_target"])==
                  (2 if i<86 else 0) and set(row(i,"J")["last_knot_on_source"])==({"000","001"} if i<86 else {"001"})
                  for i in range(59,87)), "J source or 45 timing changed")
    a.require(all(len(row(i,"immediate")["source_originals_also_on_target"])==(12 if i<81 else 10)
                  for i in range(59,87)),"The immediate source-return cohort changed")
    expected={"intact":({"1001":7},{}), "immediate":({"1001":7,"1100":12},{"1100":12})}
    for arm,pre_post in expected.items():
        for b,tally in zip((72,73),pre_post,strict=True):
            data=row(b,arm)["target_with_opposite_12"]
            a.require(Counter(v["6_15_20_25"] for v in data.values())==tally, "The action of birth 73 changed")
    return out


def two_flips(a,base,births):
    stages=source.cut_stages(base,births)
    final=stages["intact"]
    before=final[:-1]
    source_off=stages["immediate"]
    paired={}
    for w in source.SIGNS:
        from_immediate=a.projected(source_off,a.pins(T,w))
        recovered={}
        for u,state in sorted(from_immediate.items()):
            mate=state^(1<<44)
            a.require(a.word(state,source.R)==w and a.word(state,(6,15,20,25))==
                      ("1100" if w=="0110" else "0011") and a.valid(mate,final)
                      and a.word(mate,T)==a.sibling(w,2), "The complete one-44 mate is invalid")
            recovered[hex(u)]={"restored":hex(state),"intact_after_44_flip":hex(mate)}
        every=source.flip_check(a,source_off,final,T,w)
        a.require(every["every_full_state_has_a_mate"] and len(recovered)==10,
                  "A source restoration needed another distinction to change")
        old=a.projected(before,a.pins(T,w))
        outputs={}
        sibling=w[3]
        with Minisat22(bootstrap_with=a.cnf(before)) as pre, Minisat22(bootstrap_with=a.cnf(final)) as post:
            for u,original_state in sorted(old.items()):
                fixed=a.pins(a.O,a.word(u,a.O))
                before30=projected_words(a,pre,before,fixed,(30,))
                remain=a.state(post,fixed,final)
                after=a.state(post,fixed+a.pins(T,a.sibling(w,3)),final)
                right="01001" if w=="0110" else "10110"
                a.require(a.word(u,(6,10,3,12,25))==right and (remain is None)==(after is None)
                          and (after is not None)==(sibling in before30),
                          "The 30/45 explanation differs on an original")
                cell={"before_state":hex(original_state),"30_values_pre_unpinned_grown":sorted(before30),
                      "output_45_sibling_post":None if after is None else hex(after)}
                if after is not None:
                    earlier=after ^ (1<<45)
                    a.require(a.valid(earlier,before) and a.word(earlier,T)==w and a.word(after,(30,))==sibling,
                              "A surviving input lacks the asserted complete one-45 pair")
                    cell["before_by_45_only"]=hex(earlier)
                outputs[hex(u)]=cell
        bands=Counter("".join(v["30_values_pre_unpinned_grown"]) for v in outputs.values())
        a.require(dict(bands)==({"0":14,"01":8,"1":9} if w=="0110" else {"1":14,"01":8,"0":9})
                  and len(outputs)==31 and set(outputs).isdisjoint(recovered),"The two cohorts or 30 counts differ")
        paired[w]={"all_44_flip":every,"immediate_pairs":recovered,"physical_pre_inputs":outputs,"30_bands":bands}
    return paired


def causal_cores(a,full,num_start):
    def allowed(ids):
        roster=tuple(full[i] for i in ids)
        with Minisat22(bootstrap_with=a.cnf(roster)) as solver:
            return a.state(solver,a.pins(T,source.SIGNS[0]),roster)
    def ident(i):
        return {"position":i,("starting_index" if i<num_start else "upper_birth"):(i if i<num_start else i-num_start+1),
                "knot":full[i]}
    all_indices=tuple(range(len(full)))
    indispensable=[]
    for i in all_indices:
        restored=allowed(j for j in all_indices if j!=i)
        if restored is not None:
            indispensable.append({**ident(i),"otherwise_intact_return":hex(restored)})
    selected=[]
    for label,order in (("ascending",all_indices),("descending",tuple(reversed(all_indices)))):
        indices=list(all_indices)
        for i in order:
            trial=[j for j in indices if j!=i]
            if allowed(trial) is None:
                indices=trial
        a.require(set(a.full_table(tuple(full[i] for i in indices),T))==set(a.WORDS)-set(source.SIGNS),
                  "The trimmed law set has a different final reading")
        members=[]
        for i in indices:
            model=allowed(j for j in indices if j!=i)
            a.require(model is not None,"The source-law explanation is reducible")
            members.append({**ident(i),"minimal_core_return_without_row":hex(model)})
        selected.append({"pruning_order":label,"members":members})
    a.require(len(indispensable)==17 and [len(g["members"]) for g in selected]==[29,34]
              and not {13,num_start+19}&{e["position"] for e in selected[0]["members"]},
              "Different indispensable laws or inherited ancestor bypass")
    return {"indispensable_in_full_roster":indispensable,"two_inclusion_minimal_cores":selected,
            "minimum_cardinality_lower_upper":[17,29],"minimum_proven":False}


def run():
    refs={}
    a=source.helpers(refs);base,births=reconstruct(a,refs)
    return {"kind":"post-outcome explanation for the sealed fourth stream through 86",
            "target":T,"lost":source.SIGNS,"end_stage":DIGEST,"actual_birth":N,"actual_payer":(3,12),
            "chronology":chronology(a,base,births),"complete_state_flips":two_flips(a,base,births),
            "physical_causal_cores":causal_cores(a,base+births,len(base)),"refs":refs,"new_offers":0}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    raw=(json.dumps(run(),separators=(",",":"),sort_keys=True)+"\n").encode()
    if args.write:
        dest=Path(__file__).with_suffix(".json")
        if dest.exists():
            if dest.read_bytes()!=raw: raise ValueError("Stored birth-86 result differs")
        else:
            with dest.open("xb") as f: f.write(raw)
    print(f"Birth-86 mechanism SHA-256 {sha256(raw).hexdigest()}")
