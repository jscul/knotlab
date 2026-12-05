"""Score every starting-knot omission in the actual roster against an intact 397 reference."""
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Cadical195

import eligibility as E


R,S,SRC=E.R,E.S,E.SRC
SEAL="bf89fceca2944ad22658bb967f318895b69c15c7"
FOUR=tuple(f"{i:04b}" for i in range(16))


def pin_support(names,word):
    return [S.literal(v,word>>v&1) for v in names]


def physical_bits(state,axes):
    return "".join(str(state>>x&1) for x in axes)


def check_factored(stage,reference,pins,anchor,sign,reported,label):
    """Fix the shared values in both copies and solve their remaining laws separately."""
    fixed=pin_support(pins,anchor)
    with Cadical195(bootstrap_with=S.clauses(stage)) as actual, Cadical195(bootstrap_with=S.clauses(reference)) as src:
        licensed=[t for t in (0,1) if src.solve(assumptions=fixed+[S.literal(157,t)])]
        assert licensed==[sign]
        possible=[]
        for word in E.RAWWORDS:
            q=fixed+[S.literal(v,int(s)) for v,s in zip(E.AXES,word,strict=True)]
            if actual.solve(assumptions=q):
                possible.append(word[0]+str(sign)+word[1:])
        assert sorted(possible)==reported["joint"]["words"]
        assert [v for v in FOUR if v not in possible]==reported["joint"]["unsat_words"]
        for bits in possible:
            model=reported["joint"]["states_by_word"][bits]
            a=int(model["actual_hex"],16)
            b=int(model["reference_hex"],16)
            assert all(S.allows(a,k) for k in stage) and all(S.allows(b,k) for k in reference)
            assert physical_bits(a,E.AXES)==bits[0]+bits[2:] and b>>157&1==int(bits[1])
            assert all((a>>v&1)==(b>>v&1)==(anchor>>v&1) for v in pins)
            assert actual.solve(assumptions=[S.literal(i,a>>i&1) for i in range(max(map(max,stage))+1)])
            assert src.solve(assumptions=[S.literal(i,b>>i&1) for i in range(max(map(max,reference))+1)])
        if label=="after":
            anchor_equal=S.pins(anchor)+[S.literal(75,sign),S.literal(156,sign)]
            assert not actual.solve(assumptions=anchor_equal)
    return {"joint_cells":16,"saved_models_rechecked":len(possible),"negative_cells":16-len(possible)}


def compute():
    path=R.OUT/"selection.json"
    SRC.seal(SEAL,(path,R.OUT/"literal_baseline.json.gz",R.OUT/"ranked_baseline.json.gz"))
    chosen=SRC.read(path)
    assert chosen["qualified"] and chosen["rank"]==chosen["eligible_ranks"][0]
    src,base,births,history=E.sources()
    assert tuple(map(tuple,chosen["base"]))==base and tuple(map(tuple,chosen["births"]))==births
    support=tuple(chosen["support"])
    sign_by_bin=chosen["licensed_signs"]
    assert tuple(sign_by_bin)==R.SIGNS and chosen["source_stage_sha256"]==src["source_stage_sha256"]
    stage=base+births
    reference=base+births[:397]
    assert len(base)==33 and len(births)==446 and tuple(sorted(E.AXES))==stage[-1]
    assert all(births[n-1]==k for n,k in ((198,(11,55,58)),(397,(21,30,157)),(442,(21,157,172))))
    baseline=SRC.read(R.OUT/"literal_baseline.json.gz")
    assert baseline["binding"] and baseline["pooled"]["after"]["substituted"]["words"]==list(E.RAWWORDS[1:-1])
    cut_rows=[]
    full=[]
    witnesses=[]
    checks=[]
    with Cadical195(bootstrap_with=S.clauses(stage)) as intact:
        for index,knot in enumerate(base):
            current=stage[:index]+stage[index+1:]
            assert current[len(base)-1:]==births and set(stage)-set(current)=={knot}
            data=E.dual.analyze(reference,current[:-1],current,support,R.ANCHORS,holder=157,ports=(75,156))
            assert data["stage_sha256"]["reference"]==src["source_stage_sha256"]
            assert data["unconditioned_raw"]["before"]["words"]==list(E.RAWWORDS)
            assert data["unconditioned_raw"]["after"]["words"]==list(E.RAWWORDS[1:-1])
            bin_rows=[]
            hit=[]
            ix=[]
            for bin_index,(anchor,t) in enumerate(zip(R.ANCHORS,R.SIGNS)):
                b=data["bins"][bin_index]
                for key,roster in (("before",current[:-1]),("after",current)):
                    verify=check_factored(roster,reference,support,anchor,t,b[key],key)
                    checks.append(verify)
                    assert set(baseline["bins"][bin_index][key]["substituted"]["words"])<=set(b[key]["substituted"]["words"])
                equal=str(t)*3
                found=equal in b["after"]["substituted"]["words"]
                hit.append(found)
                before=b["before"]
                after=b["after"]
                bin_rows.append({"bin_index":bin_index,"anchor":anchor,"reference_holder":t,
                    "support_word":b["support_word"],"reference_and_ports_before":before["substituted"]["words"],
                    "reference_and_ports_after":after["substituted"]["words"],"physical_triple_before":before["raw"]["words"],
                    "physical_triple_after":after["raw"]["words"],"joint_after":after["joint"]["words"],"released":found})
                if not found:
                    ix.append(None)
                    continue
                key=str(1-t)+equal
                assert key in after["joint"]["words"] and str(t)+equal not in after["joint"]["words"]
                model=after["joint"]["states_by_word"][key]
                a=int(model["actual_hex"],16)
                bstate=int(model["reference_hex"],16)
                actual_word=a&R.FULL
                violated=[j for j,k in enumerate(base) if not S.allows(a,k)]
                assert violated==[index] and all(S.allows(a,k) for k in births) and not S.allows(a,knot)
                assert actual_word not in R.ANCHORS and not intact.solve(assumptions=S.pins(actual_word))
                ix.append(len(witnesses))
                witnesses.append({"deleted_start_indices":[index],"deleted_knot":knot,
                                  "bin_index":bin_index,"anchor":anchor,"reference_holder":t,"equal_word":equal,
                                  "actual_state_hex":hex(a),"reference_state_hex":hex(bstate),
                                  "actual_original_word_hex":f"0x{actual_word:07x}",
                                  "reference_original_word_hex":f"0x{bstate&R.FULL:07x}",
                                  "actual_holder":1-t,"actual_join_word":physical_bits(a,E.AXES),
                                  "support_word":b["support_word"],"violated_start_indices":violated,
                                  "actual_full_original_word_feasible_intact":False})
            assert hit[0]==hit[1]
            restored=data["pooled"]["after"]["substituted"]["words"]
            assert restored==list(E.RAWWORDS if hit[0] else E.RAWWORDS[1:-1])
            cut_rows.append({"deleted_start_indices":[index],"removed":knot,"equal_word_allowed":hit,
                             "release_witness_indices":ix,"bins":bin_rows,"pooled_substituted":restored,
                             "physical_stage_sha256":SRC.digest(current)})
            full.append({"deletion":index,"removed":knot,"literal_tables":data})
    assert len(cut_rows)==33 and [r["deleted_start_indices"][0] for r in cut_rows]==list(range(33))
    detailed=SRC.store(R.OUT/"deletion_states.json.gz",{"selection":SRC.ref(path),"joint_order":["actual 157","reference 157","actual 75","actual 156"],
                                                        "raw_single_deletion_stage_tables":full})
    releases=[r["deleted_start_indices"][0] for r in cut_rows if r["equal_word_allowed"][0]]
    out={"selection":SRC.ref(path),"selection_seal":SEAL,"holder":157,"use_birth":446,"reference_birth":397,
         "support":support,"anchors":R.ANCHORS,"licensed_signs":R.SIGNS,"join":E.AXES,"ports":[75,156],
         "base":base,"starting_knots":len(base),"retained_grown_births_per_cut":446,
         "complete_stage_sha256":SRC.digest(stage),"reference_stage_sha256":SRC.digest(reference),
         "cut_rows":cut_rows,"release_witnesses":witnesses,"releasing_start_indices":releases,
         "releasing_start_knots":[base[i] for i in releases],"counts":{"singletons":33,
             "releasing_singletons":len(releases),"fully_pinned_anchors_released":0,"released_bin_rows":len(witnesses)},
         "independent_factored_check":{"backend":"CaDiCaL 1.9.5","four_bit_cells":sum(r["joint_cells"] for r in checks),
             "complete_positive_models_replayed":sum(r["saved_models_rechecked"] for r in checks),
             "excluded_cells_replayed":sum(r["negative_cells"] for r in checks)},
         "all_full_states":SRC.ref(detailed),"producers":[SRC.ref(Path(__file__)),SRC.ref(Path(E.dual.__file__))]}
    return SRC.store(R.OUT/"deletions.json",out)


if __name__=="__main__":
    ts=perf_counter()
    p=compute()
    d=SRC.read(p)
    print(json.dumps({"actual":SRC.ref(p),"counts":d["counts"],"releasing_start_indices":d["releasing_start_indices"],
                      "seconds":round(perf_counter()-ts,6)}),flush=True)
