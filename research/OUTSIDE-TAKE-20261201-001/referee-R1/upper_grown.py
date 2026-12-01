"""Search grown stages under several upper readings, with disjoint strict lower blocks."""
import argparse
import gzip
import json
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from time import perf_counter
from upper_controls import RawReader, WORD6

HERE = Path(__file__).resolve().parent


def mask(vals):
    return sum(1 << v for v in vals)


def bits(n):
    while n:
        bit=n & -n
        yield bit.bit_length()-1
        n-=bit


def roster_numbers(hits, enough):
    rosters=[tuple(sorted(mask(b) for b in h['blocks'])) for h in hits]
    union=[a|b|c for a,b,c in rosters]
    pools=set(b for r in rosters for b in r)
    all_names=0
    for b in pools:
        all_names |= b
    pair_one=0
    pair_two=0
    sign_blocks=set()
    sign_pairs=0
    disjoint=[0]*len(rosters)
    disjoint_pairs=0
    for i in range(len(rosters)):
        for j in range(i+1,len(rosters)):
            shared=union[i]&union[j]
            if not shared:
                disjoint_pairs+=1
                disjoint[i] |= 1<<j
                continue
            same=set(rosters[i]) & set(rosters[j])
            if len(same)==1:
                pair_one+=1
                if shared in same:
                    sign_pairs+=1
                    sign_blocks.add(shared)
            elif len(same)==2:
                pair_two+=1
    triples=[]
    if enough and all_names.bit_count()>=27:
        for i,nxt in enumerate(disjoint):
            for j in bits(nxt):
                triples.extend((i,j,k) for k in bits(nxt & disjoint[j]))
    return (dict(pairs_sharing_one_block=pair_one,pairs_sharing_two_blocks=pair_two,
                 sign_pairs=sign_pairs,sign_blocks=len(sign_blocks),disjoint_hit_pairs=disjoint_pairs,
                 three_disjoint_hits=len(triples),raw_names_in_hits=all_names.bit_count()),
            tuple(sorted(pools)),rosters,triples)


def direct_zero(reader, grouping):
    out=[reader.majority([reader.block(b) for b in part]) for part in grouping]
    if reader.solver.solve(assumptions=reader.selectors + [-l for l in out]):
        return sum(1 << (l-1) for l in reader.solver.get_model() if 0<l<=reader.names)
    return None


def universal_certificate(stage):
    """Find a raw state with too few compatible pairs of ones for even one upper majority."""
    laws=sorted({mask(k) for k in stage},key=lambda m:(m.bit_count(),m))
    names=0
    for law in laws:
        names |= law
    compatibles=[]
    for i in range(names.bit_length()):
        excluded=1<<i
        for k in laws:
            if k>>i&1:
                excluded|=k
        compatibles.append(names & ~excluded)
    dead=set()
    def visit(s,pairs):
        if s in dead:
            return None
        dead.add(s)
        if any(s&k == k for k in laws):
            return None
        missed=next((k for k in laws if not s&k),0)
        if not missed:
            return s
        for i in bits(missed):
            old=s&compatibles[i]
            new=tuple((1<<i)|(1<<j) for j in bits(old))
            if any(not a&b for a in new for b in pairs):
                continue
            model=visit(s | (1<<i),pairs+new)
            if model is not None:
                return model
        return None
    return visit(0,())


def test_stage(stage, hits):
    n=len(set().union(*map(set,stage)))
    counts,pool,rosters,triples=roster_numbers(hits,n>=27)
    report={'stage_names':n, 'bound_triples':len(hits),'distinct_bound_blocks':len(pool),**counts}
    if n<27:
        report['all_raw']='fewer than 27 distinctions'
        return report
    model=universal_certificate(stage)
    if model is not None:
        report['all_raw']='one raw state rules out every grouping'
        report['universal_witness']=list(bits(model))
    else:
        report['all_raw']='no such single-state certificate'
    if counts['raw_names_in_hits']<27:
        report['bound_pool']={'result':'fewer than 27 distinctions in bound triples'}
        return report
    reader=RawReader(stage)
    # Treat all three disjoint first-layer triples as upper groups.
    within_checked=0; within_hits=[]
    for ids in triples:
        grouping=[[tuple(bits(b)) for b in rosters[j]] for j in ids]
        if direct_zero(reader,grouping) is None:
            exact=reader.exact(grouping)
            if set(exact['top_words'])==WORD6 and exact['top_read_at_one_law']==[]:
                within_hits.append({'grouping':grouping,'read':exact})
        within_checked+=1
    report.update(within_groupings_tested=within_checked,within_hits=within_hits)
    report['bound_pool']={'result':'at least 27 participating distinctions; packing counted separately'}
    reader.close()
    return report


def key(r):
    return (r['form'],r['start'],r['round'])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--limit',type=int)
    p.add_argument('--min-pool',type=int,default=0)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--details',type=Path)
    args=p.parse_args()
    began=perf_counter(); input_map={}; groups=defaultdict(Counter); cache={}; count=0; examples={}
    for l in gzip.open(HERE/'first_layer_stages.jsonl.gz','rt'):
        r=json.loads(l);input_map[key(r)]=r
    details=gzip.open(args.details,'wt',compresslevel=3) if args.details else None
    for l in gzip.open(HERE/'stages.jsonl.gz','rt'):
        r=json.loads(l); check=input_map[key(r)]; stage=tuple(tuple(k) for k in r['stage']);
        if args.min_pool:
            all_ids={i for h in check['hits'] for b in h['blocks'] for i in b}
            if len(all_ids)<args.min_pool:
                continue
        if stage not in cache:
            cache[stage]=test_stage(stage,check['hits'])
        a=cache[stage]
        assert a['sign_pairs']==check['sign_pairs'] and a['sign_blocks']==len(check['sign_blocks'])
        assert a['pairs_sharing_one_block']==check['pairs_sharing_one_block'] and a['pairs_sharing_two_blocks']==check['pairs_sharing_two_blocks']
        n=a['stage_names']; h=a['bound_triples']; den=[('stages',1),('distinct_hit_pair_visits',h*(h-1)//2),('bound_triples',h),
            ('at_least_15_distinctions',n>=15),('at_least_18_distinctions',n>=18),('at_least_27_distinctions',n>=27),
            ('at_least_two_hits',h>=2),('at_least_four_hits',h>=4),('at_least_27_and_four_hits',n>=27 and h>=4),
            ('at_least_18_and_four_hits',n>=18 and h>=4),('at_least_27_and_one_hit',n>=27 and bool(h)),
            ('at_least_27_and_two_hits',n>=27 and h>=2),('at_least_27_distinctions_participating',a['raw_names_in_hits']>=27)]
        den.extend((k,a[k]) for k in ('pairs_sharing_one_block','pairs_sharing_two_blocks','sign_pairs','sign_blocks','disjoint_hit_pairs','three_disjoint_hits'))
        den.extend((k+'_stages',bool(a[k])) for k in ('pairs_sharing_one_block','sign_pairs','disjoint_hit_pairs','three_disjoint_hits'))
        den.append(('universal certificate: '+a['all_raw'],1))
        if 'bound_pool' in a:
            den.append(('bound block pool: '+a['bound_pool']['result'],1))
        den.append(('within_top_hits',len(a.get('within_hits',[]))))
        for group in ('all',r['origin'],r['form']+'/'+r['origin']):
            for k,value in den:
                groups[group][k]+=value
        if 'universal_witness' in a:
            examples.setdefault('single raw state',{'case':key(r),'ones':a['universal_witness']})
        if 'bound_pool' in a:
            examples.setdefault(a['bound_pool']['result'],{'case':key(r),'bound_pool':a['bound_pool']})
        if details:
            details.write(json.dumps({'key':key(r),'origin':r['origin'],**a},separators=(',',':'))+'\n')
        count+=1
        if args.limit and count>=args.limit:
            break
    if details: details.close()
    result={'stages':count,'distinct_named_ordered_stages':len(cache),'counts':groups,'examples':examples,'seconds':round(perf_counter()-began,3)}
    args.output.write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
