"""Compare the complete constructive search and individual deletions with raw truth tables."""
import json
from itertools import combinations
from pathlib import Path
from random import Random

from lower import exclusions, indices, read_stage
HERE=Path(__file__).resolve().parent


def brute(stage, n_start):
    n=1+max(x for k in stage for x in k)
    states=(1<<(1<<n))-1
    column=[sum(1<<s for s in range(1<<n) if (s>>v)&1) for v in range(n)]
    legal=[]
    for law in stage:
        zeros=ones=states
        for v in law:
            ones &= column[v]
            zeros &= states^column[v]
        legal.append(states^ones^zeros)
    valid=states
    for m in legal:valid &= m
    omit=[]
    for j in range(len(stage)):
        d=states
        for i,x in enumerate(legal):
            if i!=j:d &= x
        omit.append(d)
    blocks=[]
    words={}
    for block in combinations(range(n),3):
        if any(len(set(k)&set(block))>=2 for k in stage):continue
        a,b,c=(column[i] for i in block)
        w=(a&b)|(b&c)|(a&c)
        for k in stage:
            ambiguous=False
            for s in range(1<<len(k)):
                view=valid
                for i,v in enumerate(k):view &= column[v] if s>>i&1 else states^column[v]
                if view&w and view&(states^w):ambiguous=True;break
            if not ambiguous:break
        else:
            blocks.append(block);words[block]=w
    got={};count=0
    for triple in combinations(blocks,3):
        if len(set().union(*triple))!=9:continue
        count+=1
        w=[words[b] for b in triple];seen=[]
        for s in range(8):
            v=states
            for i,x in enumerate(w):v &= x if s>>i&1 else states^x
            seen.append(v)
        if [i for i,s in enumerate(seen) if s&valid]!=[1,2,3,4,5,6]:continue
        needed=tuple(j for j,d in enumerate(omit) if seen[0]&d)
        alone=states
        for j in needed:alone &= legal[j]
        got[triple]=(needed,not bool(seen[0]&alone))
    return got,count


def main():
    controls=[[[1,4,7],[2,5,8],[0,4,8],[0,5,7],[0,3,6]],
              [[0,3,6],[1,3,6],[1,4,8],[1,5,7],[2,4,8],[2,5,7]],
              [[0,1,2],[0,3,6],[1,4,5],[2,7,8],[3,4,5],[1,6,7],[0,8,9],[1,9,10]],[[0,3,6],[0,4,7],[1,4,8],[2,5,6],[2,3,7]],
              [[0,2,5],[0,4,6],[1,3,8],[2,4,7],[5,8,9],[1,6,9]],
              [[0,1,2],[0,3,4],[1,5,6],[2,7,8],[3,6,7],[4,5,8]],
              [[0,1,2],[1,3,4],[0,3,5],[0,4,6],[4,5,7],[3,6,8],
               [6,7,9],[5,8,10]]]
    rng=Random(22763)
    for n in (9,10,11):
        for j in range(9):
            laws=[sorted(rng.sample(range(n),3+j%2)) for _ in range(5+j%5)]
            if set().union(*laws)==set(range(n)):controls.append(laws)
    coverage=[]
    for stage in controls:
        baseline,count=brute(stage,3)
        out=read_stage(stage,3)
        computed={tuple(sorted(r)):(tuple(d),a) for r,d,a in zip(out["triples"],out["needed"],out["alone"])}
        if computed!=baseline:raise ValueError((stage,computed,baseline))
        sparse,_=exclusions(stage,1+max(v for row in stage for v in row),True)
        counterfactual={tuple(sorted(tuple(indices(b)) for b in r[:3])):tuple(indices(r[3])) for r in sparse}
        assert all(counterfactual[r]==needed for r,(needed,_) in baseline.items())
        keys=list(baseline)
        both=sign=0;bearing=set()
        for a,b in combinations(keys,2):
            common=set(a)&set(b)
            if len(common)==2:both+=1
            if len(common)!=1:continue
            if set().union(*(set(q) for q in a if q not in common)).isdisjoint(
               set().union(*(set(q) for q in b if q not in common))):
                sign+=1;bearing.update(common)
        assert (sign,both,bearing)==(out["sign_pairs"],out["share_two"],set(out["sign_blocks"]))
        coverage.append(dict(laws=stage,eligible_after_locality=count,strict=len(keys),
                             pairs_sharing_two=both,sign_pairs=sign))
    (HERE/"lower_controls.json").write_text(json.dumps(coverage,indent=1)+"\n")
    print(len(coverage),sum(d["eligible_after_locality"] for d in coverage),sum(d["strict"] for d in coverage))

if __name__=="__main__":
    main()
