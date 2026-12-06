"""Literal surviving-knot replay, C incidence/parity checks, and small exact controls."""
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import random
from time import perf_counter

from job import balanced, compiled, patterns, radial, BANK
import weaves


def literal_components(region,knots,deleted=()):
    """Union surviving physical names of each shrunken support, retaining singletons."""
    missing=set(deleted)
    parents={v:v for v in region if v not in missing}
    def root(i):
        while i!=parents[i]:
            parents[i]=parents[parents[i]]
            i=parents[i]
        return i
    for row in knots:
        kept=[v for v in row if v in parents]
        if kept:
            first=root(kept[0])
            for v in kept[1:]:
                parents[root(v)]=first
    groups={}
    for v in parents:
        groups.setdefault(root(v),[]).append(v)
    return {min(group):sorted(group) for group in groups.values()}


def test_cut(region,knots,cut,sizes):
    assert set(cut)<=set(region) and len(cut)==len(set(cut))
    found=literal_components(region,knots,cut)
    assert sorted(map(len,found.values()),reverse=True)==sizes
    assert max(sizes,default=0)<=2*len(region)//3


def replay_draw(p,raw,knots):
    assert raw['incidence_sha256']==sha256(patterns.canonical_bytes([p.names,knots])).hexdigest()
    groups=literal_components(range(p.n),knots)
    assert {k:len(v) for k,v in groups.items()}=={c['component']:c['n'] for c in raw['components']}
    tested=0
    for c in raw['components']:
        if c['status']=='not_enrolled':
            assert not c['enrolled_roots']
            continue
        assert c['cap']==2*c['n']//3 and c['upper']==len(c['deleted']) and 1<=c['lower']<=c['upper']
        assert (c['status']=='exact')==(c['lower']==c['upper'])
        test_cut(groups[c['component']],knots,c['deleted'],c['remaining_sizes'])
        q=c['certificates'].get('deletion_and_route_checks',{})
        pcount=q.get('route_sources',0)
        if pcount:
            cnt=0
            for d,cost in enumerate(q['top_route_counts']):
                keep=c['n']-d
                forced=pcount*(c['n']-c['cap'])
                if pcount==c['n']:
                    forced=c['n']**2-(c['cap']**2+(keep-c['cap'])**2 if keep>=c['cap'] else keep**2)
                assert cnt<forced
                cnt+=cost
            assert len(q['top_route_counts'])==q['route_lower']<=c['lower']
        tested+=1
    return tested


def read_rows(file,key):
    rows={}
    with file.open() as source:
        for line in source:
            entry=json.loads(line)
            assert entry['status']=='ok'
            row=entry['result']
            assert row[key] not in rows
            rows[row[key]]=row
    return rows


def toy():
    counts=Counter()
    rng=random.Random(20261206)
    path=compiled()
    wall=perf_counter()
    for n in range(2,10):
        pairs=list(combinations(range(n),2))
        if n<=4:
            masks=range(1<<len(pairs))
        else:
            masks=(rng.getrandbits(len(pairs)) for _ in range(24))
        for mask in masks:
            included=[e for j,e in enumerate(pairs) if mask>>j&1]
            graph=balanced.adjacency(n,included)
            if len(literal_components(range(n),included))>1:
                continue
            exact=next(d for d in range(n+1) if any(
                max(map(len,literal_components(range(n),included,cut).values()),default=0)<=2*n//3
                for cut in combinations(range(n),d)))
            receipt=balanced.small_checks(graph,included,path,False)
            assert receipt['single_search_lower']<=exact and receipt['route_lower']<=exact
            if receipt['witness']:
                assert len(receipt['witness'])==exact
            else:
                assert exact>3
            counts[n]+=1
    raw=[{'n':k,'connected_cases':v} for k,v in sorted(counts.items())]
    times=[]
    for w,h,closed,twist in [(3,4,False,0),(4,4,False,0),(3,4,True,0),(4,4,True,2),
                              (7,9,False,0),(9,9,True,0),(14,17,True,0),(21,29,True,2)]:
        ts=perf_counter()
        coords=list(product(range(h),range(w)))
        _,_,_,pairs=weaves.expected_pairs(coords,closed,twist)
        cert,groups=weaves.bounds(coords,pairs,closed,twist)
        graph=balanced.adjacency(w*h,pairs)
        upper=min(len(balanced.separate_group(graph,A)) for A in groups)
        assert cert['lower']<=upper
        n=w*h; oracle=None
        if n<=16:
            oracle=next(d for d in range(n+1) if any(
                max(map(len,literal_components(range(n),pairs,cut).values()),default=0)<=2*n//3
                for cut in combinations(range(n),d)))
            assert cert['lower']==oracle==upper
        times.append({'w':w,'h':h,'closed':closed,'twist':twist,'lower':cert['lower'],
                      'upper':upper,'direct_subset_minimum':oracle,'seconds':round(perf_counter()-ts,5)})
    return {'connected_small_graphs':raw,'graph_cases':sum(counts.values()),'section_controls':times,
            'seconds':round(perf_counter()-wall,5)}


def run():
    output_dir=balanced.ART
    own=read_rows(output_dir/'observed/results.jsonl','pattern')
    switched=read_rows(output_dir/'null/results.jsonl','pattern')
    c_art=balanced.ROOT/'artifacts'/BANK.parent.name/BANK.name/'run/results.jsonl'
    shared=read_rows(c_art,'key')
    assert own.keys()==switched.keys()==shared.keys()
    extra=json.loads((output_dir/'additional_certificates.json').read_bytes())
    cubic_home=balanced.ROOT/'research'/balanced.HERE.parent.name/'cubic_certificate'
    cubic_witnesses={f"cubic_{r['rounds']}":r for r in json.loads((cubic_home/'witnesses.json').read_bytes())}
    cube_lower=patterns.module(cubic_home/'slices.py')
    issued=[]
    total=Counter()
    for p in patterns.load_patterns():
        original=own[p.key]
        c=shared[p.key]
        observed=original['observed']
        assert p.incidence_sha256==c['physical_roster_sha256']==original['source_incidence_sha256']
        assert [(r['root'],r['component'],r['eccentricity']) for r in observed['roots']]==[
            (r['root'],r['component'],r['eccentricity']) for r in c['roots']]
        eligible={r['component'] for r in c['roots'] if r['enrolled']}
        assert eligible=={z['component'] for z in observed['components'] if z['enrolled_roots']}
        total['observed_witnesses']+=replay_draw(p,observed,p.knots)
        total['eligible_views']+=bool(eligible)
        src=switched[p.key]
        if p.key in extra:
            item=extra[p.key]
            if 'all_components' in item:
                groups=literal_components(range(p.n),p.knots)
                for cc in item['all_components']:
                    test_cut(groups[cc['component']],p.knots,cc['deleted'],cc['remaining_sizes'])
                    total['additional_witnesses']+=1
            else:
                sizes=item.get('surviving_sizes',item.get('remaining_sizes'))
                test_cut(range(p.n),p.knots,item['deleted_physical_ids'],sizes)
                total['additional_witnesses']+=1
        obs_rows=[]
        for cc in observed['components']:
            if 'lower' not in cc:continue
            lo,hi=cc['lower'],cc['upper']
            total['observed_primary_exact']+=lo==hi
            post=extra.get(p.key,{})
            later=post.get('minimum',post.get('certified_lower',None))
            tight=[later,later] if later is not None else [lo,hi]
            if p.key in cubic_witnesses:
                cw=cubic_witnesses[p.key]
                assert cw['incidence_sha256']==p.incidence_sha256
                order={v:i for i,v in enumerate(p.names)}
                test_cut(range(p.n),p.knots,[order[x] for x in cw['deleted_physical_names']],cw['remaining_component_sizes'])
                total['additional_witnesses']+=1
                tight=[cube_lower.lower_bound(cw['rounds'])['lower'],cw['upper']]
                assert lo<=tight[0]<=tight[1]<=hi
            obs_rows.append({'component':cc['component'],'n':cc['n'],'registered':[lo,hi],
                             'with_additional_certificate':tight})
            total['observed_after_checks_exact']+=tight[0]==tight[1]
        branches=[]
        for j,record in enumerate(src['unconditional']):
            base=c['unconditional_branch_receipts'][j]
            assert record['replicate']==j==base['branch'] and record['seed']==int(base['seed'],16)
            null,receipt=radial.switch(p.knots,2*p.m,random.Random(record['seed']))
            assert receipt==record['switch'] and receipt['accepted']==base['accepted']
            assert base['roster_sha256']==sha256(patterns.canonical_bytes(sorted(tuple(sorted(z)) for z in null))).hexdigest()
            total['paired_null_witnesses']+=replay_draw(p,record,null)
            total['paired_draws']+=1
            pcs=[x for x in record['components'] if 'lower' in x]
            total['paired_draws_with_ten_steps']+=bool(pcs)
            total['null_exact']+=sum(x['lower']==x['upper'] for x in pcs)
            branches.append({'replicate':j,'unordered_sha256':base['roster_sha256'],
                             'range':[{'component':x['component'],'n':x['n'],'certified':[x['lower'],x['upper']]} for x in pcs]})
        if obs_rows: assert len(branches)==2
        issued.append({'physical_source':p.key,'cohort':p.metadata['cohort'],'n':p.n,'knots':p.m,'source':p.incidence_sha256,
                       'observed':obs_rows,'nulls':branches})
    checks=toy()
    outcome={'statistics':dict(total),'source_keys':len(issued),'support_replay':'fresh union of surviving literal support names',
             'small_controls':checks}
    (output_dir/'verified_summary.json').write_text(json.dumps(outcome,indent=1)+'\n')
    (output_dir/'certified_counts.json').write_text(json.dumps(issued,indent=1)+'\n')

if __name__=='__main__':
    run()
