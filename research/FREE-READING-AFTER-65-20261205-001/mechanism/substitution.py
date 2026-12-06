"""Check a four-bit substitution identity and its two source-level boundaries at saved birth 99."""
from argparse import ArgumentParser
from collections import Counter
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from subprocess import check_output

from pysat.solvers import Minisat22

import birth99
import observed
import source
import transition


OTHER=(4,25,58)
Y=(46,58,44,25)
KEEP=(46,44,58)
OPTIONS_REV="bc9202fe01"
WORDS=tuple("".join(t) for t in product("01",repeat=4))


def mirror(word):
    return word.translate(str.maketrans("01","10"))


def substitute(word,slot,b):
    return word[:slot]+b+word[slot+1:]


def finite_rule():
    patterns={}
    tallies=Counter()
    for v in WORDS:
        old=set(WORDS)-{v,mirror(v)}
        cases=[]
        for z in range(4):
            for y in range(4):
                if y==z:
                    continue
                permitted={substitute(w,z,h) for w in old for h in "01" if len({w[z],w[y],h})>1}
                direction=v[z]!=v[y]
                expected=substitute(v,z,mirror(v[z]))
                missing=set(WORDS)-permitted
                source.require(missing==({expected,mirror(expected)} if direction else set()),"Substitution identity failed")
                tallies["fourteen" if missing else "sixteen"]+=1
                cases.append({"dropped":z,"retained_y":y,"lost_orientation":expected if direction else None})
        count=sum(c["lost_orientation"] is not None for c in cases)
        k=v.count("1")
        source.require(count==2*k*(4-k),"Incorrect number of usable sponsors")
        patterns[v]={"ordered_dropped_and_retained_choices":cases,"newly_missing_choices":count}
    source.require(tallies=={"fourteen":96,"sixteen":96},"Some four-bit labeled cases are missing")
    return {"all_old_orientations":16,"retained_name_trials":192,"outcomes":dict(tallies),
            "new_h_free_over_each_old_allowed_word_in_this_exact_table":True,"by_old_word":patterns}


def evidence_reference(path,detail):
    return {"path":str(path.relative_to(source.ROOT)),"sha256":sha256(path.read_bytes()).hexdigest(),**detail}


def run():
    a,tip,cuts,_,_=source.fixed()
    tape,archive=transition.tape(observed.RELEASE,7)
    tail=tuple(map(tuple,tape["births"][:33]))
    pre=tip+tail
    alt=pre+(birth99.ALTERNATE,)
    comp=pre+(OTHER,)
    role_stages={"intact":alt,"omit_99":pre,**{role:world+tail+(birth99.ALTERNATE,) for role,world in cuts.items()}}
    rel=Path("research")/source.HERE.parent.name/"one_birth/options.json"
    options=json.loads(check_output(["git","show",f"{OPTIONS_REV}:{rel}"],cwd=source.ROOT))
    rows=[r for r in options["options"] if r["stream"]==7 and r["birth"]==99 and tuple(r["knot"]) in (OTHER,birth99.ALTERNATE)]
    source.require({tuple(r["knot"]) for r in rows}=={OTHER,birth99.ALTERNATE},"A contrast was absent from the published choices")
    public=source.HERE.parent/"one_birth_payment/receipts.json.gz"
    receipts=json.loads(gzip.decompress(public.read_bytes()))
    both={tuple(r["knot"]):r for r in receipts if r["stream"]==7 and r["birth"]==99 and tuple(r["payer"])==birth99.PAYER
          and tuple(r["knot"]) in (OTHER,birth99.ALTERNATE)}
    rich=both[birth99.ALTERNATE]
    poor=both[OTHER]
    source.require(rich["all_fourteen"] and rich["physical"] and not poor["physical"] and
                   poor["first_fourteen_blocker"]=={"arm":"physical","reason":"whole_stage_gate_failed"},
                   "A paid result differs from the archived choice")
    gate=poor["arms"]["physical"]["gate"]
    bad_coords=tuple(gate["missing_triple"])
    signed_word=gate["missing_word"]
    source.require(bad_coords==(13,29,58) and signed_word=="001" and bad_coords not in comp
                   and gate["ordered_stage_sha256"]==a.digest(comp),"Rival refusal differs")
    gate_signed={}
    with Minisat22(bootstrap_with=a.cnf(pre)) as old, Minisat22(bootstrap_with=a.cnf(comp)) as new:
        for bits in (signed_word,mirror(signed_word)):
            before=a.state(old,a.pins(bad_coords,bits),pre)
            after=a.state(new,a.pins(bad_coords,bits),comp)
            source.require(before is not None and after is None,"Missing word on the rival is not a genuine whole-stage failure")
            gate_signed[bits]={"full_pre_state":hex(before),"post_state":None}
    comparison={}
    for role,world in {"intact":tip,**cuts}.items():
        base=world+tail
        plus=base+(OTHER,)
        before_mask=a.full_table(base,Y)
        after_mask=a.full_table(plus,Y)
        signed={}
        for word,sw in (("1010","1110"),("0101","0001")):
            y=a.pins(Y,word)
            full=a.projected(plus,y)
            exact=a.projected(plus,y+a.pins(source.S,sw))
            source.require(full.keys()==exact.keys(),"Unrelated nonuniform restoration in the static rival")
            signed[word]={"before_originals":len(a.projected(base,y)),"after_originals":len(full),"proper_S_after":len(exact)}
        comparison[role]={"before_four_word_count":len(before_mask),"after_four_word_count":len(after_mask),"signed":signed}
    source.require([comparison[role]["signed"]["1010"]["after_originals"] for role in ("intact",)+source.ROLES]==[0,51,12,0,0],
                   "Unexpected rival cut hierarchy")
    external={}
    for b in ("1","0"):
        evidence={}
        for role,roster in role_stages.items():
            cells={}
            for bits in ("00","01","10","11"):
                units=a.pins(KEEP,b*3)+a.pins((4,25),bits)
                data=a.projected(roster,units)
                cell={"complete_originals":len(data)}
                if data:
                    u=min(data)
                    m=data[u]
                    cell["example"]={"U":hex(u),"full":hex(m),"T_46_4_44_58":a.word(m,birth99.TARGET),
                                     "S_46_4_44_25":a.word(m,source.S)}
                cells[bits]=cell
            donors=[i for i,k in enumerate(roster) if {4,25}<=set(k)]
            source.require(not donors,"The original pair (4,25) already has a donor")
            with_three={}
            for bits in ("00","01","10","11"):
                data=a.projected(roster,a.pins(KEEP,b*3)+a.pins((4,3),bits))
                cell={"complete_originals":len(data)}
                if data:
                    u=min(data)
                    cell["example"]={"U":hex(u),"full":hex(data[u])}
                with_three[bits]=cell
            both=a.projected(roster,a.pins(KEEP,b*3)+a.pins((4,3,25),mirror(b)+b+b))
            donor3=[i for i,k in enumerate(roster) if {3,4}<=set(k)]
            source.require(not both and not donor3,"Joint external bypass or held pair (3,4)")
            evidence[role]={"by_4_25":cells,"donor_indices_for_4_25":donors,"by_4_3":with_three,
                            "both_external_bypasses_on_one_original":len(both),"donor_indices_for_4_3":donor3}
        external[b]=evidence
    expected={"intact":[181,0,0,0],"omit_99":[181,123,0,91],"omit_65":[217,0,104,0],
              "omit_58":[222,0,12,0],"omit_D":[181,0,1,0],"omit_J":[227,0,1,0]}
    expected3={**expected,"omit_99":[304,0,91,0],"omit_65":[181,36,0,104]}
    for role,counts in expected.items():
        low=external["1"][role]["by_4_25"]
        high=external["0"][role]["by_4_25"]
        source.require([cell["complete_originals"] for cell in low.values()]==counts and
                       all(low[w]["complete_originals"]==high[mirror(w)]["complete_originals"] for w in low),
                       "External-name counts disagree across sources or orientations")
        low3=external["1"][role]["by_4_3"]
        high3=external["0"][role]["by_4_3"]
        source.require([cell["complete_originals"] for cell in low3.values()]==expected3[role] and
                       all(low3[w]["complete_originals"]==high3[mirror(w)]["complete_originals"] for w in low3),
                       "External name 3 disagrees")
    return {"abstract_word_check":finite_rule(),"source_ref":archive,"physical_before_99_sha256":a.digest(pre),
            "enrolled_option_list":str(rel),"option_list_revision":OPTIONS_REV,
            "saved_payment_reference":evidence_reference(public,{"selected_passes_all_fourteen":True}),
            "earlier_marked_substitutions":[{"from":"1001","to":"0001","drop":3,"new":46,"retained_y":44,"knot":[3,44,46]},
                           {"from":"0001","to":"0000","drop":25,"new":58,"retained_y":46,"knot":birth99.ALTERNATE}],
            "nonuniform_literal_contrast":{"from":"0001","to":"0101","drop":4,"new":58,"retained_y":25,"knot":OTHER,
                        "payment":birth99.PAYER,"physically_lawful":False,"failed_unwritten_triple":bad_coords,
                        "signed_gate_witnesses":gate_signed,"static_four_word_readings":comparison},
            "future_slot_is_4":"Retaining 46,44,58 leaves original 4 as the unique replaceable position.",
            "external_25_and_3_at_alternate_99":{"conditioned_grown_names":KEEP,"original_pairs":[[4,25],[4,3]],"signed":external,
                          "the_source_has_no_further_holder":True,"further_grown_laws_scored":0},
            "new_draws":0}


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    opt=p.parse_args()
    row=run()
    raw=(json.dumps(row,separators=(",",":"),sort_keys=True)+"\n").encode()
    dest=source.HERE/"substitution.json"
    if opt.write and not dest.exists():
        with dest.open("xb") as f: f.write(raw)
    if dest.exists(): source.require(dest.read_bytes()==raw,"Substitution receipt differs")
    print("Four-bit substitution and historical comparison",sha256(raw).hexdigest())
