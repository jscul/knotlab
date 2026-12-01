"""Compare fresh inventories with every stored numerical lower-stage field."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path

from recount_view import HERE, expanded, results
from replay_growth import iter_saved

FIELDS={"triples":"triples","birth_needed":"with a birth needed",
        "sign_pairs":"sign pairs","share_two":"pairs sharing two blocks",
        "disjoint":"two disjoint sign-bearing blocks"}
TAGS=["triples","birth_needed","sufficient_birth","full_sufficient_birth","sign_pairs","disjoint"]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("runs",nargs="+",type=Path)
    p.add_argument("--output",type=Path,default=HERE/"recount_summary.json")
    p.add_argument("--sign-out",type=Path)
    p.add_argument("--inventory",type=Path)
    p.add_argument("--missing-keys",type=Path)
    args=p.parse_args()

    archives={k:[json.loads(q) for q in gzip.open(HERE/f"replay_stages_{k}.jsonl.gz","rt")]
              for k in ("stored","signs","other")}
    expected={}
    history_kind={}
    all_hist=Counter()
    denominator=Counter()
    for r in iter_saved():
        arm,i,h=r["mode"],r["start"],r["history"]
        history_kind[(arm,i,h)]=("DEV newest controls" if not r["deviation"] else "DEV one-take departures") if arm=="DEV" else arm
        all_hist[arm]+=1
        for d in r.get("rounds",[]):
            if "triples" in d:
                expected[arm,i,h,d["round"]]=d
                denominator[arm]+=1
    checked=set()
    seen_refs=set()
    errors=[]
    by_arm=defaultdict(Counter)
    by_history=defaultdict(Counter)
    first_sign={}
    examples=[]
    watch=set()
    sign_out=gzip.open(args.sign_out,"wt",compresslevel=3) if args.sign_out else None
    inv_out=gzip.open(args.inventory,"wt",compresslevel=4) if args.inventory else None
    for run in args.runs:
        if not (run/"results.jsonl").exists():continue
        for r in results(run):
            key=(r["archive"],r["index"])
            if key in checked:continue
            checked.add(key)
            block_counts = [0] * len(r["inv"][0])
            for a,b,c,_,_ in r["inv"][2]:
                block_counts[a] += 1
                block_counts[b] += 1
                block_counts[c] += 1
            r["share_one"] = sum(n*(n-1)//2 for n in block_counts) - 2*r["share_two"]
            assert r["share_one"] >= r["sign_pairs"]
            if r["sign_pairs"] and sign_out:
                sign_out.write(json.dumps(expanded(r,archives),separators=(",",":"))+"\n")
            if inv_out:inv_out.write(json.dumps(r,separators=(",",":"))+"\n")
            for arm,i,h,s in r["refs"]:
                ref=(arm,i,h,s)
                assert ref not in seen_refs
                seen_refs.add(ref)
                old=expected[ref]
                labels=[arm] if arm!="DEV" else [arm, history_kind[arm,i,h]]
                for k,f in FIELDS.items():
                    if r[k]!=old[f]:errors.append(dict(ref=ref,field=f,stored=old[f],fresh=r[k]))
                if len(r["sign_blocks"])!=old["sign-bearing blocks"]:
                    errors.append(dict(ref=ref,field="sign-bearing blocks",stored=old["sign-bearing blocks"],fresh=len(r["sign_blocks"])))
                for label in labels:
                    sums=by_arm[label]
                    sums["stage_appearances"]+=1
                    sums["local_rejections"]+=r["local_rejections"]
                    sums["zero_excluding_rosters"]+=r["projection"][0]
                    sums["all_six_words"]+=r["six_words"]
                    for tag in TAGS:
                        sums[tag]+=r[tag]
                        sums["stages_with_"+tag]+=bool(r[tag])
                        by_history[label,i,h][tag]+=r[tag]
                    if r["sign_pairs"]:
                        first_sign.setdefault((label,i,h),[]).append(s)
                    sums["pairs_sharing_exactly_one_block"]+=r["share_one"]
                    sums["pairs_sharing_exactly_two_blocks"]+=r["share_two"]
                    sums["stages_with_any_one_block_share"]+=bool(r["share_one"])
                    sums["stages_with_any_two_block_share"]+=bool(r["share_two"])
                if r["sufficient_birth"]<r["birth_needed"] and len(examples)<8 and (arm,i) not in watch:
                    watch.add((arm,i))
                    blocks,needs,packed=r["inv"]
                    a,b,c,j,flags=next(x for x in packed if not x[-1]&1 and needs[x[-2]] and needs[x[-2]][-1]>=r["n_start"])
                    examples.append(dict(ref=ref,stage=archives[r["archive"]][r["index"]]["stage"],n_start=r["n_start"],
                                         roster=[blocks[a],blocks[b],blocks[c]],needed=needs[j],full=bool(flags&2)))
    for f in (sign_out,inv_out):
        if f:f.close()
    starts=defaultdict(set)
    for (label,i,h),hst in by_history.items():
        for tag in TAGS:
            if hst[tag]:
                by_arm[label]["histories_with_"+tag]+=1
                starts[label,tag].add(i)
    for (label,tag),ids in starts.items():by_arm[label]["starts_with_"+tag]=len(ids)
    missing=Counter(ref[0] for ref in expected.keys()-seen_refs)
    if args.missing_keys:
        missing_keys=[(k,i) for k,rows in archives.items() for i in range(len(rows)) if (k,i) not in checked]
        args.missing_keys.write_text(json.dumps(missing_keys)+"\n")
    sign_first=defaultdict(Counter)
    for (label,i,h),rr in first_sign.items():sign_first[label][min(rr)]+=1
    summary=dict(stored_history_rows=all_hist,scheduled_stage_appearances=denominator,
                 unique_input_stages={k:len(v) for k,v in archives.items()},distinct_checked_stages=len(checked),
                 checked_appearances=len(seen_refs),remaining_appearances=missing,raw_field_disagreements=errors,
                 compared_stored_fields=list(FIELDS.values())+["sign-bearing blocks"],
                 raw_field_comparisons=(len(FIELDS)+1)*len(seen_refs),
                 by_arm=by_arm,first_sign_rounds=sign_first,
                 birth_needed_but_insufficient_examples=examples)
    args.output.write_text(json.dumps(summary,indent=1)+"\n")
    print("checked",len(checked),len(seen_refs),"missing",dict(missing),"field disagreements",len(errors))

if __name__=="__main__":
    main()
