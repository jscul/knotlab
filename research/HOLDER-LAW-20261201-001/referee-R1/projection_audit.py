"""Cross-check the projected clauses against truth tables on a separate sample of actual and positive stages."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from random import Random
from time import perf_counter

from growth_replay import FORMS, iter_stages, load_sample
import strict_recount as target

HERE = Path(__file__).resolve().parent


def literal_projection(laws, n):
    size = 1 << n
    full = size-1
    possible = bytearray(size)
    states = 0
    for word in range(size):
        if all(word & law not in (0,law) for law in laws):
            possible[full ^ word] = 1
            states += 1
    for bit in range(n):
        distance = 1 << bit
        for base in range(0,size,2*distance):
            for i in range(base,base+distance):
                possible[i] |= possible[i+distance]
    return possible,states


def audit(label, stage, check_rosters):
    laws,names=target.encode(stage); n=len(names)
    possible,states=literal_projection(laws,n)
    exclusions=target.project_strict_zeros(laws,n)
    tests=impossible=0
    for size in range(min(6,n)+1):
        for elements in combinations(range(n),size):
            m=sum(1<<x for x in elements)
            if any((law & m).bit_count()>3 for law in laws):
                continue
            predicted=not any(c & m == c for c in exclusions)
            assert bool(possible[m]) == predicted,(label,m,exclusions)
            tests += 1
            impossible += int(not predicted)
    out={'case':label,'distinctions':n,'allowed_states':states,'prescriptions':tests,'nonextendible':impossible}
    if check_rosters:
        blocks=[sum(1<<d for d in b) for b in combinations(range(n),3)]
        blocks=[m for m in blocks if all((m & k).bit_count() <= 1 for k in laws)]
        pins={m:[m ^ (1<<d) for d in range(n) if m & (1<<d)] for m in blocks}
        successes=set(); triads=0
        for a,b,c in combinations(blocks,3):
            if (a|b|c).bit_count()!=9:
                continue
            triads += 1
            if all(not possible[x|y|z] for x in pins[a] for y in pins[b] for z in pins[c]):
                successes.add(tuple(sorted((a,b,c))))
        detected,_,_=target.all_equal_forbidden(laws,n,exclusions)
        assert detected == successes,(label,detected,successes)
        out.update(strict_rosters=triads,rosters_excluding_equal=len(successes))
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--pilot',action='store_true');args=p.parse_args()
    started=perf_counter();rng=Random(739864)
    sample=load_sample(); order=list(sample);rng.shuffle(order)
    distinct=set();cases=[];count=Counter()
    for i in order:
        for f in FORMS:
            for t,stage in iter_stages(sample[i],f):
                n=len(set().union(*stage))
                if not t or not 9<=n<=16 or stage in distinct or count[n]>=(1 if args.pilot else 5):
                    continue
                distinct.add(stage);count[n]+=1
                cases.append(audit([f,i,t],stage,n<=13))
        if len(cases)>=(8 if args.pilot else 40):
            break
    serial=json.loads((HERE/'serial_counts.json').read_text())['serial_search']['any pair, open start and every law needed']['witness']['stage']
    for label,base in [('serial census witness',serial),('five-knot control',target.G5),('six-knot control',target.C6)]:
        for k,extra in enumerate([(),((0,9,10,11,12,13),)]):
            cases.append(audit([label,k],tuple(map(tuple,base))+extra,True))
    result={'sample_seed':739864,'sample_description':'First five distinct formed stages per size nine through sixteen in shuffled start order, oldest/newest/restricted-floor then chronological. Full roster cross-check through thirteen distinctions, plus all six positive controls including larger arities.', 'cases':cases,'totals':{k:sum(r.get(k,0) for r in cases) for k in ['prescriptions','nonextendible','strict_rosters','rosters_excluding_equal']},'seconds':round(perf_counter()-started,2)}
    print(result['totals'],result['seconds'])
    if not args.pilot:
        (HERE/'projection_checks.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
