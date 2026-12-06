"""Certify all accepted stages, and use the last usable stage to cover every earlier observation."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
from time import process_time
import argparse
import json

from pysat.solvers import Cadical195, Minisat22

from docket import COARSE, GROWTH, HERE, ROOT, compact, read
from semantics import formula


def run(limit=None):
    begin=process_time()
    art=next((ROOT/'artifacts/ALTERNATE-THINNINGS-20261206-001A').iterdir())
    raw=list(map(tuple,read(GROWTH)['all_retained_raw_knots']))
    coarse=read(COARSE)['base']
    rawid={r:i for i,r in enumerate(raw,1)}
    snap,=[s for s in read(GROWTH)['snapshots'] if s['target_sizes']==['thinned']]
    names=snap['physical_name_for_original_index']
    old=[tuple(names[i] for i in r) for r in snap['roster']]
    prior=read(art/'sixteen_only.json.gz')
    rankbook=read(HERE/'systems.json.gz'); frame={}
    word_solver=Minisat22(bootstrap_with=formula(raw))
    prev_solver=Minisat22(bootstrap_with=formula(old))
    for target,ours in zip(prior['per_case'],rankbook,strict=True):
        rank=ours['eligible_rank1']
        assert rank==target['residual_rank'] and target['physical_spellings']==ours['physical_spelling_pair']
        assert target['physical_axes']==ours['measured_raw'] and target['required_earlier_thinned_indices']==ours['cause_indices0']
        assert target['protected_sixteen_result']['status']=='full_original_projection' and ours['sixteen_only']=='full'
        cuts={rawid[old[i]] for i in ours['cause_indices0']}
        assert cuts==set(target['required_raw_positions']) and len(cuts)==16
        frame[rank]=frozenset(ours['measured_raw']),frozenset(cuts)
        for flip in (0,1):
            lits=[(n+1)*(1 if b^flip else -1) for n,b in ours['earlier_forbidden_subword']]
            assert not word_solver.solve(assumptions=lits) and not prev_solver.solve(assumptions=lits)
    assert len(frame)==1414
    # Exhaust all tripartite unwritten triples directly, even when an unheld pair makes the result immediate.
    # Equal bits on a non-tripartite triple extend by setting one unused group to the opposite sign.
    # Mixed bits extend by fixing two different groups at opposite constant values and leaving the third free.
    assert all(tuple(i//27 for i in r)==(0,1,2) for r in raw)
    triples=0
    for x in range(27):
        for y in range(27,54):
            for z in range(54,81):
                test=(x,y,z)
                assert word_solver.solve(assumptions=[-n-1 for n in test])==(test not in rawid)
                triples+=1
    word_solver.delete(); prev_solver.delete()
    synth=Cadical195()
    for i,r in enumerate(raw,1):
        for c in formula([r]):
            synth.add_clause([-100-i,*c])
    # A single existential query tries every transmitted coarse knot as the counterexample.
    faults=[]
    for i,row in enumerate(coarse):
        mark=500+i; faults.append(mark)
        for g in row:
            for x,y in combinations(range(3*g+1,3*g+4),2):
                synth.add_clause([-mark,-x,-y])
    synth.add_clause(faults)
    masks={i:sum(1<<v for v in r) for i,r in enumerate(raw,1)}
    participation={v:[i for i,r in enumerate(raw,1) if v in r] for v in range(81)}
    @lru_cache(None)
    def missing(support,word):
        with Minisat22(bootstrap_with=formula([raw[i-1] for i in support])) as s:
            for f in (0,1):
                assert not s.solve(assumptions=[(n+1)*(1 if b^f else -1) for n,b in word])
        return True
    def certify(t,age,needed,pins,lifetime):
        E,cuts=frame[t]
        assert set(v for v,b in pins)<=E and needed and all(lifetime[i]>age for i in needed)
        return missing(tuple(sorted(needed)),tuple(sorted(map(tuple,pins))))
    filehash=lambda p:sha256(p.read_bytes()).hexdigest()
    result=read(art/'result.json.gz'); menu=read(art/'orders_plan.json.gz')
    assert filehash(art/'sixteen_only.json.gz')==result['sixteen_only_sha256']
    assert filehash(art/'orders_plan.json.gz')==result['menu_sha256']
    assert prior['earlier_thinned_index_to_raw_position']==[rawid[r] for r in old]
    rows=result['reached_orders_detail']; planned=menu['ordered_paths']
    assert len(rows)==len(planned)==1428
    blocks={}; endings=set(); final_ranks=set(); passes=Counter()
    t0=process_time()
    for rawrow,order in zip(rows[:limit],planned[:limit],strict=True):
        name,block,seed,sha,protect,targets,anchor=order
        filename=art/'orders'/f'{name}.json.gz'
        assert rawrow['receipt_sha256']==filehash(filename)
        r=read(filename)
        assert r['name']==name==rawrow['name'] and r['block']==block
        assert r['stop_reason']=='single_deletion_fixed_point' and r['candidate'] is None
        assert r['seed_domain']==seed and sha==sha256(seed.encode()).hexdigest()==r['seed_sha256_hex']
        assert r['ordered_initial_targets']==targets and r['protected_order_priority_positions']==protect
        assert r['target_residual_rank']==anchor
        rng=Random(int(sha,16)); protected=set(protect)
        alive=set(masks)
        taken=r['accepted_deletions']
        choices={(a['pass_number'],a['order_position']):a for a in taken}; assert len(taken)==len(choices)
        life={i:len(taken)+1 for i in alive}; pos=0
        for n,p in enumerate(r['position_ledger'],1):
            head=sorted(alive-protected); tail=sorted(alive&protected)
            rng.shuffle(head)
            if protected:rng.shuffle(tail)
            sequence=head+tail
            assert p['pass']==n and p['ordered_physical_rows']==sequence and p['rows_reached']==len(sequence)
            before=pos
            for place,i in enumerate(sequence,1):
                a=choices.get((n,place))
                if a is not None:
                    assert i==a['physical_position'] and a==taken[pos] and i in alive
                    alive.remove(i); pos+=1; life[i]=pos
                    witness=int(a['restored_equal_zero_hex'],16)
                    assert 0<=witness<1<<81 and not witness&masks[i]
                    assert all(witness&masks[j] not in (0,masks[j]) for j in alive)
            assert pos-before==p['counts'].get('removed',0)
            assert (pos==before)==(n==len(r['position_ledger']))
        assert pos==len(taken) and sorted(alive)==r['ending_physical_positions']
        assert not synth.solve(assumptions=[100+i for i in alive])
        endhash=sha256(compact([raw[i-1] for i in sorted(alive)])).hexdigest()
        assert endhash==r['ending_physical_sha256']==rawrow['stage_sha256'] and endhash not in endings
        endings.add(endhash)
        lastnames={v:max((life[i] for i in indices),default=0) for v,indices in participation.items()}
        last={t:min(min(life[i] for i in frame[t][1]),min(lastnames[v] for v in frame[t][0]))-1 for t in targets}
        running=len(targets); endstats=Counter(last.values()); at=[]
        for age in range(len(taken)+1):
            at.append(running)
            running-=endstats[age]
        assert running==0 and at==r['structurally_present_targets_per_prefix']
        assert sum(at)==rawrow['all_case_prefixes_with_causes_and_measurements_present']
        lows={t:(support,pins) for t,support,pins in r['initial_word_certificates']}
        assert set(lows)==set(targets)
        for age,u in enumerate(r['prefix_updates'],1):
            assert u['deletion']==age and taken[age-1]['physical_position']==u['physical_row_removed']
            for t,cert in u['replacement_original_word_certificates']:
                assert cert['status']=='missing_original_word' and age<=last[t]
                lows[t]=cert['support_positions'],cert['forbidden_original_pins']
        for t,bound in last.items():
            assert certify(t,bound,*lows[t],life)
        tip={t for t,a in last.items() if a==pos}
        assert tip==set(r['ending_structurally_present_targets']) and len(tip)==rawrow['targets_at_tip']
        final_ranks.update(tip)
        c=blocks.setdefault(block,Counter())
        c.update(orders=1,admitted_deletions=pos,eligible_pair_prefixes=sum(at),pair_endpoint_occurrences=len(tip),
                 recorded_offers=sum(p['rows_reached'] for p in r['position_ledger']))
        passes[len(r['position_ledger'])]+=1
    synth.delete()
    return dict(menu_sha256=result['menu_sha256'],result_sha256=filehash(art/'result.json.gz'),
                physical_raw_sha256=sha256(compact(raw)).hexdigest(),raw_unwritten_and_written_equal_queries=triples,
                sixteen_only_entries=1414,initial_literal_signed_queries_by_system_and_stage=1414*2*2,
                block_counts=blocks,number_of_distinct_endpoints=len(endings),terminal_unique_physical_targets=len(final_ranks),
                completion_pass_histogram=passes,distinct_missing_certificates_at_last_usable_stage=missing.cache_info().currsize,
                elapsed_path_cpu_seconds=round(process_time()-t0,4),total_cpu_seconds=round(process_time()-begin,4))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--first',type=int)
    few=parser.parse_args().first
    data=run(few)
    if few is None:(HERE/'shrinking.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data)
