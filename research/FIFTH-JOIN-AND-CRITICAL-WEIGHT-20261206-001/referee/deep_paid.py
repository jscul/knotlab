"""Authentication of the actual next-level trials after signed source selection."""
from collections import Counter
import json
from pathlib import Path

from saved_fifths import ROOT, D, digest, read
from paid import canonical, check, checked_refusals, laws, polarity, outer_menu, payer_refusal, top_refusal
from supplied import per_unit_controls


def fourth(base,n,entry,repeated):
    result={'outcome':entry['status'],'ancestor_outcomes':[]}
    costs=Counter();lower_caps=Counter()
    for prior in entry['parent_checks']:
        leaf,=prior['results'];result['ancestor_outcomes'].append(leaf['outcome'])
        gaps,limits=checked_refusals(base,leaf);costs.update(gaps);lower_caps.update(limits)
        if prior['paid_top']:
            w=leaf['top']['winner']
            identity=tuple(map(canonical,w['proposal']['tape'])),tuple(w['proposal']['axes']),tuple(sorted(w['raw']['interventions']))
            if identity not in repeated:repeated[identity]=check(base,n,w,8)
    result['explicit_ancestor_failures_checked']=dict(costs)
    result['parent_caps']=dict(lower_caps)
    if 'parent_polarity' in entry:result['verified_eight_branch_polarities']=polarity(base,entry)
    if entry['status'] not in ('fixed_upper_menu_finished','full_paid_fourth_level'):
        return result
    menu=outer_menu(n,base,entry['elected_parent_tapes']);reached=set();tests=Counter()
    for raw in entry['raw_attempts']:
        p=raw['proposal'];key=tuple(map(canonical,p['tape'])),tuple(q['mark'] for q in p['parents'])
        assert key in menu and key not in reached;reached.add(key)
        if 'first_refusal' in raw and payer_refusal(n,base,p,raw['first_refusal']):tests['actual_payer_failure']+=1
        elif 'raw' in raw and not raw['raw']['passes'] and top_refusal(n,base,p,raw['raw']):tests[raw['raw']['stage']]+=1
    result['distinct_outer_actual_spellings']=len(menu);result['actual_refusals_rechecked']=dict(tests)
    if entry['status']=='fixed_upper_menu_finished':
        assert menu==reached
        return result
    w=entry['verified'];proposal=w['proposal']
    final=tuple(map(canonical,proposal['tape'])),tuple(p['mark'] for p in proposal['parents'])
    assert final in menu and final not in reached
    result['paid_fourth_parent']=check(base,n,w,16)
    return result


def check_plan(plan,accelerated=False):
    source=read(plan)
    jobs=source['future_paid_cases']
    ledgers={}
    service=D/('native_640_paid_fast_run' if accelerated else 'native_640_paid_run')
    ledgerpath=service/'results.jsonl'
    cases={r['case'] for r in jobs}
    capacity=read(service/'job.json')['case_timeout']
    for path in (ledgerpath,):
        for line in path.read_text().splitlines():
            record=json.loads(line)
            assert record['case'] in cases and record['case'] not in ledgers
            ledgers[record['case']]=record
    tally={};known={}
    for job in jobs:
        outputs=(D/'accelerated' if accelerated else D)/'paid'
        path=outputs/(job['case']+'.json.gz')
        record=ledgers.get(job['case'],{})
        if not path.exists():
            if record.get('status')=='timeout':
                assert record['error']==f'case exceeded {capacity:g} seconds'
            execution=record.get('status','without_terminal_ledger_row')
            if execution=='ok':
                assert record['result']['status']=='unopened_after_first_witness'
                execution=record['result']['status']
            tally[job['case']]={'completed_physical_receipt':False,'execution':execution,
                                'recorded_reason':record.get('error') or record.get('result',{}).get('status')}
            continue
        assert record['status']=='ok' and digest(path)==record['result']['sha256']
        row=read(path);loc=ROOT/job['source']['file'];bankp=ROOT/job['bank']['file']
        assert digest(loc)==job['source']['sha256'] and digest(bankp)==job['bank']['sha256']
        sig=read(loc);bank=read(bankp);base=tuple(map(tuple,bank['base']));n=bank['n']
        nominated=sig['fifth_signed'][job['signed_position']-1]
        assert row['bound']==job and row['original_pins']==nominated and not nominated['failed']
        receipts=[];sides=[]
        for j,entry in enumerate(row['parents']):
            key=nominated['fourth_indices'][j];aspirant=sig['fourth_signed_reads'][str(key)]
            if 'previous_fully_paid_witness' in entry:
                v=ROOT/entry['previous_fully_paid_witness'];assert digest(v)==entry['sha256'];entry=read(v)
            assert aspirant==entry['conditional_route_row']
            receipts.append(fourth(base,n,entry,known))
            if entry['status']=='full_paid_fourth_level':
                w=entry['verified'];p=w['proposal']
                assert w['raw']['table']['before_missing']==[] and len(w['raw']['table']['after_missing'])==2
                assert set(aspirant['physical_lower_cuts'])=={i for i,k in w['raw']['interventions'].values() if i is not None}
                sides.append((tuple(map(canonical,p['tape'])),p['third']))
            else: assert j==len(row['parents'])-1
        assert len(sides)==row['actually_paid_parents']
        result={'receipt_sha256':digest(path),'status':row['status'],'actual_fourth_parents':receipts,'actual_fourth_parents_completed':len(sides)}
        if len(sides)==2:
            cooked=row['fifth'];assert cooked['stage']==row['status']
            verified=cooked.get('first_witness')
            if verified:
                proposal=verified['proposal'];raw=verified['raw']
                assert {i for i,k in raw['interventions'].values() if i is not None}==set(nominated['literal_cuts'])
                assert raw['table']['before_missing']==[] and len(raw['table']['after_missing'])==2
                assert set(verified['output_and_next_payer']['held_pair_for_a_further_fresh_birth'])==set(proposal['tape'][-1][0])
                actual=laws(tuple(map(canonical,proposal['tape'])))
                g=proposal['third'];mate,=set(proposal['tape'][-1][0])-{g}
                assert [e for e in (*base,*actual) if g in e]==list(actual[-2:]) and all(mate in e for e in actual[-2:])
                assert len(verified['same_complete_inputs_on_both_parents'])==2
                result['actual_common_original_in_both_orders_both_signs']=per_unit_controls(base,verified,sides,n)
                result['paid_fifth_replayed']=check(base,n,verified,32)
            else:
                result['actual_top_options_recorded']=len(cooked.get('rows',()))
                refusals=Counter()
                for current in cooked.get('rows',()):
                    prop=current['proposal']
                    if 'first_refusal' in current and payer_refusal(n,base,prop,current['first_refusal']):refusals['physical_payer_or_role']+=1
                    elif 'raw' in current and not current['raw']['passes'] and top_refusal(n,base,prop,current['raw']):refusals[current['raw']['stage']]+=1
                result['concrete_fifth_offer_refusals']=dict(refusals)
        tally[job['case']]=result
    status=read(service/'state.json')
    return {'official_plan_sha256':digest(plan),'row_ledger_sha256':digest(ledgerpath),'service_final':status['final'],
            'accelerated_supplement':accelerated,'outside_ordered_budget':source['outside_paid_cap'],
            'trials':tally,'unique_earned_eight_parents_checked':len(known)}
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('plan',type=Path);a=ap.parse_args()
    print(json.dumps(check_plan(a.plan),indent=2))
