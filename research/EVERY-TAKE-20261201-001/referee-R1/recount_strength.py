"""Reconcile the successive first-layer tests by stage, complete history, and complete start."""
import argparse
from collections import Counter,defaultdict
import json
from pathlib import Path
from recount_view import HERE,results
from replay_growth import iter_saved
LEVELS=("birth_needed","sufficient_birth","full_sufficient_birth")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("runs",nargs="+",type=Path);p.add_argument("--output",type=Path,default=HERE/"recount_strength.json")
    a=p.parse_args()
    planned={};meta={}
    for r in iter_saved():
        k=(r["mode"],r["start"],r["history"])
        planned[k]=set(d["round"] for d in r.get("rounds",[]) if "triples" in d)
        meta[k]=(r.get("outcome"),r["deviation"])
    checked={};by_hist=defaultdict(dict);counts_by_hist=defaultdict(dict)
    for run in a.runs:
        if not (run/"results.jsonl").exists():continue
        for r in results(run):
            for arm,i,h,s in r["refs"]:
                ref=(arm,i,h,s)
                value=tuple(r[l]>0 for l in LEVELS)
                assert ref not in checked or value==checked[ref]
                checked[ref]=value;by_hist[arm,i,h][s]=value
                counts_by_hist[arm,i,h][s]=tuple(r[l] for l in LEVELS)
    def add(d,tag,v):
        d[tag+"_total"]+=1
        for l,t in zip(LEVELS,v):d[tag+"_with_"+l]+=t
    counts=defaultdict(Counter)
    lost={"stages_losing_sufficiency":[],"stages_losing_full_holdings":[],
          "histories_losing_sufficiency":[],"histories_losing_full_holdings":[],
          "starts_losing_sufficiency":[],"starts_losing_full_holdings":[]}
    for ref,v in checked.items():
        add(counts[ref[0]],"stage",v)
        if v[0] and not v[1]:lost["stages_losing_sufficiency"].append(ref)
        if v[1] and not v[2]:lost["stages_losing_full_holdings"].append(ref)
    starts=defaultdict(list);pending_starts=set()
    for k,rounds in planned.items():
        arm,i,h=k
        if meta[k][0]=="not finished (time)" or rounds!=set(by_hist[k]):
            pending_starts.add((arm,i));continue
        vals=[any(v[j] for v in by_hist[k].values()) for j in range(3)]
        starts[arm,i].append(vals)
        add(counts[arm],"history",vals)
        if vals[0] and not vals[1]:lost["histories_losing_sufficiency"].append(dict(history=k,stages=by_hist[k],rosters_by_level=counts_by_hist[k]))
        if vals[1] and not vals[2]:lost["histories_losing_full_holdings"].append(dict(history=k,stages=by_hist[k],rosters_by_level=counts_by_hist[k]))
    for key,each in starts.items():
        arm,i=key
        if key in pending_starts:continue
        vals=[any(v[j] for v in each) for j in range(3)]
        add(counts[arm],"start",vals)
        if vals[0] and not vals[1]:lost["starts_losing_sufficiency"].append(key)
        if vals[1] and not vals[2]:lost["starts_losing_full_holdings"].append(key)
    a.output.write_text(json.dumps(dict(counts=counts,**lost),indent=1)+"\n")
    print({k:len(v) for k,v in lost.items()})
    for k,v in lost.items():
        if v:print(k,v[:1])

if __name__=="__main__":main()
