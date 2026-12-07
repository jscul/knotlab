"""Reconcile every native offer position and recheck the transferred readings on literal old rows."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import chain, product,combinations
from pathlib import Path
from time import perf_counter

from pysat.solvers import Glucose3
from matched_panels import HERE,ROOT,read,save,enrolled,first_eighty,mask,side
from original_projection import clauses,literal,replay_full_elimination
from finish_words import verify_full


def validate_missing(solver,pins):
    for flip in (0,1):
        assert not solver.solve(assumptions=[literal(v,b^flip) for v,b in pins])


def validate_literal(enr,scan):
    fixes={(r['tape'],r['original_projection_index']):r['resolution'] for r in read(HERE/'literal_refinements.json.gz')['cases']}
    global_counts=Counter();audit=Counter();cells=[];examples=[]
    for tid in range(16):
        base,binding=first_eighty(tid);data=read(HERE/'literal'/f'tape_{tid:02d}.json.gz');assert data['prefix_sha256']==binding['prefix_sha256']
        causes=[set(tuple(enr['base'][p['lower_index']]) for p in r['proof']['cut_originals_hex']) for r in (*enr['old_roles'],*enr['new_roles'])]
        cut_counts=Counter(len(q & set(base)) for q in causes);assert cut_counts.get(8,0)==data['role_eight_cuts_all_present']
        cert=data['certificate_bank'];signed=clauses(base);counts=Counter();distinct=Counter();label={};verified=set()
        with Glucose3(bootstrap_with=signed) as solver:
            for i,entry in enumerate(scan['original_projections']):
                idx=data['certificate_for_each_distinct_archive_panel'][i];x=cert[idx];fixed=False
                if x['status']=='unresolved':x=fixes[tid,i];fixed=True
                assert x['status'] in ('missing','full');axes=set(entry['axes']);mult=entry['eligible_physical_pair_multiplicity'];key=x.get('cause',x['status'])
                if x['status']=='missing':
                    pins=x['pins'];assert {v for v,_ in pins} <= axes
                    if key=='contained_original_knot':
                        assert len(pins)==3 and min(b for _,b in pins)==max(b for _,b in pins)
                        assert tuple(sorted(v for v,b in pins))==base[x['lower_indices'][0]]
                    elif key=='opposite_demands_on_hidden_original':
                        a,b=(set(base[j]) for j in x['lower_indices']);h=x['hidden'];p=dict(pins)
                        assert a&b=={h} and h not in axes
                        assert {p[v] for v in a-{h}}=={0} and {p[v] for v in b-{h}}=={1}
                    identity=(fixed,idx,i if fixed else None)
                    if identity not in verified:validate_missing(solver,pins);verified.add(identity);audit['unique_signed_forbidden_cores_rechecked']+=1
                elif x['method']=='subsumption_resolution':
                    assert not axes&set(x['order']);verify_full(base,x);audit['subsumption_full_proofs_replayed']+=1
                elif x['method']=='independently_replayed_existential_resolution':
                    replay_full_elimination(signed,mask(axes),x);audit['archived_full_projection_proofs_replayed']+=1
                else:
                    assert x['method']=='complete_literal_tables'
                    for bits in product((0,1),repeat=len(axes)):
                        assert solver.solve(assumptions=[literal(v,b) for v,b in zip(sorted(axes),bits)])
                    audit['complete_full_truth_tables']+=1
                counts[key]+=mult;distinct[key]+=1;label[i]=x['status']
        assert sum(counts.values())==53529 and sum(distinct.values())==52095
        row={'tape':tid,**binding,'weighted':dict(counts),'distinct':dict(distinct),'individual_eight_cuts_overlap':dict(sorted(cut_counts.items())),
             'pair_sixteen_cuts_overlap':data['literal_source_cut_count_histogram'],'nominated_word_available':data['nominated_bare_lower_available'],
             'nominated_with_old_A_pins_available':data['with_earlier_A_pins_available'],
             'physical_both_cut_and_pairs_available':sum(data['physical_cut_and_pair_present_counts'].values()),
             'receipt_sha256':sha256((HERE/'literal'/f'tape_{tid:02d}.json.gz').read_bytes()).hexdigest()}
        for pair in scan['eligible_pairs']:
            j=pair[5]
            if label[j]=='full':
                old=scan['original_projections'][j];examples.append({'tape':tid,'actual_roster_prefix':len(base),'physical_offer_index':pair[0],
                    'axes':old['axes'],'archive_condition':old['cause'],'dense_forbidden_pins':old['forbidden_pins'],
                    'rough_certificate_index':data['certificate_for_each_distinct_archive_panel'][j],'distinct_panel_index':j});break
        cells.append(row);global_counts.update(counts)
    return {'physical_by_tape':cells,'sum_weighted':dict(global_counts),'all_signed_full_or_blocked':sum(global_counts.values()),
            'smallest_reopened_archive_offer_on_each_rough_lower':examples,'verification_counts':dict(audit)}


def validate_native(tid):
    base,binding=first_eighty(tid)
    bankfile=HERE/'native'/f'bank_{tid:02d}.json.gz';bank=read(bankfile);file=HERE/'native'/f'pairs_{tid:02d}.json.gz';out=read(file)
    assert out['base_sha256']==bank['base_sha256']==binding['prefix_sha256'];assert not out['provisional_extra_anchors']
    def key(r):
        pr=r['proof'];return (tuple(pr['physical_variant_indices']),mask(v for v,b in pr['signed_original_pins']),mask(c['lower_index'] for c in pr['cut_originals_hex']))
    old=sorted(map(key,bank['old_roles']));new=sorted(map(key,bank['new_roles']))
    paid_keys={tuple(p) for p in out['old_known_paid']};paid=[r for r in old if r[0] in paid_keys];other=[r for r in old if r[0] not in paid_keys]
    all_rows=chain((('paid_old_new',a,b) for a,b in product(paid,new)),(('other_old_new',a,b) for a,b in product(other,new)),(('new_new',a,b) for a,b in combinations(new,2)))
    cursor=iter(out['eligible_rows']); counter=Counter();order=0;by=defaultdict(Counter);signed_queries=0
    for block,a,b in all_rows:
        if order==out['registered_offers_reached']:break
        order+=1;shared=a[1]&b[1]
        if shared.bit_count()!=1 or a[2]&b[2]:continue
        row=next(cursor);rank,kind,first,second,which,ix=row[:6]
        assert (rank,kind,tuple(first),tuple(second),1<<which)==(order,block,a[0],b[0],shared)
        proj=out['projection_results'][ix];assert mask(proj['axes'])==a[1]|b[1]
        outcome=proj.get('cause',proj['status']);counter[outcome]+=1;by[block][outcome]+=1
    assert next(cursor,None) is None and order==out['registered_offers_reached'] and sum(counter.values())==out['registered_eligible_reached']
    with Glucose3(bootstrap_with=clauses(base)) as solver:
        for p in out['projection_results']:
            if p['status']=='missing':
                for pins in (p['forbidden_pins'],list(zip(p['axes'],map(int,p['full_missing_word'])))):
                    validate_missing(solver,pins);signed_queries+=2
            elif p.get('method')=='independently_replayed_existential_resolution':replay_full_elimination(clauses(base),mask(p['axes']),p)
            else:assert p['status']=='unresolved' or p['method']=='complete_literal_tables'
    banks=[]
    for e in bank['new_rank_banks']:
        banks.append({'seed':e['nominal_rank_seed'],'draws':e['draw_slots_run'],'rank_digest':e.get('nominal_ranks_sha256_le_u64'),
                      'unique_first_new':len(e['first_new_physical_ids']),'counts':e['counters']})
    return {k:out[k] for k in ('tape','base_sha256','new_nominal_size','old_roles','new_roles','full_list_by_kind','full_outer_offers','full_outer_eligible',
            'registered_offers_reached','registered_eligible_reached','outside_offer_count','outside_eligible_count','native_old_old_separate_geometry','counts_by_pair_kind')} | {
            'old_known_paid':len(paid),'old_remaining_includes_unsettled':len(other),'positive_original_projections':sum(z['status']=='full' for z in out['projection_results']),
            'unique_original_projections':len(out['projection_results']),'signed_obstruction_queries':signed_queries,
            'independent_counts':dict(counter),'new_rank_banks':banks,'native_bank_sha256':sha256(bankfile.read_bytes()).hexdigest(),'pair_result_sha256':sha256(file.read_bytes()).hexdigest()}


if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('--literal-only',action='store_true');cl=cli.parse_args();start=perf_counter()
    if cl.literal_only:
        e,s=enrolled();res=validate_literal(e,s);print(res['sum_weighted'],res['verification_counts'],round(perf_counter()-start,3));save(HERE/'literal_summary.json',res)
    else:
        res=[validate_native(i) for i in range(4)];print([(r['tape'],r['registered_offers_reached'],r['registered_eligible_reached']) for r in res],round(perf_counter()-start,3));save(HERE/'native_summary.json',res)
