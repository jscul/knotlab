"""Cross-check the first releasing reading with literal two-copy tables at all 33 cuts."""
import argparse
import json
from pathlib import Path
from time import perf_counter

import panel_scan as P

E,R,S,SRC=P.E,P.R,P.S,P.SRC


def emit(rank):
    folder=P.rank_dir(rank)
    chosen_file=folder/"selection.json"
    new=SRC.read(chosen_file)
    assert new["rank"]==rank and P.design(new["design"]["commit"])==new["design"]
    first,base,births,refs=P.parents()
    assert base==tuple(map(tuple,new["base"])) and births==tuple(map(tuple,new["births"]))
    stage=base+births
    ref=base+births[:397]
    support=tuple(new["support"])
    cut_by_index={i:[] for i in range(33)}
    initial_models=new["actual_witnesses"]
    for ix,w in enumerate(initial_models):
        i,=w["deleted_start_indices"]
        cut_by_index[i].append(ix)
        actual=int(w["actual_state_hex"],16)
        model=int(w["reference_state_hex"],16)
        anchor,t=R.ANCHORS[w["bin_index"]],R.SIGNS[w["bin_index"]]
        assert w["reference_holder"]==model>>157&1==t
        assert all(S.allows(model,k) for k in ref)
        assert [j for j,k in enumerate(stage) if not S.allows(actual,k)]==[i]
        assert all(actual>>v&1==model>>v&1==anchor>>v&1 for v in support)
        assert P.earlier.physical_bits(actual,E.AXES)==str(1-t)+str(t)*2
    baseline=E.dual.analyze(ref,stage[:-1],stage,support,R.ANCHORS,holder=157,ports=(75,156))
    assert baseline["binding"] and baseline["canonical_knot"]["is_knot"]
    nominal=SRC.store(folder/"literal_baseline.json.gz",baseline)
    rows=[]
    all_states=[]
    pos=neg=0
    for i,k in enumerate(base):
        current=stage[:i]+stage[i+1:]
        exact=E.dual.analyze(ref,current[:-1],current,support,R.ANCHORS,holder=157,ports=(75,156))
        assert current[32:]==births and set(stage)-set(current)=={k}
        bins=[]
        hits=[]
        references=[]
        for j,(anchor,t) in enumerate(zip(R.ANCHORS,R.SIGNS,strict=True)):
            b=exact["bins"][j]
            for label,laws in (("before",current[:-1]),("after",current)):
                c=P.earlier.check_factored(laws,ref,support,anchor,t,b[label],label)
                pos+=c["saved_models_rechecked"]
                neg+=c["negative_cells"]
            hits.append(str(t)*3 in b["after"]["substituted"]["words"])
            indices=[n for n in cut_by_index[i] if initial_models[n]["bin_index"]==j]
            assert len(indices)==int(hits[-1])
            references.extend(indices)
            bins.append({"bin_index":j,"anchor":anchor,"reference_holder":t,"support_word":b["support_word"],
                         "reference_and_ports_before":b["before"]["substituted"]["words"],
                         "reference_and_ports_after":b["after"]["substituted"]["words"],
                         "physical_triple_before":b["before"]["raw"]["words"],"physical_triple_after":b["after"]["raw"]["words"],
                         "joint_after":b["after"]["joint"]["words"],"released":hits[-1]})
        assert hits[0]==hits[1] and hits[0]==(i in new["qualifying_raw_cut_indices"])
        pooled=exact["pooled"]["after"]["substituted"]["words"]
        assert pooled==list(E.RAWWORDS if hits[0] else E.RAWWORDS[1:-1])
        rows.append({"deleted_start_indices":[i],"removed":k,"equal_word_allowed":hits,
                     "release_witness_indices":references,"bins":bins,"pooled_substituted":pooled,
                     "physical_stage_sha256":SRC.digest(current)})
        all_states.append({"deletion":i,"removed":k,"literal_tables":exact})
    details=SRC.store(folder/"deletion_states.json.gz",{"selected":SRC.ref(chosen_file),"raw_single_deletion_stage_tables":all_states})
    releasing=[r["deleted_start_indices"][0] for r in rows if r["equal_word_allowed"][0]]
    assert releasing==new["qualifying_raw_cut_indices"] and 2*len(releasing)==len(initial_models)
    result={"selection":SRC.ref(chosen_file),"source":refs,"rank":rank,"holder":157,"use_birth":446,"reference_birth":397,
            "support":support,"anchors":R.ANCHORS,"licensed_signs":R.SIGNS,"join":E.AXES,"ports":[75,156],
            "base":base,"starting_knots":33,"retained_grown_births_per_cut":446,"complete_stage_sha256":SRC.digest(stage),
            "reference_stage_sha256":SRC.digest(ref),"cut_rows":rows,"release_witnesses":initial_models,
            "releasing_start_indices":releasing,"releasing_start_knots":[base[i] for i in releasing],
            "counts":{"singletons":33,"releasing_singletons":len(releasing),"fully_pinned_anchors_released":0,
                      "released_bin_rows":len(initial_models)},"all_full_states":SRC.ref(details),"literal_baseline":SRC.ref(nominal),
            "different_backend_checks":{"positive_full_states":pos,"negative_four_bit_queries":neg},"producer":SRC.ref(Path(__file__))}
    return SRC.store(folder/"deletions.json",result)


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("rank",type=int)
    a=arg.parse_args()
    start=perf_counter()
    p=emit(a.rank)
    print(json.dumps({"panel":SRC.ref(p),"seconds":round(perf_counter()-start,6)}),flush=True)
