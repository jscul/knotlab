"""Reconcile each original, structural, signed and paid denominator on the eighteen matched lowers."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, islice, product, zip_longest
import json
from pathlib import Path
import sys

import numpy as np
from scipy.sparse.csgraph import dijkstra

from saved_fifths import ROOT, bitset, digest, read
sys.path.insert(0,str(ROOT/'research/ROUGH-CLOSING-WEIGHTS-20261206-001/referee'))
from larger_sources import Lower, Routes, STRATA, TICKET, flags, side
from small_controls import physical

C=next((ROOT/'artifacts/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001C').glob('*E001*'))


def tally(sides, geometry, tag, receipt):
    people=defaultdict(list)
    for j,(scope,*_) in enumerate(sides):
        for x in scope:
            people[x].append(j)
    d=geometry.dist.astype(np.int32)
    paths=geometry.path_counts()
    by_shared={}
    totals=Counter()
    for x,indices in people.items():
        if len(indices)<2:
            continue
        members=defaultdict(int); ancestors=defaultdict(int)
        roles=[]
        for j,i in enumerate(indices):
            scope=tuple(sorted(set(sides[i][0])-{x}));causes=sides[i][1]
            roles.append((scope,causes))
            for u in scope: members[u]|=1<<j
            for k in causes: ancestors[k]|=1<<j
        allmask=(1<<len(indices))-1
        private=list(members)
        available={}
        # Derive allowed target-spelling masks from shortest path counts on each pair of actual originals.
        for u in private:
            cost_F=(d[u,private]==d[u,x]+d[x,private])
            cost_R=(d[private,u]==d[private,x]+d[x,u])
            masks=[allmask]*4
            for v,f,r in zip(private,cost_F,cost_R,strict=True):
                # All least paths pass x exactly when their number equals the product of the two segment counts.
                signs=(f,r,f and paths[u][v]==paths[u][x]*paths[x][v],r and paths[v][u]==paths[v][x]*paths[x][u])
                for k,ok in enumerate(signs):
                    if not ok:masks[k]&=~members[v]
            available[u]=masks
        local=Counter(); openings=[[] for _ in STRATA]
        for j,(scope,causes) in enumerate(roles):
            remaining=allmask-((1<<(j+1))-1)
            for u in scope:remaining&=~members[u]
            local['one_measurement_shared']+=remaining.bit_count()
            for k in causes:remaining&=~ancestors[k]
            local['one_shared_sixteen_distinct']+=remaining.bit_count()
            if not remaining:continue
            both=[remaining]*4
            for u in scope:
                for k,admitted in enumerate(available[u]):
                    both[k]&=admitted
            for key,mask in zip(('some_L_to_R','some_R_to_L','every_L_to_R','every_R_to_L'),both,strict=True):
                local[key]+=mask.bit_count()
            weak=both[0]&both[1]; strong=both[2]&both[3]
            assert not strong&~weak
            for name,mask,li in zip(STRATA,(strong,weak^strong,remaining^weak),openings,strict=True):
                local[name]+=mask.bit_count()
                li.extend((x,indices[j],indices[k])for k in islice(flags(mask),192-len(li)))
        assert local==Counter(receipt['exact_within_bank_count_by_shared_original'][str(x)])
        totals.update(local);by_shared[x]=openings
    assert totals==Counter(receipt['exact_within_bank_structural_count'])
    order=sorted(by_shared,key=lambda x:(sha256(f'{TICKET}|outer-shared|{tag}|{x}'.encode()).digest(),x))
    expected=[]
    for place,kind in enumerate(STRATA):
        allrows=(r for g in zip_longest(*(by_shared[x][place] for x in order)) for r in g if r is not None)
        expected.extend((kind,*r) for r in islice(allrows,192))
    assert expected==[(row['stratum'],row['shared'],*row['ordered_role_ids']) for row in receipt['docket']]
    return totals


def inspect(case):
    path=C/'sources'/(case+'-pairs.json.gz'); b=path.with_name(case+'-bank.json.gz')
    bank,pair=read(b),read(path);entry=bank['source_receipt'];raw_path=ROOT/entry['path']
    assert digest(b)==pair['bank_artifact_sha256'] and digest(raw_path)==entry['sha256']
    raw=read(raw_path);n=bank['n'];base=tuple(map(tuple,bank['base']))
    at=next(j for j,t in enumerate(raw['knots'],1) if n-1 in t)
    assert raw['knots'][:at]==pair['base']==bank['base'] and entry['weight_hundredths']==raw['weight_hundredths']
    assert pair['base_sha256']==bank['base_sha256']==sha256(json.dumps(base,separators=(',',':')).encode()).hexdigest()
    colors,_=physical(base);geom=Routes(base,colors)
    board=Lower(base)
    try:
        sides=[side(r['proof']) for r in bank['roles']]
        counts=Counter(bank['bank']['counters']); q=counts['distinct_inner_ranks']
        assert q==min(262144,counts['eight_distinct_structural'])
        assert q==counts['signed_eight']+counts['some_cut_failed']+counts['no_intact_original']
        assert counts['signed_eight']==sum(counts['individual_'+f] for f in ('missing','full','unresolved'))
        assert len(sides)==min(4096,counts['individual_full'])
        assert len({r['matched_structural_rank'] for r in bank['roles']})==len(sides)
        assert len(board.holds)==bank['inventory']['first']['held_public_available']==bank['inventory']['first']['held_public_read']
        order=tally(sides,geom,case,pair)
        expected=[];examples={};found=Counter();joints=0;physics={};excluded=set()
        stats=Counter()
        for position,row in enumerate(pair['docket'],1):
            assert row['position']==position
            k=row['stratum'];a,b=(sides[i] for i in row['ordered_role_ids']);x=row['shared']
            o=row['originals']; word=set(o['axes'])
            assert set(a[0])|set(b[0])==word and set(a[0])&set(b[0])=={x} and not set(a[1])&set(b[1])
            stat=o['status'];stats[(k,stat)]+=1
            if stat=='missing':
                pins=tuple(tuple(p) for p in o['forbidden_pins'])
                assert set(v for v,b in pins)<=word
                if pins not in excluded:
                    assert not board.feasible(pins) and not board.feasible((v,1-b) for v,b in pins)
                    excluded.add(pins)
            if stat!='full':continue
            if 'route_checks' in o:
                assert k in STRATA[:2]
            else:
                assert k==STRATA[2]
            s=row['signed'];board.joint(x,a,b,s);joints+=1
            reasons=[z for z in ('part_outputs_aligned','signed_original_intact','earlier_A_intact_context') if not s[z]]
            if s['signed_lower_returns']!=16:reasons.append('sixteen_literal_signed_lower_returns')
            if s['unpaid_original_payers']:reasons.append('every_actual_original_payer_on_all_cuts')
            assert reasons==row['failed_pre_top_criteria']
            if reasons:continue
            found[k]+=1
            if found[k]==1:
                expected.append(position)
                for i,role,saved in zip(row['ordered_role_ids'],(a,b),row['independent_parent_originals'],strict=True):
                    if i not in physics:
                        board.source(bank['roles'][i],role)
                        physics[i]=board.full_panel(role[0])
                    assert physics[i]==saved['signed_half_words_checked_by_independent_sat']
                weak,strict=geom.classify(x,a[0],b[0])
                assert k==(STRATA[0] if all(strict) else STRATA[1] if all(weak) else STRATA[2])
                examples[str(position)]={'stratum':k,'role_ids':row['ordered_role_ids'],'actual_cuts':sorted(set(a[1])|set(b[1])),
                                       'signed_complement_pairs':18,'root':x,
                                       'full_parent_word_counts':[2*physics[i] for i in row['ordered_role_ids']]}
        assert expected==pair['fixed_upper_search_positions']
        for kind in STRATA:
            assert found[kind]==pair['outcomes'].get(kind,{}).get('all_signed_and_payers',0)
            assert min(192,order[kind])==pair['fixed_reached_by_stratum'].get(kind,0)
            assert max(0,order[kind]-192)==pair['outside_fixed_outer_docket'][kind]
            for st in ('full','missing','unresolved'):
                assert stats[kind,st]==pair['outcomes'].get(kind,{}).get('joint_original_'+st,0)
        return {'bank_sha256':digest(C/'sources'/(case+'-bank.json.gz')),'docket_sha256':digest(path),'size':n,'older_knots':at,
                'earlier_held_pairs':len(board.holds),'structural_inner_frame':counts['eight_distinct_structural'],'distinct_inner_sampled':q,
                'individually_signed_roles':counts['signed_eight'],'individually_full_before_cap':counts['individual_full'],
                'individual_full_roles_retained':len(sides),'exact_outer_counts':dict(order),'outer_rows_examined':len(pair['docket']),
                'omission_payer_gate_replays_on_full_originals':joints,'direct_SAT_distinct_original_subword_refusals':len(excluded),
                'all_signed_qualifying_physical_pairs_by_stratum':dict(found),'paid_allocations':examples}
    finally:
        board.close()

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('cell');a=ap.parse_args()
    if a.cell=='all':
        result={case:inspect(case) for case in (f'w{w:03d}-s{t:02d}-n{n}' for t,n,w in product((0,1),(160,320,640),(100,374,800)))}
    else:result=inspect(a.cell)
    print(json.dumps(result,indent=2))
