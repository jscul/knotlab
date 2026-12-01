"""Find an explicit equal word allowed by the individually needed laws alone."""
import argparse
import gzip
from itertools import combinations
import json
from pathlib import Path
from pysat.solvers import Solver
from recount_view import HERE,results


def actual_witness(stage, blocks, needed, ref, nstart):
    names=sorted(set().union(*map(set,stage)))
    ix={v:i+1 for i,v in enumerate(names)}
    laws=[tuple(ix[v] for v in k) for k in stage]
    read=[]
    for j,b in enumerate(blocks):
        output=len(names)+1+j
        for a,c in combinations([ix[v] for v in b],2):
            read.extend(([-a,-c,output],[a,c,-output]))
    def model(ids,upper):
        clauses=[row for j in ids for row in (laws[j],[-v for v in laws[j]])]
        with Solver(name="g3",bootstrap_with=clauses+read) as solver:
            ok=solver.solve(assumptions=[(1 if v=="1" else -1)*(len(names)+1+j) for j,v in enumerate(upper)])
            if not ok:return None
            ones={k for k in solver.get_model() if k>0}
            assignment={v:int(ix[v] in ones) for v in names}
            assert all(len({assignment[v] for v in stage[j]})==2 for j in ids)
            assert "".join(str(int(sum(assignment[v] for v in b)>=2)) for b in blocks)==upper
            return "".join(str(assignment[v]) for v in names)
    full=list(range(len(laws)))
    removal=[model([i for i in full if i!=j],"000") for j in full]
    assert [i for i,w in enumerate(removal) if w is not None]==needed
    allowed={w:model(full,w) for w in ("000","001","010","011","100","101","110","111")}
    assert allowed["000"] is None and allowed["111"] is None
    assert all(allowed[w] for w in ("001","010","011","100","101","110"))
    restricted=model(needed,"000")
    assert restricted is not None
    experiment = {}
    if len(names) <= 19:
        masks = [sum(1 << (ix[v]-1) for v in k) for k in stage]
        block_masks = [sum(1 << (ix[v]-1) for v in b) for b in blocks]
        total=[0]*8;just_needed=[0]*8;after_deletion=[0]*len(laws)
        for state in range(1 << len(names)):
            violations = [i for i,k in enumerate(masks) if state&k in (0,k)]
            word = sum(int((b&state).bit_count()>=2)<<(2-i) for i,b in enumerate(block_masks))
            if not violations:total[word]+=1
            if not any(i in needed for i in violations):just_needed[word]+=1
            if word==0 and len(violations)==1:after_deletion[violations[0]]+=1
        assert [i for i,n in enumerate(after_deletion) if n]==needed
        assert just_needed[0]>0 and total[0]==total[7]==0 and min(total[1:7])>0
        experiment=dict(assignments_tried=1<<len(names),word_order=["000","001","010","011","100","101","110","111"],
                        full_stage_word_counts=total,needed_alone_word_counts=just_needed,
                        equal_zero_counts_by_deleted_law=after_deletion)
    return dict(literal_truth_table=experiment,reference=ref,start_knots=nstart,law_numbers_start_at=0,raw_laws=stage,blocks=blocks,
                individually_needed=needed,ordered_distinction_names=names,full_stage_word_witnesses=allowed,
                equal_word_witness_by_deleted_law=removal,needed_laws_alone_witness_000=restricted)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("runs",nargs="+",type=Path);p.add_argument("--output",type=Path,default=HERE/"recount_carrier_witness.json")
    p.add_argument("--no-sufficient-roster",action="store_true")
    args=p.parse_args();best=None;sample=None;stage_counts=None
    archive={k:[json.loads(s) for s in gzip.open(HERE/f"replay_stages_{k}.jsonl.gz","rt")] for k in ("stored","signs","other")}
    for run in args.runs:
        if not (run/"results.jsonl").exists():continue
        for row in results(run):
            if row["sufficient_birth"]==row["birth_needed"]:continue
            if args.no_sufficient_roster and row["sufficient_birth"]:continue
            raw=archive[row["archive"]][row["index"]]
            names={v for law in raw["stage"] for v in law}
            blocks,needs,rosters=row["inv"]
            for a,b,c,j,flags in rosters:
                if flags&1 or not needs[j] or needs[j][-1]<row["n_start"]:continue
                key=(len(names),len(raw["stage"]),len(needs[j]),tuple(row["refs"][0]),j,a,b,c)
                if best is None or key<best:
                    best=key
                    sample=(raw["stage"],[blocks[i] for i in (a,b,c)],needs[j],row["refs"][0],row["n_start"])
                    stage_counts={k:row[k] for k in ("triples","birth_needed","sufficient_birth","full_sufficient_birth")}
    if sample is None:raise ValueError("no birth-needed failure in input")
    d=actual_witness(*sample);d["all_rosters_on_this_stage"]=stage_counts
    args.output.write_text(json.dumps(d,indent=1)+"\n")
    print(d["reference"],len(d["ordered_distinction_names"]),d["individually_needed"],d["needed_laws_alone_witness_000"])

if __name__=="__main__":main()
