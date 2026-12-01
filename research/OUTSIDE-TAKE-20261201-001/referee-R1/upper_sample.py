"""Try whole-stage top readings on nine disjoint strict blocks, with and without known lower triples."""
import argparse
import gzip
import hashlib
import json
import random
from collections import Counter,defaultdict
from itertools import combinations
from pathlib import Path
from time import perf_counter
from upper_controls import RawReader, WORD6, partitions, top_word

HERE=Path(__file__).resolve().parent
PARTITIONS=tuple(partitions(tuple(range(9))))
FULL=(1 << len(PARTITIONS))-1
# Global complementation fixes which partitions give a constant top. Test only
# the orientation having at most four ones among the nine readings.
EXAMPLES=sorted((w for w in range(512) if w.bit_count()<=4),key=lambda w:(w.bit_count(),w))
REJECT={w:sum(1<<j for j,p in enumerate(PARTITIONS) if top_word(w,p) in (0,7)) for w in EXAMPLES}


def grouping_for(stage,hits,uniform,draws,seed):
    names=sorted(set().union(*map(set,stage)))
    all_names=set(names)
    compatible={x:all_names-set().union(*(set(k) for k in stage if x in k)) for x in names}
    rng=random.Random(hashlib.sha256((str(seed)+';'+repr(stage)).encode()).digest())
    bounds=[tuple(tuple(b) for b in h['blocks']) for h in hits]
    sets=[set().union(*map(set,r)) for r in bounds]
    rosters={}
    for kind in ('unanchored','anchored'):
        if kind=='anchored' and not bounds:
            continue
        for unused in range(uniform if kind=='unanchored' else draws):
            for attempt in range(48):
                left=set(names); chosen=[];anchors=0
                if kind=='anchored':
                    order=list(range(len(bounds)));rng.shuffle(order)
                    for i in order:
                        if sets[i]<=left:
                            chosen.extend(bounds[i]);left-=sets[i];anchors+=1
                            if len(chosen)==9:
                                break
                while len(chosen)<9:
                    x=rng.choice(sorted(left)); yy=left & compatible[x]
                    if not yy:
                        break
                    y=rng.choice(sorted(yy)); zz=yy & compatible[y]
                    if not zz:
                        break
                    z=rng.choice(sorted(zz)); blk=tuple(sorted((x,y,z)))
                    chosen.append(blk);left-=set(blk)
                if len(chosen)==9:
                    roster=tuple(sorted(chosen))
                    if roster not in rosters:
                        rosters[roster]=(kind,anchors)
                        break
    return rosters


def all_partitions(reader,blocks):
    mb=[reader.block(b) for b in blocks]
    remain=FULL;checks=0; witnesses=0
    for w in EXAMPLES:
        if not remain & REJECT[w]:
            continue
        checks+=1
        if reader.solver.solve(assumptions=reader.selectors+reader.bits_to_lits(mb,w)):
            witnesses+=1;remain &= ~REJECT[w]
            if not remain:
                break
    top_bindings=[]
    for j,p in enumerate(PARTITIONS):
        if remain >> j & 1:
            g=[[blocks[i] for i in p0] for p0 in p]
            exact=reader.exact(g)
            if set(exact['top_words'])==WORD6 and exact['top_read_at_one_law']==[]:
                lower_local=[(i,k) for i,b in enumerate(mb) for k,law in enumerate(reader.laws) if reader.local(b,law)]
                top_bindings.append(dict(grouping=g,exact=exact,lower_read_at_one_law=lower_local))
    return {'constant_top_partitions':len(PARTITIONS)-remain.bit_count(),'exact_queries':checks,
            'unequal_only_partitions':remain.bit_count(),'allowed_witnesses':witnesses,'NAE_top':top_bindings}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--limit',type=int);p.add_argument('--seed',type=int,default=20261201)
    p.add_argument('--uniform',type=int,default=3);p.add_argument('--anchors',type=int,default=6);p.add_argument('--output',type=Path,required=True)
    args=p.parse_args(); began=perf_counter(); groups=defaultdict(Counter);cache={}; labels={}; sample_hits={};e=0
    for line in gzip.open(HERE/'first_layer_stages.jsonl.gz','rt'):
        r=json.loads(line)
        if r['hits']:
            labels[r['form'],r['start'],r['round']]=r['hits']
    for line in gzip.open(HERE/'stages.jsonl.gz','rt'):
        r=json.loads(line); stage=tuple(tuple(k) for k in r['stage'])
        if len(set().union(*map(set,stage)))<27:
            continue
        key=r['form'],r['start'],r['round']
        if stage not in cache:
            assays=grouping_for(stage,labels.get(key,[]),args.uniform,args.anchors,args.seed);reader=RawReader(stage);results=[]
            for roster,(kind,anchors) in assays.items():
                result=all_partitions(reader,roster)
                results.append((kind,anchors,result))
            reader.close();cache[stage]=results
        rows=cache[stage]
        for label in ('all',r['origin'],r['form']+'/'+r['origin']):
            c=groups[label];c['stages']+=1;c['stages_with_a_roster']+=bool(rows)
            for kind,anchors,v in rows:
                c['rosters']+=1;c['partitions']+=len(PARTITIONS);c['anchored_by_'+str(anchors)+'_disjoint_strict_triples']+=1
                for col in ('constant_top_partitions','unequal_only_partitions','allowed_witnesses','exact_queries'):
                    c[col]+=v[col]
                c['NAE_top']+=len(v['NAE_top'])
                if v['NAE_top']:
                    sample_hits[str(key)]=v['NAE_top']
        e+=1
        if args.limit and e>=args.limit:break
    out={'seed':args.seed,'unanchored_draws_per_stage':args.uniform,'anchored_draws_where_possible':args.anchors,
         'distinct_ordered_stages_with_27_distinctions':len(cache),'counts':groups,'exact_hits':sample_hits,'seconds':round(perf_counter()-began,3)}
    args.output.write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
