"""Independent integrity, root selection and paired medians. Run under the project Python with NumPy."""
from base64 import b64decode
from collections import Counter
from datetime import datetime
import gzip
import hashlib
import json
from math import log
from pathlib import Path
from statistics import median
import sys
import numpy as np

TICKET='FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A'
ROOT=Path(__file__).resolve().parents[2]
FAMILY=TICKET+'-E001_fine_weights'
EXPERIMENT=ROOT/'experiments'/TICKET/FAMILY
OUT=ROOT/'artifacts'/TICKET/FAMILY
D=(62500,125000,250000,500000,1000000,2000000,4000000)
V=D+(8000000,16000000)
WS=(1000,2000,8000,*range(3740,3761))
MASK=(1<<64)-1


def seed_for(t):
    return int.from_bytes(hashlib.sha256(f'{TICKET}|accretion|tape_{t:02d}'.encode()).digest()[:8],'big')


def ranked(t,sizes):
    seed=seed_for(t)
    low=3;best=[];results={}
    for n in sizes:
        while low<n:
            high=min(low+262144,n)
            ids=np.arange(low,high,dtype=np.uint64)
            mixed=ids^np.uint64(seed^0xa4093822299f31d0)
            mixed=(mixed^(mixed>>30))*np.uint64(0xbf58476d1ce4e5b9)
            mixed=(mixed^(mixed>>27))*np.uint64(0x94d049bb133111eb)
            mixed^=mixed>>31
            positions=np.argpartition(mixed,min(1,len(mixed)-1))[:2]
            best=sorted([*best,*[(int(mixed[i]),low+int(i)) for i in positions]])[:2]
            low=high
        results[n]=[v for _,v in best]
    return results


def check_curve(curve,n,at_zero):
    counts={int(k):v for k,v in curve['counts'].items()}
    ecc=curve['eccentricity']
    expected={0,*range(1,min(16,ecc)+1),ecc}
    r=1
    while r<=ecc:
        expected.add(r);r*=2
    assert set(counts)==expected and counts[0]==at_zero and counts[ecc]==n
    values=[counts[k] for k in sorted(counts)]
    assert values==sorted(set(values))
    for p,r in zip((1,5,10,25,50,75,90,95,99,100),curve['radii_at_percent'],strict=True):
        assert 0<=r<=ecc
        assert all((dist<r)==(100*count<p*n) for dist,count in counts.items())
    assert 0<=curve['clearance']<=ecc


def main():
    contract=json.loads((EXPERIMENT/'contract.json').read_text())
    for path,digest in contract['input_sha256'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest
    root_checks={t:ranked(t,D if t<16 else V) for t in range(32)}
    counts=Counter();physical={};validation_dates=[]
    raw=OUT/'run/results.jsonl'
    with raw.open()as f:
        for line in f:
            rec=json.loads(line); body=rec['result'];t=body['tape'];w=body['weight_thousandths']
            assert rec['status']=='ok' and (t,w)not in physical and w in WS and body['seed']==seed_for(t)
            if t>=16:validation_dates.append(datetime.fromisoformat(rec['finished_at']))
            data=gzip.decompress(b64decode(body['metrics_jsonl_gzip_base64'],validate=True))
            assert hashlib.sha256(data).hexdigest()==body['metrics_jsonl_sha256']
            rows=list(map(json.loads,data.splitlines()));ns=D if t<16 else V
            assert tuple(row['names']for row in rows)==ns
            previous=None
            for row in rows:
                n,L,peak,k,when=(row[key]for key in ('names','selvage','peak_selvage','knots','first_peak_write'))
                assert L==2*n-k-2 and n+k==1+row['pairs']
                assert (when+peak+2)%2==0 and 3<=(when+peak+2)//2<=n
                assert 3<=L<=peak<=n and when<=k and k-when>=peak-L
                assert row['grown_names']==root_checks[t][n]
                if previous:
                    assert peak>=previous['peak_selvage'] and when>=previous['first_peak_write']
                    if peak>previous['peak_selvage']:assert when>previous['knots']
                hists=(row['closed_incident'],row['selvage_incident'])
                assert [sum(h.values()) for h in hists]==[n-L,L]
                assert sum(int(p)*v for h in hists for p,v in h.items())==3*k
                assert row['seed_set']['eccentricity']<=row['parent_route_max']
                check_curve(row['seed_set'],n,3);check_curve(row['depth_from_selvage'],n,L)
                for curve in row['root_curves'].values():check_curve(curve,n,1)
                counts['root_curves']+=len(row['root_curves']);counts['seed_union_curves']+=1;counts['selvage_depth_curves']+=1
                previous=row
            physical[t,w]={r['names']:(r['seed_set']['eccentricity'],r['selvage'],r['peak_selvage'])for r in rows}
            counts['cases']+=1;counts['snapshots']+=len(rows)
    assert counts['cases']==768 and counts['snapshots']==6144
    table=json.load(gzip.open(OUT/'measurements.json.gz','rt'))
    for c,ids,ns in [('discovery',range(16),D),('validation',range(16,32),V)]:
        for w in WS:
            for i,n in enumerate(ns):
                item=table[c][str(w)]['sizes'][str(n)]
                for index,key in enumerate(('height','selvage','peak_selvage')):
                    direct=[physical[t,w][n][index] for t in ids]
                    assert item['metrics'][key]['median']==median(direct)
                if i>=2:
                    direct=sorted(log(physical[t,w][n][0]/physical[t,w][ns[i-2]][0])/log(4) for t in ids)
                    result=item['slope']['summary']
                    assert result['median']==median(direct) and result['ci']==[direct[3],direct[12]]
    with raw.open('rb')as f:raw_hash=hashlib.file_digest(f,'sha256').hexdigest()
    sealed=json.loads((OUT/'discovery_prediction.json').read_text())
    first_valid=min(validation_dates);sealed_at=datetime.fromisoformat(sealed['written_utc'])
    assert sealed_at<first_valid and sealed['validation_records_skipped']==sealed['validation_payloads_decoded']==0
    proof={'discovery_prediction_utc':sealed_at.isoformat(),'earliest_validation_case_finish_utc':first_valid.isoformat(),
           'checks':dict(counts),'frozen_inputs':len(contract['input_sha256']),'separate_tapes':32,
           'independently_ranked_grown_populations':sum(map(len,root_checks.values())),
           'sha256_raw':raw_hash,'input_sha256':contract['input_sha256']}
    (OUT/'audit.json').write_text(json.dumps(proof,indent=2)+'\n')
    print(proof['checks'],'raw',raw_hash)


if __name__=='__main__':main()
