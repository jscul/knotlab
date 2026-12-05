"""Read the completed menu and replay the two decisive comparisons by literal evaluation."""
from collections import Counter
from hashlib import sha256
import gzip
import json
from pathlib import Path

from quantifiers import HERE,ROOT,bit,read,satisfies,load,run as inherited

RESULT=next((ROOT/"artifacts/REPAIR-QUARTET-24-20261205-001").glob("*/result.json"))
RESULT_SHA="64ff7f04ac4a5e4098a9602d1e9b800d6e51461fce6e3e73486f0f5f64ce07eb"
WORDS=[f"{i:04b}" for i in range(16)]
MISSING={"0001","1110"}
FOUR=(3,22,28,24)


def issued(locator):
    payload=(ROOT/locator.get("file",locator.get("path"))).read_bytes()
    assert sha256(payload).hexdigest()==locator["sha256"]
    return json.loads(gzip.decompress(payload))


def verify_extension(entry,stage):
    raw=int(entry["actual_state_hex"],16)
    combined=raw|int(entry["private_state_hex"],16)
    assert (combined&((1<<31)-1))==raw and satisfies(combined,stage)
    return combined


def summarize(rows):
    counts={k:Counter() for k in ("intact","cut13")}
    joint=Counter()
    no_real_lower_exclusion=[]
    for row in rows:
        if not row["comparison_performed"]:
            continue
        d=issued(row["reading_receipt"])
        assert d["signed_calibration"]["matches"]
        for name,tab in d["tables"]["before_24"].items():
            assert tab["available"]==WORDS
        for name in ("private_off","private_lower_off"):
            assert d["tables"]["after_24"][name]["available"]==WORDS
        matches=[]
        for context,key in (("intact","private_on"),("cut13","private_lower_on")):
            table=d["tables"]["after_24"][key]["available"]
            surplus=sorted(set(table)-set(d["tables"]["after_24"]["actual"]["available"]))
            assert set(table)<=set(WORDS) and set(WORDS)-MISSING<=set(table)
            assert surplus in ([],sorted(MISSING))
            counts[context][len(table)]+=1
            matches.append(len(table))
            if context=="cut13":
                assert all(not d["restorations"][context][w]["on_excludes_each_restored_state"]["passes"]
                           for w in MISSING)
                no_real_lower_exclusion.append(row["extra_shared"])
        joint[tuple(matches)]+=1
    return {"after_on_quartet_sizes":{k:dict(v) for k,v in counts.items()},
            "joint_counts":[{"intact_size":a,"cut13_size":b,"count":n} for (a,b),n in sorted(joint.items())],
            "cut13_actual_L_has_surviving_ON_full_restoration_for_both_words":no_real_lower_exclusion}


def case25(row):
    d=issued(row["reading_receipt"])
    p=issued(row["funding_receipt"])["layout"]
    assert row["rank"]==22 and row["extra_shared"]==25 and d["interface"]==[3,5,6,22,24,25]
    base,births=(tuple(map(tuple,p[k])) for k in ("base","births"))
    law23=births[22]; law13=base[13]
    assert law23==(5,24,30) and law13==(3,14,22)
    actual_B=base+births[:22]+births[23:]
    actual_L=base[:13]+base[14:]+births
    copied=tuple(map(tuple,p['copied'])); paid=tuple(map(tuple,p['paid']))
    private_L=base[:13]+base[14:]+births[:22]+births[23:]+copied+paid
    assert (3,25,p['q']) in copied and (3,22,43) in copied and (6,25,43) in copied
    out={}
    for arm,laws,omitted in (("intact",actual_B,law23),("cut13",actual_L,law13)):
        rs=d["restorations"][arm]["0001"]
        off=rs["off_preserves_each_restored_state"]["queried_complete_states"]
        on=rs["on_excludes_each_restored_state"]["queried_complete_states"]
        assert [s["interface_word"] for s in off]==[s["interface_word"] for s in on]
        rows=[]
        for pre,post in zip(off,on,strict=True):
            raw=int(pre["raw_state"]["actual_state_hex"],16)
            ref=int(pre["raw_state"]["reference_state_hex"],16)
            assert pre["raw_state"]==post["raw_state"]
            assert satisfies(raw,laws) and not satisfies(raw,[omitted])
            assert read(raw,FOUR)=="0001" and read(raw,(5,24))=="11"
            assert read(ref,(3,6,22))==read(raw,(3,6,22)) and satisfies(ref,base+births[:21])
            if post["extends"]:
                extension=post["private_extension"]
                assert extension["actual_state_hex"]==hex(raw) and extension["reference_state_hex"]==hex(ref)
                combined=verify_extension(extension,private_L)
                assert arm=="cut13" and read(combined,(6,25,p["q"]))=="010"
            if pre["extends"]:
                extension=pre["private_extension"]
                assert extension["actual_state_hex"]==hex(raw) and extension["reference_state_hex"]==hex(ref)
                lower=base if arm=="intact" else base[:13]+base[14:]
                verify_extension(extension,lower+births[:22]+births[23:]+copied+paid[:2])
            rows.append({"interface":pre["interface_word"],"actual_state":hex(raw),"independent_reference":hex(ref),
                         "raw_6_25_30":read(raw,(6,25,30)),"extends_off":pre["extends"],"extends_on":post["extends"],
                         "on_witness_private_bits":None if not post["extends"] else post["private_extension"]["private_state_hex"]})
        out[arm]=rows
    assert {(r["raw_6_25_30"],r["extends_off"],r["extends_on"]) for r in out["intact"]}=={
        ("001",True,False),("101",True,False)}
    assert {(r["raw_6_25_30"],r["extends_off"],r["extends_on"]) for r in out["cut13"]}=={
        ("010",True,True),("110",False,False)}
    for context in out:
        assert dsame(d,context)
    preservation={}
    for phase,systems in d["full_state"].items():
        preservation[phase]={k:{"reachable_interface_words":len(z["reachable_words"]),
                                 "failing_words":[t["interface_word"] for t in z["queried_complete_states"] if not t["passes"]]}
                             for k,z in systems.items()}
    return {"extra_shared":25,"rank":22,"interface_order":d["interface"],"restored_0001":out,
            "full_state_inclusion_by_context":preservation,
            "why_intact_matches":"For both values of 6 the intact-lower omit-23 restorations have 3=25=0. "
                "The copied birth 21 (3,25,q) forces q=1. The restored pair 5=24=1 then fails the final paid knot.",
            "why_cut_fails":"The actual lower omission keeps birth 23, which forces physical 30=0 on these restorations. "
                "Real birth 21 with 3=30=0 forces 25=1. At 6=0 the standalone source admits q=0 and a true L state "
                "survives ON. At 6=1 the private (3,22,43) forces 43=1 and (6,25,43) then requires 25=0; a true "
                "L state is excluded even OFF. Complementation exchanges 0001 and 1110.",
            "supersets_retaining_25":"Any model sharing still more raw names can be split into a model sharing only "
                "the old three names and 25 by duplicating their common values again. Under this fixed source, "
                "sponsors and omission, no additional identifications retaining 25 can restore the OFF failure "
                "at (3,6,22,25)=(0,1,0,1)."}


def dsame(d,context):
    r=d["restorations"][context]
    for key in ("off_preserves_each_restored_state","on_excludes_each_restored_state"):
        left={w["interface_word"]:w["extends"] for w in r["0001"][key]["queried_complete_states"]}
        right={w["interface_word"]:w["extends"] for w in r["1110"][key]["queried_complete_states"]}
        if {word.translate(str.maketrans("01","10")):value for word,value in left.items()}!=right:
            return False
    return True


def same_interface(winner):
    a=inherited()
    d=issued(winner["reading_receipt"])
    p=issued(winner["funding_receipt"])["layout"]
    base,births=(tuple(map(tuple,p[k])) for k in ("base","births"))
    retained=base+births[:22]+births[23:]
    old=load(ROOT/"research/UNPINNED-PAID-24-20261205-001/explanation/issued_word.json",
             "17b21494838c98c9f2abfdd2d3ebc62cd4320be6fc8bd905613c0fcf89eb478b")
    restored=next(v for v in old["examples"] if v["actual_static_omission"]=="omit23")
    actual=int(a["inherited_actual_state"],16); other=int(restored["complete_restored_actual"],16)
    shared=(3,6,22,5,24)
    assert read(actual,shared)==read(other,shared)=="00011"
    assert satisfies(actual,base+births) and satisfies(other,retained) and not satisfies(other,births[22:23])
    assert read(actual,FOUR)=="0011" and read(other,FOUR)=="0001"
    ref=int(restored["independent_intact_reference"],16)
    assert read(ref,(3,6,22))==read(actual,(3,6,22)) and satisfies(ref,base+births[:21])
    resp=d["tables"]["after_24"]["private_on"]["states"]["0011"]
    complete=verify_extension(resp,retained+tuple(map(tuple,p["copied"]))+tuple(map(tuple,p["paid"])))
    assert read(complete,FOUR)=="0011" and read(complete,(5,24,p["q"]))=="011"
    loss={}
    for phase,state in d["full_state"].items():
        for arm in ("private_on","private_lower_on"):
            bad=[x["interface_word"] for x in state[arm]["queried_complete_states"] if not x["passes"]]
            assert bad==["01001","10110"]
        loss[phase]={"interface_order":d["interface"],"distinct_actual_interface_words":
                     len(state["private_on"]["reachable_words"]),"rejected_interface_words":bad}
    return {"logic":"When 3=22=x, copied lower law (3,22,43) forces q=1-x. If 28=x, birth 24 forces real 5=1-x. "
            "The paid (5,24,q) then requires 24=x, forbidding 0001 and 1110. The other 14 words have complete "
            "allowed states in the issued tables.",
            "intact_actual":hex(actual),"released_actual_B":hex(other),"single_reference_for_both":hex(ref),
            "visible_names_to_private_side":shared,"identical_visible_word":"00011","different_quartets":["0011","0001"],
            "same_visible_interface_obstruction":"Any replacement meeting the unchanged raw substrate only on these "
                "five names and the same independent reference has identical extension status on these two raw states. "
                "It cannot preserve the first complete state while excluding the second. In the actual system their "
                "physical holder values differ.",
            "different_complete_private_realization_of_0011":resp,
            "why_same_quartet_survives":"For 0011 any private ON completion has 3=22=0 and hence q=1. Because "
                "24=1, the private join forces 5=0, which differs from 5=1 in the inherited intact state. "
                "This is an actual change of raw completion even though 0011 is retained.",
            "collateral_intact_interface":loss}


def main():
    result=load(RESULT,RESULT_SHA)
    rows=result["single_extra_results"]
    census=summarize(rows)
    nearest=[r for r in rows if r.get("surviving_words",{}).get("after_24",{}).get("private_on")==14]
    assert [(r["rank"],r["extra_shared"]) for r in nearest]==[(22,25)]
    failed=[r for r in rows if not r["gate_passed"]]
    assert len(failed)==1 and failed[0]["extra_shared"]==14 and failed[0]["first_failure"]["omitted_starting_indices_reintroduced_in_cut13"]==[13]
    output={"scored_result_sha256":RESULT_SHA,"licensed_holder14":same_interface(result["holder_swap"]),
            "single_extra_menu":census,"nearest":case25(nearest[0]),
            "inadmissible_extra":failed[0]["first_failure"],"additional_births_or_sat_queries":0}
    data=json.dumps(output,indent=2)+"\n"
    path=HERE/"scored.json"
    if path.exists() and path.read_text()!=data: raise ValueError("The issued explanation changed")
    if not path.exists(): path.write_text(data)
    print(path.relative_to(ROOT),sha256(path.read_bytes()).hexdigest())


if __name__=="__main__":
    main()
