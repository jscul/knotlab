"""Compare each literal/fresh arm of the previously supplied 42-name fifth-level control."""
from hashlib import sha256
from time import perf_counter
from unittest.mock import patch
import json

from profile_w import faithful_replay,read
from fourth_archive import RESULTS
from calibrate_fifth import supplied
from fast_ternary import HERE,TRACE,exact_gate


def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(',',':')).encode()


if __name__=='__main__':
    start=perf_counter()
    path=RESULTS/'calibration/fourth_and_synthetic_fifth.json.gz'
    old=read(path)['supplied_fifth']
    with patch.object(faithful_replay,'exact_gate',exact_gate):
        new=supplied()
    old,new=(q['same_paid_route_control']['first_witness'] for q in (old,new))
    assert canonical(old['proposal'])==canonical(new['proposal'])
    a,b=old['paid'],new['paid']
    rows=[];arms=0;lifts=0
    for family in ('final_forks','earlier_forks','nested_forks'):
        assert sorted(a[family])==sorted(b[family])
        for label in sorted(a[family]):
            before,after=a[family][label],b[family][label]
            assert canonical(before)==canonical(after),(family,label)
            assert set(after['arms'])=={'true','fresh'}
            for k,r in after['arms'].items():
                assert r['passes'] and len(r['lifted'])==2
                arms+=1;lifts+=len(r['lifted'])
            rows.append(dict(family=family,role=label,physical_receipt_sha256=sha256(canonical(after)).hexdigest()))
    assert arms==b['decoded_comparisons']==274 and lifts==548
    assert canonical(old['raw']['table']['after_missing'])==canonical(new['raw']['table']['after_missing'])
    assert new['raw']['table']['width']==42 and len(new['raw']['interventions'])==34
    assert canonical(old['same_complete_inputs_on_both_parents'])==canonical(new['same_complete_inputs_on_both_parents'])
    out=dict(source_sha256=sha256(path.read_bytes()).hexdigest(),matched_comparisons=arms,signed_lifts=lifts,
             fork_receipts=rows,calibration_width=42,omissions=34,fixed_original_both_parents_equal=True,
             stage_calls=len(TRACE),seconds=round(perf_counter()-start,4),raw_table_missing=new['raw']['table']['after_missing'])
    (HERE/'supplied_control.json').write_text(json.dumps(out,indent=2)+'\n')
    print(arms,lifts,len(rows),len(TRACE),out['seconds'],flush=True)
