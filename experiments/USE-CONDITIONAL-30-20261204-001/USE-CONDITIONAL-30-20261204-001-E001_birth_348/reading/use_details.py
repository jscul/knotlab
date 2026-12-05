"""Replay the actual sponsor and explain the before/after words on the two sealed paths."""
import argparse
import gzip
from itertools import combinations
import json
from pathlib import Path

from pysat.solvers import Minisat22

import conditional as study


def words(mask):
    return [f"{i:03b}" for i in range(8) if mask & (1<<i)]


def two_place(mask):
    return {f"{a}{b}":sorted({t[a]+t[b] for t in words(mask)}) for a,b in combinations(range(3),2)}


def sponsor(base,early):
    h=json.loads(study.LATE_STAGE.read_bytes())
    assert study.file_sha(study.LATE_STAGE)==study.LATE_SHA
    log_ref=h["phase_trace"]
    path=study.ROOT/log_ref["file"]
    assert study.file_sha(path)==log_ref["sha256"]
    rows=json.loads(gzip.decompress(path.read_bytes()))["rows"]
    accepted=[r for r in rows if 198<r[1]<=348 and r[5]=="accepted"]
    stage_pre=base+tuple(map(tuple,h["births"][:347]))
    assert tuple(tuple(r[4]) for r in accepted)==tuple(map(tuple,h["births"][198:348]))
    assert all(study.HOLDER not in r[4] for r in accepted[:-1])
    row=accepted[-1]
    pair=row[2]
    assert row[1]==348 and row[5]=="accepted" and tuple(row[4])==study.LAW348
    assert sorted([*pair,row[3]])==row[4] and all(n in {x for law in stage_pre for x in law} for n in row[4])
    sponsors=[{"kind":"starting","index":i,"knot":k} if i<len(base) else
              {"kind":"grown","birth":i-len(base)+1,"knot":k}
              for i,k in enumerate(stage_pre) if set(pair)<=set(k)]
    assert sponsors
    return {"source_trace":log_ref,"raw_columns":["seed_draw","absolute_birth","held_pair","third","proposal","verdict","gate"],
            "matching_raw_row":row,"previous_written_knots_holding_the_chosen_pair":sponsors}


def absence_core(stage,base_len,support,target,triple_word):
    """Retain a deletion-minimal subset proving the named pre-use word unavailable under fixed S."""
    width=max(map(max,stage))+1
    tags=[width+i+1 for i in range(len(stage))]
    body=study.actual._bin_pins(support,target)+[study.actual._pin(x,int(bit)) for x,bit in zip(study.LAW348,triple_word)]
    clauses=[[literal] for literal in body]
    for k,g in zip(stage,tags):
        p=[v+1 for v in k]
        clauses.extend(([-g,*p],[-g,*(-q for q in p)]))
    with Minisat22(bootstrap_with=clauses) as sat:
        assert not sat.solve(assumptions=tags)
        # Keep the first conflict only as a starting upper bound, then verify
        # every surviving law by a witness after its individual withdrawal.
        candidate=sorted(sat.get_core() or [])
        assert not sat.solve(assumptions=candidate)
        for g in list(candidate):
            left=[tag for tag in candidate if tag!=g]
            if not sat.solve(assumptions=left):
                candidate=left
        sufficient=[]
        for g in candidate:
            i=g-width-1
            removed=[tag for tag in candidate if tag!=g]
            assert sat.solve(assumptions=removed)
            state=sum(1<<(v-1) for v in sat.get_model() if 0<v<=width)
            assert all(((state>>(abs(lit)-1))&1)==int(lit>0) for lit in body)
            assert all(0<sum((state>>v)&1 for v in stage[tag-width-1])<3 for tag in removed)
            assert sum((state>>v)&1 for v in stage[i]) in (0,3)
            identity={"starting_index":i} if i<base_len else {"birth":i-base_len+1}
            sufficient.append({**identity,"knot":stage[i],"state_when_omitted":hex(state)})
    return {"target":f"0x{target:07x}","support":support,"excluded_physical_triple":triple_word,
            "stage":347,"size":len(sufficient),"sufficient_laws":sufficient,
            "minimality":"Every listed law is needed within this one sufficient subset. Other sufficient subsets may exist."}


def run(frozen,support_seal):
    stage_ref=study.frozen(frozen)
    binding_path=study.OUT/"binding.json"
    data=json.loads(binding_path.read_bytes())
    assert data["design"]==stage_ref and data["support_seal"]==support_seal
    base,early=study.early_stages()
    pre,post=study.later_stages(base,early)
    rec=sponsor(base,early)
    paths={}
    core_cache={}
    bin_masks=lambda paired,which:[study.projection(mask,which) for mask in paired]
    raw=data["unconditional_raw_triple"]
    assert [raw[z]["mask"] for z in ("before","after")]==[255,126]
    for order,chain in data["path_summaries"].items():
        final=chain["final_result"]
        stage_words={}
        for kind,index in (("physical",3),("substituted",2)):
            before=bin_masks(final["per_bin_joint_masks"]["before"],index)
            after=bin_masks(final["per_bin_joint_masks"]["after"],index)
            exact=(before==[15,240] and after==[14,112])
            assert exact==final[kind=="physical" and "raw_8_to_6" or "substituted_8_to_6"]
            stage_words[kind]={"before_each_bin":list(map(words,before)),"after_each_bin":list(map(words,after)),
                               "removed_each_bin":[words(a&~b) for a,b in zip(before,after)],
                               "missing_before_in_licensed_bin":[words(expected&~observed) for expected,observed in zip((15,240),before)],
                               "per_bin_four_to_three":exact,
                               "all_pooled_post_pair_projections":two_place(after[0]|after[1])}
        missing=stage_words["physical"]["missing_before_in_licensed_bin"][0]
        # The second bin is the complement of the first. Complementing any
        # submitted certificate proves the second bin's missing counterpart.
        keys=[]
        for w in missing:
            key=(tuple(final["support"]),w)
            if key not in core_cache:
                core_cache[key]=absence_core(pre,len(base),final["support"],study.TARGETS[0],w)
            keys.append({"support":final["support"],"first_bin_word":w})
        paths[order]={"final_support":final["support"],"tables":stage_words,"before_absence_cores":keys}
    full=next(x for x in data["all_supports_in_rank_order"] if x["support"]==list(study.ORIGINALS))
    before,after=(bin_masks(full["per_bin_joint_masks"][which],3) for which in ("before","after"))
    return study.write("use_details.json",{"source_binding":study.ref(binding_path),"actual_sponsor":rec,
        "exact_named_words":{"before":[words(x) for x in before],"after":[words(x) for x in after],
                             "newly_removed_at_348":[words(x&~y) for x,y in zip(before,after)]},
        "final_paths":paths,"inclusion_minimal_before_absence_cores":list(core_cache.values()),
        "evidence_limit":"The two retained paths do not exhaust the independently selected roster of every inclusion-minimal pin set."})


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--frozen",required=True);p.add_argument("--support-seal",required=True)
    a=p.parse_args(); result=run(a.frozen,a.support_seal); print(json.dumps(study.ref(result)))
