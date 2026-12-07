"""Compare the published cell and payout table with the independent raw replays."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys


HOME=Path(__file__).resolve().parent
ROOT=HOME.parents[2]
ART=next((ROOT/'artifacts/ROUGH-CLOSING-WEIGHTS-20261206-001E').glob('*E001*'))


def read(path):
    return json.loads(path.read_bytes())


def main():
    summary_file=ART/'summary.json'
    if summary_file.exists():
        table=read(summary_file)
    else:
        source=next((ROOT/'experiments/ROUGH-CLOSING-WEIGHTS-20261206-001E').glob('*E001*'))
        sys.path.insert(0,str(source))
        from summarize import result
        table=result(allow_partial=True)
    frames={r['case']:r for path in (HOME/'source_receipts').glob('*.json') for r in read(path)}
    stopped={'w100-n640':'timeout','w374-n640':'timeout','w800-n160':'memory',
             'w800-n320':'interrupted_in_flight_at_service_stop','w800-n640':'interrupted_in_flight_at_service_stop'}
    assert len(table['cells'])==len(frames)==9
    census=[]
    for r in table['cells']:
        cell=r['cell']
        if cell in stopped:
            assert r['status']==stopped[cell] and r['lower_writes']==frames[cell+'-r64']['base_knots']
            continue
        f=frames[cell]
        assert r['status']=='source_complete'
        assert (r['lower_writes'],r['inner_slots'],r['unique_individually_free_roles'],r['paid_docket'])==(
               f['base_knots'],f['regenerated_nominal_and_bin_slots'],f['individual_roles'],len(f['physical_docket_positions']))
        route=r['two_sides_by_direction_and_route']
        assert Counter(route)==Counter(f['census_by_exact_shortest_path_multiplicities'])
        census.append({'cell':cell,'slot_count':r['inner_slots'],'original_physical_entries':r['unique_individually_free_roles'],
                       'distinct_outer_pairs':f['sixteen_distinct'],'signed_qualifiers':sum(f['all_pre_upper_qualifiers_by_stratum'].values())})
    recovery=table['same_lower_recovery_cells']
    assert {r['original_cell'] for r in recovery}==set(stopped) and len(recovery)==5
    for row in recovery:
        physical=row['recorded_result']
        independent=frames[row['cell']]
        assert row['runner_status']=='ok'
        assert sum(c.get('slots',0) for c in physical['inner_counts'].values())==independent['regenerated_nominal_and_bin_slots']
        assert independent['individual_roles']==0 and not physical['fixed_paid_positions']
    earned=read(HOME/'earned_sixteen.json')
    booking=read(HOME/'paid_outcomes.json')['paid_docket']
    paid=table['ordered_paid_cases']
    assert len(paid)==len(booking)==9
    for r,m in zip(paid,booking,strict=True):
        assert (r['cell'],r['rank'])==(m['cell'],m['position'])
        if 'result' in m:
            assert (r['status'],r['receipt']['sha256'])==(m['result'],m['sha256'])
        else:
            assert r['status']=='not_opened_after_verified_witness'
    expected=dict(Counter(r['status'] for r in paid))
    assert expected==table['counts_paid_by_disposition']
    marker=table['first_verified_paid_fourth_level']
    assert (marker['position'],marker['sha256'])==(9,earned['receipt_sha256'])
    semantic=sha256(json.dumps(table,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return {'canonical_summary_content_sha256':semantic,'completed_native_source_censuses':census,
            'remaining_full_frames':stopped,'completed_narrower_frames':len(recovery),'nine_paid_cases_by_status':expected,
            'winning_physical_receipt':marker['sha256'],'signed_words_and_matched_forks':earned['physical_and_matched']}


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
