"""A shared block in two copies of a five-law stage gives a hand-built sign."""
from itertools import combinations
import json
from pathlib import Path
from lower import read_stage
HERE=Path(__file__).resolve().parent
BASE=((1,4,7),(2,5,8),(0,4,8),(0,5,7),(0,3,6))


def main():
    copied=tuple(tuple(v if v<3 else v+6 for v in row) for row in BASE)
    stage=BASE+copied
    trial=read_stage(stage,5)
    masks=[sum(1<<v for v in row) for row in stage]
    states=[s for s in range(1<<15) if all(s&k not in (0,k) for k in masks)]
    triples=[tuple(sorted(r)) for r in trial['triples']]
    observed={}
    for blocks in triples:
        votes=[sum(1<<v for v in b) for b in blocks]
        words={tuple(int((s&b).bit_count()>=2) for b in votes) for s in states}
        assert len(words)==6 and (0,0,0) not in words and (1,1,1) not in words
        for i,b in enumerate(votes):
            for k in masks:
                vals=[{s&k for s in states if ((s&b).bit_count()>=2)==q} for q in (False,True)]
                assert vals[0]&vals[1]
        observed[blocks]=sorted(words)
    pairs=[]
    for u,v in combinations(triples,2):
        common=set(u)&set(v)
        if len(common)!=1:continue
        a=set().union(*(set(b) for b in u if b not in common))
        b=set().union(*(set(b) for b in v if b not in common))
        if a.isdisjoint(b):pairs.append((u,v))
    assert len(pairs)==8==trial['sign_pairs']
    # Recode the distinction names and permute laws within the two groups.
    labels={v:(2005-17*v)**3 for v in range(15)}
    inverse={a:v for v,a in labels.items()}
    permutation=(4,0,3,1,2,6,9,5,8,7)
    renamed=[[labels[v] for v in stage[j]] for j in permutation]
    again=read_stage(renamed,5)
    restored={tuple(sorted(tuple(sorted(inverse[v] for v in b)) for b in t)):
              (tuple(sorted(permutation[j] for j in d)),alone,full)
              for t,d,alone,full in zip(again["triples"],again["needed"],again["alone"],again["full"])}
    original={tuple(sorted(t)):(tuple(d),alone,full)
              for t,d,alone,full in zip(trial["triples"],trial["needed"],trial["alone"],trial["full"])}
    assert original==restored and again["sign_pairs"]==len(pairs)
    (HERE/'lower_sign_control.json').write_text(json.dumps(dict(stage=stage,all_assignments=1<<15,
                allowed_states=len(states),strict_triples=len(triples),direct_sign_pairs=len(pairs),
                explicit_pair=pairs[0],distinct_name_and_law_order_recoding=True,all_six_unequal_words_per_triple=True,all_single_law_ambiguities=True),indent=1)+'\n')
    print(len(states),len(triples),len(pairs))
if __name__=='__main__':main()
