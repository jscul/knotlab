"""Challenge marked-word pruning with all isolated round-twelve positives and side swaps."""
import argparse
from collections import Counter
from itertools import permutations
import json
from pathlib import Path
from subprocess import PIPE, run
from time import perf_counter

from pattern import HERE, RAW, block, roster, rows
from pattern_uniform import majority_words, raw_laws, uv


def read_rosters(end=12):
    counts=json.loads((HERE/"pattern_counts.json").read_text())
    entry=next(s for s in counts["stages"] if s["round"]==end and s["start"]==1598)
    a,b,c,pairs=entry["pattern"]
    names={a:0,b:1,c:2}
    for t,pair in enumerate(pairs):
        names.update(zip(pair,uv(t)))
    data=next(r for f in (RAW/"later").glob("*.jsonl.gz") for r in rows(f)
              if r["form"]=="MN" and r["start"]==1598 and r["round"]==end)
    return {roster(*(block(*(names[n] for n in b)) for b in h["blocks"])) for h in data["hits"]
            if all(n in names for b in h["blocks"] for n in b)}


def side_swaps(r):
    for which,b in enumerate(r):
        for n in b:
            if n<3:
                continue
            other=3+((n-3)^1)
            if any(other in z for z in r):
                continue
            changed=block(*(other if x==n else x for x in b))
            yield roster(*(changed if i==which else q for i,q in enumerate(r)))


def encode(r, order, end):
    colors={n:i for i,b in zip(order,r) for n in b}
    raw_names=[0,1,2,*uv(0),*reversed(uv(1))]
    for t in range(2,end+1):
        raw_names.extend(reversed(uv(t)) if t%2 else uv(t))
    return " ".join(map(str,[end,*(colors.get(n,0) for n in raw_names)]))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary",required=True,type=Path)
    p.add_argument("--pilot",action="store_true")
    p.add_argument("--output",required=True,type=Path)
    args=p.parse_args()
    tic=perf_counter()
    end=12
    sources=sorted(read_rosters(end))
    if args.pilot:
        sources=sources[:8]
    all_rosters={q for r in sources for q in side_swaps(r)} | set(sources)
    raw=raw_laws(end)
    eligible=sorted(r for r in all_rosters if all(len(set(b)&set(law))<=1 for b in r for law in raw))
    expected=[]
    cases=[]
    masks=Counter()
    for r in eligible:
        mask=majority_words(r)
        masks[mask]+=1
        for order in permutations((1,2,3)):
            cases.append(encode(r,order,end))
            expected.append(int((mask & 1)==0))
    seen=run([args.binary],input="\n".join(cases)+"\n",stdout=PIPE,check=True,text=True)
    observed=[int(l.split()[1]) for l in seen.stdout.splitlines() if l.startswith("roster ")]
    assert observed==expected
    result=dict(level=end,input_isolated_strict_rosters=len(sources),structurally_eligible_rosters=len(eligible),
                alternatives="swap one raw pair member; keep every structurally eligible result",
                exact_word_masks=dict(masks),permutations_per_roster=6,tests=len(expected),
                acceptances=sum(observed),rejections=len(observed)-sum(observed),
                runtime_seconds=round(perf_counter()-tic,3))
    args.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result))

if __name__=="__main__":
    main()
