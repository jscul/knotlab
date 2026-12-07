"""Seal the prespecified nominations using only the first sixteen tape identifiers."""
from datetime import datetime,timezone
from hashlib import sha256
from math import log
import json
from statistics import median
from analysis import OUT, PRIMARY, FINE, band
from job import WEIGHTS, read_metrics

ENDS=(250000,1000000,4000000)
def forecast(raw,primary):
    projections={}
    for target in ('two','four','free','free_distinct'):
        rows=[]
        for w in primary:
            tapes=[raw[w,t] for t in range(16)]
            target_alpha=median(log(v[4000000]/v[62500])/log(64)for v in tapes)
            if target=='two':target_alpha=.5
            elif target=='four':target_alpha=.25
            else:
                if not .15<=target_alpha<=.85:continue
                if target=='free_distinct'and (band(target_alpha,.5)or band(target_alpha,.25)):continue
            windows=[median(log(v[n]/v[n//4])/log(4) for v in tapes)for n in ENDS]
            err=max(abs(log(m/target_alpha)) for m in windows) if min(windows)>0 else None
            rows.append({'weight_thousandths':w,'alpha':target_alpha,'power':1/target_alpha,
                         'validation_fourfold_height_ratio_prediction':4**target_alpha,
                         'discovery_window_medians':windows,'worst_log_error':err,
                         'all_discovery_height_medians_in_band':all(band(m,target_alpha)for m in windows)})
        rows.sort(key=lambda row:(row['worst_log_error'] if row['worst_log_error'] is not None else float('inf'),row['weight_thousandths']))
        projections[target]={'nominee':rows[0] if rows else None,
            'all_discovery_height_pass':[v['weight_thousandths'] for v in rows if v['all_discovery_height_medians_in_band']]}
    return projections


def main():
    source=OUT/'run/results.jsonl';digests={};raw={};record_count=0;skipped=0
    with source.open('rb')as f:
        for line in f:
            if not line.endswith(b"\n"):
                continue
            rec=json.loads(line)
            # A validation record's payload is never selected or decoded.
            tid=int(rec['case'].split('_')[1])
            if tid>=16:
                skipped+=1;continue
            assert rec['status']=='ok'
            case=rec['result'];w,t=case['weight_thousandths'],case['tape'];assert t==tid and (w,t)not in raw
            raw[w,t]={row['names']:row['seed_set']['eccentricity'] for row in read_metrics(case)}
            digests[rec['case']]=case['metrics_jsonl_sha256'];record_count+=1
    if record_count!=16*len(WEIGHTS):
        print('discovery receipts:',record_count,'of',16*len(WEIGHTS));return 1
    record={'written_utc':datetime.now(timezone.utc).isoformat(),'discovery_cases':record_count,
            'validation_payloads_decoded':0,'validation_records_skipped':skipped,
            'sha256_of_discovery_receipt_digest_map':sha256(json.dumps(digests,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
            'primary':forecast(raw,PRIMARY),'fine':forecast(raw,FINE)}
    dest=OUT/'discovery_prediction.json'
    with dest.open('x')as output:output.write(json.dumps(record,indent=2,allow_nan=False)+'\n')
    print(record['written_utc'],sha256(dest.read_bytes()).hexdigest())
    return 0


if __name__=='__main__':raise SystemExit(main())
