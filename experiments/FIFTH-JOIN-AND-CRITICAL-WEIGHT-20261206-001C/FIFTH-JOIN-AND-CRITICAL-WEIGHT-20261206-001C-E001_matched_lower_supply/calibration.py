"""Authenticate the old full paid result and bounded miss separately from this sample."""
from pathlib import Path
from time import perf_counter

from physical import ARCH, FAMILY, OUT, ROOT, DirectedCosts, file_sha, lower, read, save
from matched_job import step_observations
from wide_reading import independent_words


def run():
    archive = ROOT/'artifacts'/ARCH/(ARCH+'-E001_larger_joins')
    contract = read(FAMILY/'contract.json')
    data = []
    for size,pos,folder in ((160,1,'paid'),(320,9,'paid_aligned')):
        started=perf_counter()
        cell=f'w100-n{size}'
        path=archive/folder/cell/f'{pos:04d}.json.gz'
        paid=read(path)
        assert file_sha(path)==contract['input_sha256'][str(path.relative_to(ROOT))]
        bank_file=archive/'sources'/(cell+'-bank.json.gz')
        pair_file=archive/'sources'/(cell+'-pairs.json.gz')
        assert paid['bindings']=={'bank_sha256':file_sha(bank_file),'docket_sha256':file_sha(pair_file)}
        bank,d=read(bank_file),read(pair_file)
        original=lower(100,0,size)
        assert bank['base_sha256']==original.source['base_sha256']
        accepted=d['docket'][pos-1]
        assert accepted['left_physical']==paid['conditional_route_row']['left_physical']
        assert accepted['right_physical']==paid['conditional_route_row']['right_physical']
        assert pos in d['fixed_upper_search_positions'] and not accepted['failed_pre_top_criteria']
        roles=[bank['roles'][i]['proof'] for i in accepted['ordered_role_ids']]
        actual_rows=[]
        for r in roles:
            assert set(r['original_projection']['axes'])=={v for v,_ in r['signed_original_pins']}
            for parent in r['parents']:
                for leaf in parent['first_joins']:
                    p,q=leaf['public']
                    assert leaf['word']=='00' or size==160
                    for entry in leaf['feeds']:
                        h,m=entry['hidden'],entry['measured']
                        native=original.rows[entry['lower_index']]
                        actual_rows.append({'index':entry['lower_index'],'direct':set(native)=={p,q,h},
                                            'intersecting_named_feeder_originals':len(set(native)&{p,q,m,h})})
        assert len({r['index'] for r in actual_rows})==16
        record={'source':str(path.relative_to(ROOT)),'source_sha256':file_sha(path),'input':original.source,
                'in_new_matched_denominator':False,'actual_role_ids':[r['physical_variant_indices'] for r in roles],
                'older_nominated_position':pos,'status':paid['status'],
                'parent_outcomes':[r['results'][0]['outcome'] for r in paid['parent_checks']],
                'named_source_knot_checks':actual_rows}
        if size==320:
            assert all(x['intersecting_named_feeder_originals']>=2 for x in actual_rows)
            verified=paid['verified']
            proof=verified['proposal']
            signs=independent_words(size,original.rows,proof,verified['raw'])
            assert signs['passes'] and signs['canonical']['is_knot'] and signs['independent_signed_checks']==40
            assert len(proof['tape'])==50 and len(proof['axes'])==21
            assert verified['paid']['passes'] and verified['paid']['decoded_comparisons']==146
            assert len(verified['raw']['interventions'])==18
            g=DirectedCosts(original.rows)
            steps,_=step_observations(original,g)
            indices=tuple(sorted({v for r in actual_rows for v in original.rows[r['index']]}))
            x=accepted['shared']
            record.update({'canonical_width':len(proof['axes']),'actual_upper_writes':len(proof['tape']),
                'matched_decoded_comparisons':verified['paid']['decoded_comparisons'],
                'signed_replayed':signs,'shared_original':x,'sixteen_cause_names':indices,
                'step_radius_from_shared_to_all_sixteen_cause_names':int(steps[x,list(indices)].max()),
                'step_radius_from_shared_to_all_measured_originals':int(steps[x,accepted['originals']['axes']].max())})
        else:
            assert paid['status']=='earlier_depth_three_tape_unavailable_in_bound' and record['parent_outcomes']==['paid_top','no_paid_parent_in_bound']
        record['recheck_seconds']=round(perf_counter()-started,4)
        data.append(record)
    save(OUT/'archived_controls.json',data)
    return data


if __name__=='__main__':
    for row in run():
        print(row['older_nominated_position'],row['status'],row['recheck_seconds'])
