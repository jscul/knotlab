"""Verify physical prefixes, rank multiplicities and signed witnesses of the larger source frames."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import chain
import json
from random import Random
import sys

from saved_fifths import D, ROOT, digest, read
from matched import Lower, side

TICKET='FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001D'

def inspect(path,source,plan):
    r=read(path);frame=r['roster_id'];bank=r['bank'];n=r['n']
    assert r['source_receipt']['plan_sha256']==digest(plan)
    entry,=[p for p in read(plan)['opened_frames'] if p['frame']==frame]
    assert r['source_receipt']['fixed_payers']==entry['payers']
    assert r['base']==source['base'] and r['base_sha256']==source['base_sha256'] and n==1280
    rr=r['bounds']; assert rr['earlier']['held_public_pairs_opened']==len(entry['payers'])
    assert rr['older'].get('raw_pairs_visited',0)<=400000 and rr['older'].get('four_cause_histories',0)<=24000
    left=sorted(tuple(row) for row in bank['signed_public_group_sizes']); total=sum(q for x,b,q in left)
    h=sha256();origin=defaultdict(Counter);slots=Counter()
    def rng(key):
        return Random(int.from_bytes(sha256(f'{TICKET}|large-bank|{frame}|{key}'.encode('ascii')).digest(),'big'))
    def save(class_,target):
        for i in target:
            h.update(i.to_bytes(8,'little'));origin[i][class_]+=1;slots[class_]+=1
    if total:
        draw=rng('nominal')
        save('nominal',(draw.randrange(total) for _ in range(250000)))
    start=0
    for x,b,length in left:
        dra=rng(f'public|{x},{b}')
        indexes=range(length) if length<=256 else (dra.randrange(length) for _ in range(256))
        save('public',(i+start for i in indexes));start+=length
    assert h.hexdigest()==bank['rank_digest_little_endian_uint64_each_draw'] and len(origin)==bank['unweighted_distinct_nominal_ranks_read']
    assert len({rr['first_structural_rank'] for rr in r['roles']})==len(r['roles'])
    assert total==bank['exact_structural_supply'].get('raw_eight_distinct',0)
    masks=[sum(1<<v for v in row) for row in r['base']]; valid_mask=(1<<n)-1
    @lru_cache(None)
    def violations(state):
        return tuple(k for k,ax in enumerate(masks) if state&ax in (0,ax))
    def verify(x,settings,cut=None):
        u,v=(int(i,16) for i in x)
        assert u^v==valid_mask and all((u>>i)&1==bit for i,bit in settings)
        assert violations(u)==(() if cut is None else (cut,))
    observed=Counter();payers=set(map(tuple,entry['payers']));checked=0
    for i,record in enumerate(r['roles']):
        k=record['first_structural_rank']; multiplicity=origin[k]
        assert record['slot_multiplicity']==multiplicity;observed.update(multiplicity)
        p=record['proof'];settings,causes,_,_=side(p)
        assert all(tuple(j['public']) in payers for ancestor in p['parents']for j in ancestor['first_joins'])
        verify(p['complete_originals_hex'],settings.items())
        for hit in p['cut_originals_hex']:
            c=hit['lower_index'];verify(hit['states_hex'],(*settings.items(),*causes[c]),c)
        checked+=2*(1+len(causes))
    for q in ('nominal','public'):
        counts=Counter(bank['counters'].get(q,{}));assert counts['slots']==slots[q]
        assert observed[q]==counts['individual_original_full']
        assert counts['slots']==sum(counts[k] for k in ('signed_eight','no_intact_original','some_cut_failed'))
        assert counts['signed_eight']==sum(v for k,v in counts.items() if k.startswith('individual_original_'))
    selected={}
    board=Lower(r['base'])
    try:
        for i in sorted({0,len(r['roles'])//2,len(r['roles'])-1}) if r['roles'] else ():
            role=r['roles'][i];typed=side(role['proof'])
            board.source(role,typed); half=board.full_panel(typed[0]);selected[i]=2*half
    finally: board.close()
    panels=[set(dict(q['proof']['signed_original_pins'])) for q in r['roles']]
    common=sorted(set.intersection(*panels)) if panels else []
    return {'frame':frame,'receipt_sha256':digest(path),'payer_count':len(payers),'retained_four_cause_histories':rr['older'].get('four_cause_histories',0),
            'unvisited_two_source_matches':rr['older'].get('raw_two_source_pairs_outside_visit',0),'complete_eight_eligible_in_this_frame':total,
            'draws_including_repeats':dict(slots),'distinct_ranks_examined':len(origin),'exact_physical_eight_roles':len(r['roles']),
            'explicit_whole_original_signed_models':checked,'different_original_assignments_on_positive_sign':violations.cache_info().currsize,
            'originals_measured_in_every_one_of_these_roles':common,'independent_complete_panels_in_first_middle_last':selected}
if __name__=='__main__':
    plan=D/'native_1280_source_plan.json';prefix=read(D/'growth/w100-s00-through1280.json.gz')['checkpoints']['1280']
    enrollment=read(plan)['opened_frames']
    files=[D/'sources'/(r['frame']+'-bank.json.gz') for r in enrollment]
    sources=[p for p in files if p.exists()]
    ledger={r['case']:r for line in (D/'native_1280_source_run/results.jsonl').read_text().splitlines() if (r:=json.loads(line))}
    if '--partial' not in sys.argv:
        assert read(D/'native_1280_source_run/state.json')['final']
        for job,f in zip(enrollment,files,strict=True):
            rec=ledger.get(job['frame'],{})
            assert (rec.get('status')=='ok')==f.exists()
            if f.exists():assert rec['result']['bank_sha256']==digest(f)
    grades={r['frame']:ledger.get(r['frame'],{}).get('status','unopened') for r in enrollment}
    print(json.dumps({'service_outcomes':grades,'completed_banks':[inspect(path,prefix,plan) for path in sources]},indent=2))
