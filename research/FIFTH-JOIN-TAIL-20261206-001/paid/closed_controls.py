"""Authenticate closed positive and negative payment controls without inspecting tail outcomes."""
from collections import Counter
from itertools import combinations
from time import perf_counter

from pysat.solvers import Cadical195,Minisat22

from physical import HERE,ROOT,OLD,RESULTS,physical_control_inputs,canon,dump,file_sha,object_sha,read,third_key,fourth_key,grammar,faithful,literal_denial,actual_fourth


def output_birth(tape,output):
    found=[(age,tuple(sorted(p))) for age,(p,v,f) in enumerate(tape,1) if f and v==output]
    assert len(found)==1
    return found[0]


def feeders(parent):
    return sorted(tuple(sorted((f['measured'],f['hidden']))) for leaf in parent['first_joins'] for f in leaf['feeds'])


def check_old():
    begin=perf_counter();plan,bank,source=physical_control_inputs()
    base=tuple(map(tuple,bank['base']));bh=bank['base_sha256'];prebirth=read(RESULTS/'accelerated/completed_partial_prebirths.json.gz')
    prior=read(OLD/'right_eight.json');full=read(OLD/'right_eight_full.json.gz')
    assert file_sha(OLD/'right_eight_full.json.gz')==prior['full_receipt_sha256']=='03551e2f564acf6a3f0f09108d02ce76ff78ede91fb2588cb74ecb7c99482155'
    role=bank['roles'][4064]['proof'];assert object_sha(role)==prior['second_third_sha256'] and bh==prior['physical_lower_sha256']
    histories={t['rank']:t for t in full['ordered_raw_top_receipts']}
    checked=[]
    for p in full['ordered_eight_paid_receipts']:
        row=histories[p['raw_rank']];proposal=row['proposal'];t=proposal['tape']
        tape=tuple((tuple(p),v,f) for p,v,f in t)
        compare=literal_denial(base,tape);assert compare and compare['missing_ternary']==[77,92,654]
        assert all(output_birth(tape,v)[1]==(77,92) for v in proposal['outputs'])
        assert tuple(proposal['outputs']) in ((646,653),(653,646))
        assert all(tuple(t) in set(base+faithful.menus.laws(tape)) for t in compare['three_literal_writes'])
        c=compare['missing_ternary']
        for solver in (Cadical195,Minisat22):
            for before in (False,True):
                full_roster=base+faithful.menus.laws(tape[:-1] if before else tape)
                enc=[q for k in full_roster for q in ([v+1 for v in k],[-v-1 for v in k])]
                with solver(bootstrap_with=enc) as board:
                    for s in (1,-1):
                        assert bool(board.solve(assumptions=[-s*(c[0]+1),-s*(c[1]+1),s*(c[2]+1)]))==before
        checked.append([p['slot'],p['raw_rank'],compare['missing_ternary']])
    assert len(checked)==8 and set(feeders(role['parents'][0])).isdisjoint(feeders(role['parents'][1]))
    catalog={'thirds':{},'fourths':{}}
    k=third_key(bh,role)
    catalog['thirds'][k]={'status':'refused','source':'old_complete_eight_slot_refusal','path':str((OLD/'right_eight_full.json.gz').relative_to(ROOT)),
            'sha256':prior['full_receipt_sha256'],'role_id':4064,'amount_paid':8,'scientific_result_key':'ordered_eight_paid_receipts'}
    for p in sorted((RESULTS/'accelerated/partial').glob('*/*.json.gz')):
        data=read(p)
        if not data['actually_paid']:continue
        item=data['scientific_result'];key=None
        if p.name.startswith('fourth'):
            row=data['bound_real_role'];labels=row['ordered_role_ids'];doc=item
            assert bh==prebirth['physical_lower_sha256'] and doc['status']=='full_paid_fourth_level' and row==doc['conditional_route_row']
            assert doc['bindings']['bank_sha256']==plan['future_paid_cases'][0]['bank']['sha256']
            verified=doc['verified'];paid=actual_fourth(verified)
            assert len(set(paid.branch.cuts))==16 and len(verified['raw']['interventions'])==18 and verified['paid']['decoded_comparisons']==146
            assert verified['raw']['table']['before_full'] and len(verified['raw']['table']['after_missing'])==2
            key=fourth_key(bh,row,[bank['roles'][i]['proof'] for i in labels])
            meta=dict(status='paid',levels=4,role_ids=labels,scientific_result_key='scientific_result')
            target=catalog['fourths']
        else:
            assert item['base_sha256']==bh and item['paid_top']
            result=item['results'][0];rid=next(i for i,r in enumerate(bank['roles']) if r['proof']['case_id']==result['case_id'])
            w=result['top']['winner']
            assert w['paid']['passes'] and w['independent']['passes'] and len(w['raw']['interventions'])==10
            key=third_key(bh,bank['roles'][rid]['proof'])
            meta=dict(status='paid',levels=3,role_id=rid,scientific_result_key='scientific_result')
            target=catalog['thirds']
        report=next((q for q in prebirth['issued_subreceipts'] if q['source']==str(p.relative_to(ROOT))),None)
        assert report and file_sha(p) in str(report)
        info=meta|{'path':str(p.relative_to(ROOT)),'sha256':file_sha(p),'source':'closed_accepted_paid_history'}
        if key in target:assert target[key]['status']==info['status']
        else:target[key]=info
    return {'physical_lower_sha256':bh,'bank_sha256':plan['future_paid_cases'][0]['bank']['sha256'],
            'grammar_signature':canon(grammar()),'grammar':grammar(),'controls':catalog,
            'witness_4064':{'third_key':k,'all_eight':checked,'nested_shared_original':role['shared_public'][0],
                     'enclosing_fifth_shared_original':16,'each_replaced_original':[p['replaced_original'] for p in role['parents']],
                     'root_feeder_pairs':[feeders(p) for p in role['parents']],'both_actual_output_payers':[77,92],
                     'actual_double_payer_was_static_feeder_collision':False,'either_101_or_16_in_output_payer':False},
            'closed_prebirth_archive':str((RESULTS/'accelerated/completed_partial_prebirths.json.gz').relative_to(ROOT)),
            'closed_prebirth_sha256':file_sha(RESULTS/'accelerated/completed_partial_prebirths.json.gz'),
            'seconds':round(perf_counter()-begin,5)}


if __name__=='__main__':
    result=check_old();dump(HERE/'closed_controls.json',result)
    print({k:len(v) for k,v in result['controls'].items()},result['seconds'])
