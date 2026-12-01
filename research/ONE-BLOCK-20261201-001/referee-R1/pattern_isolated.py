"""Read arbitrary compatible strict triples of the isolated paired laws through level 12."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations, permutations
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

from pattern import HERE, RAW, block, embeddings, laws_of, roster, rows, sign_families
from pattern_uniform import ambiguous, majority_words, raw_laws, uv


def fits_grouping(triples):
    blocks = sorted({b for t in triples for b in t})
    if len(blocks)>9:
        return False
    if any(b!=c and set(b)&set(c) for b,c in combinations(blocks,2)):
        return False
    colors=(0,1,2)
    def place(i,assigned,counts):
        if i==len(triples):
            return True
        for perm in ((colors,) if not i else permutations(colors)):
            if any(b in assigned and assigned[b]!=c for b,c in zip(triples[i],perm)):
                continue
            filled=counts.copy()
            extra={b:c for b,c in zip(triples[i],perm) if b not in assigned}
            for c in extra.values():
                filled[c]+=1
            if max(filled)<=3 and place(i+1,assigned|extra,filled):
                return True
        return False
    return place(0,{},[0,0,0])


def stage_counts(s,data):
    stage=s["stage"]
    end=s["round"]
    pattern, = embeddings(stage,end)
    a,b,c,pairs=pattern
    mapping={a:0,b:1,c:2}
    for t,pair in enumerate(pairs):
        mapping.update(zip(pair,uv(t)))
    core=set(mapping)
    base=set(laws_of(pattern))
    extra_stage=[law for law in stage if block(*law) not in base]
    assert all(len(set(law)&core)<=1 for law in extra_stage)
    cl=[]
    for law in extra_stage:
        outside=set(law)-core
        cl.extend(([(x+1)*sign for x in outside] for sign in (1,-1)))
    with Solver(bootstrap_with=cl) as sat:
        assert sat.solve()
        positives={x-1 for x in sat.get_model() if x>0}-core
    assert all({x in positives for x in law if x not in core}=={False,True} for law in extra_stage)
    family={roster(*(block(*b) for b in h["blocks"])) for h in data["hits"]
            if all(x in core for b in h["blocks"] for x in b)}
    canonical={roster(*(block(*(mapping[v] for v in b)) for b in t)) for t in family}
    assert all(majority_words(t)==126 for t in canonical)
    all_blocks={b for t in canonical for b in t}
    laws=raw_laws(end)
    assert all(ambiguous(b,law) for b in all_blocks for law in laws)
    supports={t:set(x for b in t for x in b) for t in family}
    same_two=defaultdict(list)
    for t in family:
        for b,c in combinations(t,2):
            same_two[b,c].append(next(z for z in t if z not in (b,c)))
    two_shared=sum(not set(b)&set(c) for group in same_two.values() for b,c in combinations(group,2))
    pairs=sign_families(pattern)
    extensions=Counter()
    maxima=Counter()
    third_shared=Counter()
    ninth_fillers=Counter()
    total_fourths=0
    example=None
    for left,right in pairs:
        used=supports[left] | supports[right]
        fixed=set(left) | set(right)
        extras=[]
        for extra in family-{left,right}:
            if all(z in fixed or used.isdisjoint(z) for z in extra) and fits_grouping((left,right,extra)):
                extras.append(extra)
                third_shared[len(set(extra)&fixed)]+=1
                if len(set(extra)|fixed)==8:
                    free=core-(used|supports[extra])
                    ninth_fillers[sum(all(len(set(f)&set(law))<=1 for law in base)
                                      for f in combinations(free,3))]+=1
        extensions[len(extras)]+=1
        if extras and example is None:
            example=dict(seed=[left,right], third=min(extras))
        fourths=sum(fits_grouping((left,right,s,t)) for s,t in combinations(extras,2))
        total_fourths+=fourths
        maxima[4 if fourths else 3 if extras else 2]+=1
    persistent=None
    if end==12:
        chosen=example["seed"]+[example["third"]]
        named=[tuple(tuple(mapping[x] for x in b) for b in t) for t in chosen]
        used_blocks={b for t in named for b in t}
        assert len(used_blocks)==8
        cutoff=raw_laws(22)
        assert all(len(set(b)&set(g))<=1 and ambiguous(b,g) for b in used_blocks for g in cutoff)
        filler=(0,*uv(13))
        assert set(filler).isdisjoint(x for b in used_blocks for x in b)
        assert all(len(set(filler)&set(g))<=1 and ambiguous(filler,g) for g in raw_laws(23))
        persistent=dict(readings_in_canonical_raw_names=named, distinct_blocks=len(used_blocks),
                        last_fixed_level=12, last_locality_representative=22,
                        law_block_checks=len(used_blocks)*len(cutoff),
                        structural_ninth_at_level_thirteen=filler,
                        ninth_law_block_checks=len(raw_laws(23)))
    return dict(level=end,census_start=s["start"],core_laws=len(base),extra_stage_laws=len(extra_stage),
                universal_extension_ones=sorted(positives),required_exterior_law_overlap_at_most=1,
                arbitrary_isolated_strict_triples=len(family),isolated_single_law_tests=len(laws)*len(all_blocks),
                compatible_pairs_sharing_two_blocks=two_shared,displayed_sign_pairs=len(pairs),
                number_of_distinct_thirds_per_seed=dict(sorted(extensions.items())),
                maximum_through_seeds=dict(sorted(maxima.items())),
                common_blocks_of_third_with_seed=dict(sorted(third_shared.items())),
                number_of_structural_ninth_blocks_for_eight_used=dict(ninth_fillers),
                four_triples_through_a_seed=total_fourths,example=example,persistent=persistent)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot",action="store_true")
    parser.add_argument("--output",required=True,type=Path)
    opt=parser.parse_args()
    tic=perf_counter()
    stages={r["round"]:r for r in rows(RAW/"later_stages.jsonl.gz") if r["form"]=="MN" and r["start"]==1598
            and (not opt.pilot or r["round"]==8)}
    archived={r["round"]:r for f in (RAW/"later").glob("*.jsonl.gz") for r in rows(f)
              if r["form"]=="MN" and r["start"]==1598 and r["round"] in stages}
    outcomes=[stage_counts(s,archived[t]) for t,s in sorted(stages.items())]
    result=dict(inputs="raw laws and the associated complete named rosters on the 35-distinction round-eight census start",
                stages=outcomes,runtime_seconds=round(perf_counter()-tic,4))
    opt.output.write_text(json.dumps(result,indent=2)+"\n")
    print([(r["level"],r["arbitrary_isolated_strict_triples"],r["maximum_through_seeds"]) for r in outcomes])

if __name__=="__main__":
    main()
