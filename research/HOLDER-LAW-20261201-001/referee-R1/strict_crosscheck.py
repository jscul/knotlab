"""Compare projection, cover search, locality and deletion against explicit states."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from random import Random
import resource
from time import perf_counter
from growth_replay import FORMS, iter_stages, load_sample
from strict_recount import C6, G5, HERE, encode, inspect_stage, project_strict_zeros


def measure(stage):
    names=sorted(set().union(*stage))
    index={x:i for i,x in enumerate(names)}
    support=[set(index[x] for x in k) for k in stage]
    masks=[sum(1<<x for x in k) for k in support]
    n=len(names)
    allowed=[]
    deletions=[[] for k in support]
    for s in range(1<<n):
        failed=[j for j,k in enumerate(masks) if s&k in (0,k)]
        if not failed:
            allowed.append(s)
        elif len(failed)==1:
            deletions[failed[0]].append(s)
    full=(1<<len(allowed))-1
    raw_columns=[sum(1<<j for j,s in enumerate(allowed) if s&(1<<x)) for x in range(n)]
    projected=project_strict_zeros(encode(stage)[0], n)
    tested=0
    for size in range(min(n,6)+1):
        for group in combinations(range(n),size):
            zero=sum(1<<x for x in group)
            if any((k&zero).bit_count()>3 for k in masks):
                continue
            witnesses=full
            for x in group:
                witnesses &= ~raw_columns[x]
            assert bool(witnesses) == (not any(c&zero==c for c in projected)), (stage,group,projected)
            tested+=1
    blocks=[]
    for group in combinations(range(n),3):
        if any(len(k.intersection(group))>1 for k in support):
            continue
        m=sum(1<<x for x in group)
        column=sum(1<<j for j,s in enumerate(allowed) if (s&m).bit_count()>=2)
        local=[]
        for j,k in enumerate(masks):
            tables={}
            for s in allowed:
                tables.setdefault(s&k,set()).add((s&m).bit_count()>=2)
            if all(len(v)==1 for v in tables.values()):
                local.append(j)
        blocks.append((m,column,local,tuple(names[x] for x in group)))
    absent={}
    qualifying={}
    opportunities=0
    for a,b,c in combinations(blocks,3):
        roster=(a,b,c)
        if (a[0]|b[0]|c[0]).bit_count()!=9:
            continue
        opportunities+=1
        if a[1]|b[1]|c[1] != full:
            continue
        key=tuple(sorted(x[3] for x in roster))
        words=set()
        for s in allowed:
            words.add(''.join(str(int((s&x[0]).bit_count()>=2)) for x in roster))
        need=tuple(i for i,states in enumerate(deletions)
                   if any(len({(s&x[0]).bit_count()>=2 for x in roster})==1 for s in states))
        local=tuple(sorted((x[3],j) for x in roster for j in x[2]))
        absent[key]=need, tuple(sorted(words)), local
        if words=={'001','010','011','100','101','110'} and all(not x[2] for x in roster):
            qualifying[key]=need
    actual=inspect_stage(stage,len(stage)-1)
    hits={tuple(sorted(tuple(b) for b in item['blocks'])):tuple(item['needed_laws']) for item in actual['hits']}
    found={}
    for rec in actual['hits']+actual.get('rejected_after_cover',[]):
        order=sorted(range(3),key=lambda i:tuple(rec['blocks'][i]))
        key=tuple(tuple(rec['blocks'][i]) for i in order)
        words=tuple(sorted(''.join(w[i] for i in order) for w in rec['upper_words']))
        local=tuple(sorted((tuple(rec['blocks'][i]),j) for i,j in rec['local_readings']))
        found[key]=tuple(rec['needed_laws']),words,local
    assert qualifying==hits and found==absent and bool(opportunities)==actual['eligible'], stage
    return {'distinctions':n,'laws':len(stage),'states':len(allowed),'tested_zero_prescriptions':tested,
            'structural_rosters':opportunities,'rosters_excluding_zero':len(absent),'strict_hits':len(hits),
            'excluded_rosters_with_a_local_reading':sum(bool(x[2]) for x in absent.values()),
            'excluded_rosters_with_fewer_than_six_words':sum(len(x[1])<6 for x in absent.values())}


def cases():
    yield 'five-law positive',G5
    yield 'six-law positive',C6
    for name,base in [('five-law',G5),('six-law',C6)]:
        for i in range(len(base)):
            yield f'{name} single deletion {i}',base[:i]+base[i+1:]
    yield 'a spare distinction in each block',((0,3,6),(0,4,7),(1,3,7),(1,4,6),(2,5,8))
    yield 'four private places on an added law',G5+((2,9,10,11,12),)
    yield 'duplicate law',G5+(G5[0],)
    # The six pairs of four auxiliaries in their three perfect matchings.
    # Two laws for each terminal force the three terminals equal.
    pairings=((9,10,11,12),(9,11,10,12),(9,12,10,11))
    def force_equal(terminals):
        return tuple((x,*p[i:i+2]) for x,p in zip(terminals,pairings) for i in (0,2))
    yield 'six-word reading exposed at one law',G5+force_equal((0,1,2))
    yield 'two-word reading',G5+force_equal((0,1,2))+force_equal((3,4,5))
    found=0
    for source in load_sample().values():
        for form in FORMS:
            for r,stage in iter_stages(source,form,rounds=1):
                if r==1 and len(set().union(*stage))<=11:
                    yield 'small funded sample stage',stage
                    found+=1
                    break
            if found>=12:
                break
        if found>=12:
            break
    rng=Random(71013)
    for _ in range(30):
        n=rng.randrange(9,13)
        count=rng.randrange(4,13)
        working=set()
        while len(working)<count:
            working.add(tuple(sorted(rng.sample(range(n),rng.choice([3,3,3,4,5])))))
        yield 'small deterministic test family',tuple(sorted(working))


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--limit',type=int,default=10000)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    t=perf_counter()
    rows=[]
    for i,(kind,stage) in enumerate(cases()):
        if i==args.limit:
            break
        rows.append({'case':kind,**measure(stage)})
    totals=Counter()
    for row in rows:
        for key in ('tested_zero_prescriptions','structural_rosters','rosters_excluding_zero','strict_hits','excluded_rosters_with_a_local_reading',
                    'excluded_rosters_with_fewer_than_six_words'):
            totals[key]+=row[key]
    data=json.dumps({'cases':rows,'totals':totals,'seconds':round(perf_counter()-t,4),
                     'peak_resident_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},indent=2)+'\n'
    if args.output:
        args.output.write_text(data)
    else:
        print(data,end='')


if __name__=='__main__':
    main()
