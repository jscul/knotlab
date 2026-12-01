"""Exhaust all raw assignments and legal rosters of the small W1 carrier counterexample."""
import argparse
import gzip
import json
from pathlib import Path

from lower_controls import brute
from recount_view import HERE
from recount_witness import actual_witness


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("inventory",type=Path)
    p.add_argument("--output",type=Path,default=HERE/"recount_stage_witness_3878.json")
    args=p.parse_args()
    history=["W1",3878,3];key=None;later=[];last_sets={}
    with gzip.open(args.inventory,"rt") as rows:
        for r in map(json.loads,rows):
            for ref in r["refs"]:
                if ref[:3]==history:
                    later.append([ref[-1],r["triples"],r["sufficient_birth"],r["full_sufficient_birth"]])
                    if ref[-1]==4:key=(r["archive"],r["index"])
                    if ref[-1]==12:
                        _, sets, packed=r["inv"]
                        for a,b,c,n,flags in packed:
                            if flags==3:
                                group=tuple(sets[n]);last_sets[group]=last_sets.get(group,0)+1
    kind,stage_index=key
    with gzip.open(HERE/f"replay_stages_{kind}.jsonl.gz","rt") as rows:
        raw=json.loads(next(text for i,text in enumerate(rows) if i==stage_index))
    rosters,eligible=brute(raw["stage"],raw["n_start"])
    assert len(rosters)==1
    blocks,(needed,alone)=next(iter(rosters.items()))
    assert not alone
    out=actual_witness(raw["stage"],blocks,list(needed),history+[4],raw["n_start"])
    out["literal_whole_stage_check"]=dict(candidate_rosters_after_single_law_ambiguity=eligible,strict_rosters=len(rosters))
    out["later_reads"]=sorted(later)
    out["round_twelve_fully_held_sufficient_law_sets"]=[dict(laws=s,rosters=count) for s,count in sorted(last_sets.items())]
    args.output.write_text(json.dumps(out,indent=1)+"\n")

if __name__=="__main__":main()
