"""Check complete source and paid ledgers and grade each matched cell separately."""
from collections import Counter, deque
from itertools import combinations
from math import isclose
from time import perf_counter
import json

from physical import FAMILY, OUT, ROOT, TICKET, file_sha, read, save
from matched_job import OUTER_QUOTA, SOURCE_QUOTA, STRATA, SIZES, TAPES, WEIGHTS
from wide_reading import independent_words


def completed_ledgers(phase):
    results={}
    for s in TAPES:
        directory=OUT/f'{phase}_run_s{s:02d}'
        state=read(directory/'state.json')
        assert state['final'] and not state['in_flight']
        individual_status=Counter()
        for line in (directory/'results.jsonl').read_text().splitlines():
            raw=json.loads(line)
            assert raw['case'] not in results
            individual_status[raw['status']]+=1
            results[raw['case']]=raw
        assert individual_status==Counter(state['counts'])
    return results


def independent_steps(bank):
    n=bank['n']
    neighbors=[set() for _ in range(n)]
    for row in bank['base']:
        for a,b in combinations(row,2):
            neighbors[a].add(b)
            neighbors[b].add(a)
    distances=[]
    for root in range(n):
        hops=[-1]*n
        hops[root]=0
        pending=deque([root])
        while pending:
            a=pending.popleft()
            for b in neighbors[a]:
                if hops[b]<0:
                    hops[b]=hops[a]+1
                    pending.append(b)
        assert min(hops)==0
        distances.append(hops)
    observed=bank['ordinary_steps']
    eccentricities=[max(hops) for hops in distances]
    assert observed['ordinary_diameter']==max(eccentricities)
    assert observed['ordinary_seed_0_eccentricity']==eccentricities[0]
    assert isclose(observed['mean_whole_roster_eccentricity'],sum(eccentricities)/n)
    for r in (1,2,4,8):
        sizes=[sum(d<=r for d in hops) for hops in distances]
        assert sizes[0]==observed['ordinary_seed_ball_sizes'][str(r)]
        assert isclose(sum(sizes)/n,observed['ordinary_mean_ball_sizes'][str(r)])
    return distances


def validate_nominee(bank, pair, steps, traits):
    base=bank['base']
    x=pair['shared']
    a,b = (bank['roles'][i]['proof'] for i in pair['ordered_role_ids'])
    assert [a['physical_variant_indices'],b['physical_variant_indices']]==[pair['left_physical'],pair['right_physical']]
    pa,pb=(set(dict(r['signed_original_pins'])) for r in (a,b))
    assert pa&pb=={x} and pa|pb==set(pair['originals']['axes'])
    cids={c['lower_index'] for r in (a,b) for c in r['cut_originals_hex']}
    assert len(cids)==16
    cause_names={name for i in cids for name in base[i]}
    observed=pair['matched_support_distances']
    assert observed['distinct_names_in_sixteen_written_causes']==len(cause_names)
    assert observed['original_count']==len(pa|pb)
    assert observed['ordinary_radius_from_shared_over_causes']==max(steps[x][v] for v in cause_names)
    assert observed['ordinary_radius_from_shared_over_originals']==max(steps[x][v] for v in pa|pb)
    assert observed['ordinary_diameter_of_measured_names']==max(steps[u][v] for u,v in combinations(pa|pb,2))
    assert observed['ordinary_diameter_of_sixteen_cause_names']==max(steps[u][v] for u,v in combinations(cause_names,2))
    full_mask=(1<<bank['n'])-1
    sig=pair['signed']
    assert sig['part_outputs_aligned'] and sig['signed_original_intact'] and sig['earlier_A_intact_context']
    assert not sig['unpaid_original_payers']
    assert sig['signed_lower_returns']==16 and set(r['index'] for r in sig['literal_cut_states_hex'])==cids
    pins=dict(sig['nominated_original_pins'])
    row_masks=[sum(1<<v for v in knot) for knot in base]
    for bundle,index,required in [(sig['originals_hex'],None,pins),(sig['A_context_originals_hex'],None,dict(sig['A_context_pins'])),
                         *((r['actual_originals'],r['index'],pins) for r in sig['literal_cut_states_hex'])]:
        u,v=map(lambda value:int(value,16),bundle)
        assert u^v==full_mask and all(((u>>name)&1)==bit for name,bit in required.items())
        assert [i for i,k in enumerate(row_masks) if u&k in (0,k)]==([] if index is None else [index])
    for holder in sig['specific_original_payers']:
        paying_pair=set(holder['pair'])
        holdings=[index for index,knot in enumerate(base) if paying_pair.issubset(knot)]
        assert holdings and holdings==holder['lower_indices']
    assert [set(p['axes']) for p in pair['independent_parent_originals']]==[pa,pb]
    assert all(p['signed_half_words_checked_by_independent_sat']==1<<(len(p['axes'])-1)
               for p in pair['independent_parent_originals'])
    traits['signed_full_original_and_omission_states_rechecked']+=36


def reconcile():
    source, paid=completed_ledgers('source'),completed_ledgers('paid')
    cells=[]
    validation=Counter()
    for s in TAPES:
        for n in SIZES:
            for w in WEIGHTS:
                tag=f'w{w:03d}-s{s:02d}-n{n}'
                cell={'identity':tag,'tape':s,'weight_hundredths':w,'names':n}
                unit=source.get(tag)
                cell['source_ledger_status']=unit['status'] if unit else 'unopened_service'
                if cell['source_ledger_status']!='ok':
                    cell['unopened_after_source_limit']=True
                    cells.append(cell)
                    continue
                bpath=OUT/'sources'/(tag+'-bank.json.gz')
                ppath=OUT/'sources'/(tag+'-pairs.json.gz')
                bank,pair=read(bpath),read(ppath)
                assert unit['result']['source_sha256']==pair['bank_artifact_sha256']==file_sha(bpath)
                assert unit['result']['pair_sha256']==file_sha(ppath)
                assert bank['base_sha256']==pair['base_sha256']
                c=bank['bank']['counters']
                assert c['distinct_inner_ranks']==min(SOURCE_QUOTA,c['eight_distinct_structural'])
                assert c['distinct_inner_ranks']==sum(c.get(k,0) for k in ('some_cut_failed','no_intact_original','signed_eight'))
                assert c.get('signed_eight',0)==sum(c.get('individual_'+k,0) for k in ('missing','full','unresolved'))
                assert c['distinct_retained_eight_roles']==len(bank['roles'])==min(4096,c.get('individual_full',0))
                assert len({tuple(r['proof']['physical_variant_indices']) for r in bank['roles']})==len(bank['roles'])
                receipt=bank['source_receipt']
                assert receipt['base_sha256']==bank['base_sha256'] and receipt['first_attainment_knots']==len(bank['base'])
                assert receipt['tape']==s and receipt['weight_hundredths']==w and receipt['lower_check']['names']==n
                assert receipt['lower_check']['closed_degrees']==bank['ordinary_steps']['closed_knot_count_histogram']
                steps=independent_steps(bank)
                validation['all_original_step_distances_recomputed']+=n*n
                o=Counter(pair['exact_within_bank_structural_count'])
                assert o['one_shared_sixteen_distinct']==sum(o[k] for k in STRATA)
                assert len(pair['docket'])==sum(min(OUTER_QUOTA,o[k]) for k in STRATA)
                assert bank['inventory']['first']['held_public_available']==bank['inventory']['first']['held_public_read']
                assert all(pair['outside_fixed_outer_docket'][k]+pair['fixed_reached_by_stratum'].get(k,0)==o[k] for k in STRATA)
                by_grade={k:Counter(v) for k,v in pair['outcomes'].items()}
                expected=[]
                passed_rows={k:[] for k in STRATA}
                missed_qualifiers={k:Counter() for k in STRATA}
                for position,row in enumerate(pair['docket'],1):
                    assert row['position']==position
                    if row.get('failed_pre_top_criteria')==[]:
                        assert row['originals']['status']=='full'
                        passed_rows[row['stratum']].append(position)
                    elif row['originals']['status']=='full':
                        failures=row['failed_pre_top_criteria']
                        assert failures and len(failures)==len(set(failures))
                        missed_qualifiers[row['stratum']].update(failures)
                for k in STRATA:
                    assert len(passed_rows[k])==by_grade.get(k,{}).get('all_signed_and_payers',0)
                    expected.extend(passed_rows[k][:1])
                assert expected==pair['fixed_upper_search_positions']
                if not expected:
                    empty=paid.get(tag+'-no-nominee')
                    if empty and empty['status']=='ok':
                        assert empty['result']=={'status':'no_nominee_in_docket','cell':tag,'paid_attempts':0}
                    cell['empty_paid_docket_record']=empty['status'] if empty else 'unopened_service'
                nominees=[]
                for i in expected:
                    row=pair['docket'][i-1]
                    validate_nominee(bank,row,steps,validation)
                    k=tag+f'-{i:04d}'
                    entry=paid.get(k)
                    target=OUT/'paid'/tag/f'{i:04d}.json.gz'
                    trial={'position':i,'stratum':row['stratum'],'left_role':row['left_physical'],'right_role':row['right_physical'],
                           'shared':row['shared'],'support_steps':row['matched_support_distances'],
                           'execution':entry['status'] if entry else 'unopened_service',
                           'elapsed_or_limit_seconds':entry['seconds'] if entry else None}
                    if trial['execution']=='ok':
                        result=read(target)
                        assert result['bindings']=={'bank_sha256':file_sha(bpath),'docket_sha256':file_sha(ppath)}
                        assert entry['result']['receipt_sha256']==file_sha(target)
                        assert result['conditional_route_row']['ordered_role_ids']==row['ordered_role_ids']
                        trial['scientific_result']=result['status']
                        trial['parent_outcomes']=[r['results'][0]['outcome'] for r in result['parent_checks']]
                        trial['receipt']=str(target.relative_to(ROOT))
                        if 'tested_distinct_top_spellings' in result:
                            trial['outer_spellings_tested']=result['tested_distinct_top_spellings']
                            trial['outer_spelling_results']=result['counts']
                        if result['status']=='full_paid_fourth_level':
                            a=result['verified'];raw=a['raw'];proof=a['proposal']
                            assert a['paid']['passes'] and raw['passes'] and a['independent']['passes']
                            corroboration=independent_words(n,tuple(map(tuple,bank['base'])),proof,raw)
                            assert corroboration==a['independent'] and len(raw['interventions'])==18
                            trial['new_width']=len(proof['axes'])
                            trial['upper_writes']=len(proof['tape'])
                            trial['signed_word_checks_replayed']=corroboration['independent_signed_checks']
                            trial['paid_decoded_comparisons']=a['paid']['decoded_comparisons']
                            validation['new_paid_successes_replayed']+=1
                    nominees.append(trial)
                cell.update({'base_sha256':bank['base_sha256'],'bank_sha256':file_sha(bpath),'pairs_sha256':file_sha(ppath),
                    'older_knots':len(bank['base']),'ordinary_steps':bank['ordinary_steps'],
                    'source_seconds':unit['seconds'],'source_peak_rss_mb':unit['peak_rss_mb'],
                    'all_held_and_first_roles':bank['inventory']['first'],'four_cause_supply':bank['inventory']['four'],
                    'eight_cause_counts':c,'outer_complete_within_kept_bank':dict(o),'outer_examined_docket':pair['fixed_reached_by_stratum'],
                    'outer_past_docket':pair['outside_fixed_outer_docket'],'exact_and_signed_outcomes':pair['outcomes'],
                    'current_payer_qualifiers_by_stratum':{k:len(v) for k,v in passed_rows.items()},
                    'failed_requirements_among_original_full_by_stratum':missed_qualifiers,
                    'actual_paid_trials':nominees})
                cells.append(cell)
    assert len(cells)==18
    save(OUT/'matched_results.json',{'cells':cells,'independent_checks':validation,'archived_controls_file_sha256':file_sha(OUT/'archived_controls.json')})
    return cells


def seal(cells):
    contract=read(FAMILY/'contract.json')
    frozen=contract['input_sha256']
    assert all(file_sha(ROOT/path)==value for path,value in frozen.items())
    records=(list(OUT.glob('sources/*.json.gz'))+list(OUT.glob('paid/*/*.json.gz'))+
             list(OUT.glob('*_run_*/results.jsonl'))+list(OUT.glob('*_run_*/state.json'))+
             list(OUT.glob('*_run_*/job.json'))+[OUT/'archived_controls.json',OUT/'matched_results.json'])
    records={str(path.relative_to(ROOT)):file_sha(path) for path in sorted(records)}
    labels=Counter(r['source_ledger_status'] for r in cells)
    trials=[q for r in cells for q in r.get('actual_paid_trials',())]
    scored=Counter(q.get('scientific_result',q['execution']) for q in trials)
    checks={'reconciled_source_ledger_rows':labels,'actual_paid_ledger_rows':scored,
            'exact_received_signed_state_rechecks':read(OUT/'matched_results.json')['independent_checks'],
            'all_frozen_input_hashes_matched':True,'source_and_receipt_hashes':records,
            'independent_checks':['Every nominated parent original reading by signed SAT on the whole lower',
                'Literal shared-name avoidance for sufficient-route nominees',
                'All ordinary step distances independently reconstructed from written triples, including every paid support diameter',
                'Actual retained paying knots, both signed intact readings and sixteen literal signed omissions for every nominee',
                'Both signed readings and interventions for every fully paid witness', 'Source-to-paid ledger counts by stratum and cell']}
    save(OUT/'checks.json',checks)
    extra=[FAMILY/'contract.json',FAMILY/'identity.json',FAMILY/'calibration.py',FAMILY/'reconcile.py',
           FAMILY/'tape_job.py',ROOT/'research'/TICKET/'execution.md',ROOT/'research'/TICKET/'finding.md',OUT/'checks.json']
    sources=frozen|{str(p.relative_to(ROOT)):file_sha(p) for p in extra}
    save(OUT/'terminal.json',{'schema_version':1,'ticket':TICKET,'experiment_id':contract['experiment_id'],
         'closed':True,'stop':'All enrolled cells and their fixed paid slots reached a recorded outcome or a resource boundary.',
         'evidence_class':'Frozen exploratory matched calculation on two nested, preassigned growth tapes; independent controls replayed separately.',
         'position':f'research/{TICKET}/finding.md','preregistration_sha256':frozen[contract['registration']],
         'source_sha256':sources,'archive_sha256':records})


if __name__=='__main__':
    t=perf_counter();rows=reconcile()
    seal(rows)
    print(len(rows), 'cells,',sum(len(r.get('actual_paid_trials',[])) for r in rows),'nominations in',round(perf_counter()-t,2),'seconds')
