"""Verify all maximum-roster witnesses directly, then recompute all three bits by physical identity."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from time import process_time
import gzip
import json

from pysat.solvers import Cadical195

from docket import COARSE, GROWTH, HERE, ROOT, UPSTREAM, compact, parts, read
from hashlib import sha256
from semantics import formula


def verify():
    src=ROOT/'research/ALTERNATE-THINNINGS-20261206-001/next/all.json.gz'
    recorded=read(src)
    catalogue=read(HERE/'systems.json.gz')
    growth=read(GROWTH)
    coarse=read(COARSE)['base']
    raw=list(map(tuple,growth['all_retained_raw_knots']))
    assert sha256(compact(raw)).hexdigest()==recorded['history_sha256']
    snap,=[s for s in growth['snapshots'] if s['target_sizes']==['thinned']]
    names=snap['physical_name_for_original_index']
    earlier=[tuple(names[j] for j in row) for row in snap['roster']]
    rawid={row:i for i,row in enumerate(raw,1)}
    enrollment=read(UPSTREAM/'enrollment.json.gz')
    roles={}
    for r in enrollment['old_roles']+enrollment['new_roles']:
        key,*data=parts(r,names)
        roles[key]=data
    mask=[sum(1<<x for x in t) for t in raw]
    allnames=(1<<81)-1
    def check_bits(state,omitted,pins=(),coarse_pins=()):
        assert state>>81==0
        for flip in (0,1):
            w=state^(allnames if flip else 0)
            assert all(i in omitted or w&k not in (0,k) for i,k in enumerate(mask,1))
            assert all(((w>>n)&1)==(v^flip) for n,v in pins)
            assert all((sum((w>>(3*g+j))&1 for j in range(3))>=2)==(v^flip) for g,v in coarse_pins)
    # Recreate the physical oracle once. An externally positive selector keeps the corresponding fine row.
    board=Cadical195(); coarse_test=Cadical195()
    for i,row in enumerate(raw,1):
        for clause in formula([row]):
            for b in (board,coarse_test):
                b.add_clause([-160-i,*clause])
    # Ask for the disjunction of all three-zero coarse events in one call.
    gates=[]
    for idx,group in enumerate(coarse):
        gate=1000+idx
        for g in group:
            for x,y in combinations(range(3*g+1,3*g+4),2):
                coarse_test.add_clause([-gate,-x,-y])
        gates.append(gate)
    coarse_test.add_clause(gates)
    def assumptions(omit):
        return [160+i for i in range(1,293) if i not in omit]
    def coarse_open(omit):
        return coarse_test.solve(assumptions=assumptions(omit))
    levels=list(range(1,293))
    base=set(levels)
    assert len(catalogue)==len(recorded['rows'])==1414 and len(raw)==292 and len(coarse)==31
    ctl=recorded['controls']; assert not coarse_open(set()) and coarse_open(base)
    ec=ctl['empty_releases']; assert ec['coarse_names']==coarse[ec['previous_knot_index']]
    check_bits(int(ec['physical_state_hex'],16),base,coarse_pins=[(g,0) for g in ec['coarse_names']])
    caxes=set(ctl['individual_actual_open_axes'])
    assert caxes==roles[tuple(catalogue[0]['physical_spelling_pair'][0])][0]
    omit0={i for i,t in enumerate(raw,1) if set(t)<=caxes}
    assert sorted(omit0)==ctl['removed_for_individual'] and not coarse_open(omit0)
    coarse_cache={}; force_cache={}; counts=Counter(); overlap=Counter(); smaller=Counter(); sample={}
    start=process_time()
    for r,a in zip(catalogue,recorded['rows'],strict=True):
        assert r['eligible_rank1']==a['eligible_rank']
        E=set(r['measured_raw'])
        drop=frozenset(i for i,t in enumerate(raw,1) if E.issuperset(t))
        assert sorted(drop)==a['removed_direct_rows']
        cuts={rawid[earlier[i]] for i in r['cause_indices0']}
        assert len(cuts)==16 and cuts.isdisjoint(drop)
        if drop not in coarse_cache: coarse_cache[drop]=coarse_open(drop)
        cg=coarse_cache[drop]
        if a['coarse']:
            rc=a['coarse']; ci=rc['previous_knot_index']
            assert coarse[ci]==rc['coarse_names']
            check_bits(int(rc['physical_state_hex'],16),drop,coarse_pins=[(g,0) for g in coarse[ci]])
        assert cg==bool(a['coarse'])
        all_wrong=[set(),set()]; donor_causes=[set(),set()]
        for side,spelling in enumerate(r['physical_spelling_pair']):
            measured,sidecuts,feeds=roles[tuple(spelling)]
            assert measured<=E and {rawid[earlier[i]] for i in sidecuts}<=cuts
            for _,_,public,word,m,h,_ in feeds:
                all_wrong[side].add(tuple(sorted((*zip(public,map(int,word)),(m,1),(h,0)))))
                donors={idx for idx in base-drop if {m,h}.issubset(raw[idx-1])}
                if not donors:
                    donor_causes[side].add((tuple(sorted((m,h))),None))
                if len(donors)==1 and donors<=cuts:
                    donor_causes[side].add((tuple(sorted((m,h))),next(iter(donors))))
        def forced_broken(p):
            key=(drop,p)
            if key not in force_cache:
                lits=[(n+1)*(1 if v else -1) for n,v in p]
                if (frozenset(),p) not in force_cache:
                    assert not board.solve(assumptions=assumptions(())+lits),('source absent on raw',p)
                    force_cache[frozenset(),p]=False
                force_cache[key]=board.solve(assumptions=assumptions(drop)+lits)
            return force_cache[key]
        wrong=all_wrong[0]|all_wrong[1]
        force=any(forced_broken(p) for p in sorted(wrong))
        assert force==bool(a['source_force'])
        if force:
            v=a['source_force']; pins=tuple(sorted(map(tuple,v['pins'])))
            assert pins in all_wrong[v['side']] and forced_broken(pins)
            check_bits(int(v['physical_state_hex'],16),drop,pins)
        donor=any(donor_causes)
        assert donor==bool(a['donor'])
        if donor:
            v=a['donor']
            assert (tuple(sorted(v['held_pair'])),v['after_deleting']) in donor_causes[v['side']]
        pure=bool(r['coarse_missing_word'] is not None or not r['coarse_and_sixteen_allow_earlier_full'])
        vis=bool(r['actual_sources_with_all_antecedents_and_h_visible'])
        cross=any(x['h_in_opposite'] for x in r['actual_sources_with_all_antecedents_and_h_visible'])
        key=(cg,force,donor,pure,vis,cross)
        overlap[key]+=1
        if key not in sample:sample[key]=a['eligible_rank']
        for label,cond in [('physical_pairs',True),('coarse_binding_released',cg),
                           ('required_premise_force_released',force),('source_payer_disappeared',donor),
                           ('at_least_one',cg or force or donor)]:
            counts[label]+=cond
        for label,cond in [('maximum_any_and_earlier_63',(cg or donor or force) and pure),
            ('maximum_any_and_earlier_193',(cg or donor or force) and vis),
            ('maximum_any_and_earlier_178',(cg or donor or force) and cross),
            ('maximum_coarse_and_earlier_63',cg and pure),
            ('original_only_union',cg or pure),
            ('all_conditions_union',cg or force or donor or pure or vis),
            ('all_conditions_union_restrict_visible_to_cross',cg or force or donor or pure or cross)]:
            smaller[label]+=cond
    board.delete(); coarse_test.delete()
    assert counts==recorded['counts']
    return dict(input_sha256=sha256(src.read_bytes()).hexdigest(),systems_sha256=sha256((HERE/'systems.json.gz').read_bytes()).hexdigest(),
         physical_rows=len(raw),mandatory_coarse_knots=len(coarse),counts=counts,intersections_and_unions=smaller,
         cells_columns=['largest_breaks_coarse','largest_breaks_signed_source','largest_missing_original_payer',
                        'earlier_63','earlier_193','earlier_178','n','example_eligible_rank'],
         all_cells=[[*(int(x) for x in k),v,sample[k]] for k,v in sorted(overlap.items())],
         distinct_largest_rosters=len(coarse_cache),cpu_seconds=round(process_time()-start,3))


if __name__=='__main__':
    result=verify()
    (HERE/'maximum.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['counts'],result['intersections_and_unions'],result['cpu_seconds'])
