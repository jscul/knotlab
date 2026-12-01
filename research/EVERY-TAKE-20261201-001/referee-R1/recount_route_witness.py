"""Certify a whole route-weighted history losing the needed-laws sufficiency test."""
import argparse
from collections import Counter
import gzip
from itertools import product
import json
from pathlib import Path
from recount_view import HERE
from recount_witness import actual_witness


def certificate(rows):
    by_round={};other_draws={h:[] for h in range(5)}
    for r in rows:
        for arm,start,h,t in r["refs"]:
            if arm=="ROUTES" and start==388:
                other_draws.setdefault(h,[]).append([t,r["birth_needed"],r["sufficient_birth"],r["full_sufficient_birth"]])
                if h==1:by_round[t]=r
    assert sorted(by_round)==[4,6,8,10,12]
    needed_stage_keys={(r["archive"],r["index"]) for r in by_round.values()}
    stages={}
    for kind in {k for k,_ in needed_stage_keys}:
        for i,text in enumerate(gzip.open(HERE/f"replay_stages_{kind}.jsonl.gz","rt")):
            if (kind,i) in needed_stage_keys:stages[kind,i]=json.loads(text)
    examples=[]
    for t in (8,10,12):
        r=by_round[t];raw=stages[r["archive"],r["index"]]
        assert r["triples"]==r["birth_needed"]==1 and r["sufficient_birth"]==0
        blocks,sets,packed=r["inv"];a,b,c,j,flags=packed[0]
        assert flags==2
        votes=[blocks[b0] for b0 in (a,b,c)]
        examples.append(actual_witness(raw["stage"],votes,sets[j],["ROUTES",388,1,t],raw["n_start"]))
    first=examples[0];needed=first["individually_needed"]
    laws=[first["raw_laws"][j] for j in needed]
    names=sorted(set().union(*map(set,laws)))
    assert set(names)==set().union(*map(set,first["blocks"])) and len(names)==9
    counts=Counter()
    for bits in product((0,1),repeat=9):
        state=dict(zip(names,bits))
        if all(len({state[x] for x in k})==2 for k in laws):
            word="".join(str(int(sum(state[x] for x in b)>=2)) for b in first["blocks"])
            counts[word]+=1
    return dict(archived_history_index=1,census_entry=388,draw_index_from_zero=True,
                counts_per_draw_round_birth_needed_sufficient_full={h:sorted(data) for h,data in other_draws.items()},
                needed_distinctions=names,needed_laws=laws,assignments_on_nine_names=512,
                needed_laws_alone_word_counts=dict(sorted(counts.items())),rounds=examples)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("inventory",type=Path);p.add_argument("--output",type=Path,default=HERE/"recount_history_witness_388.json")
    a=p.parse_args()
    with gzip.open(a.inventory,"rt") as records:d=certificate(map(json.loads,records))
    a.output.write_text(json.dumps(d,indent=1)+"\n")

if __name__=="__main__":main()
