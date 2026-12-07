"""Audit every published 1,024-name rational tape and four larger physical checkpoints."""

from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from itertools import product
import gzip
import json
from pathlib import Path

from rational_tapes import ROOT,read,rebuild,tape_seed


ART=next((ROOT/'artifacts/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A').glob('*E001*'))
WEIGHTS=(1000,2000,*range(3740,3761),8000)
LARGE={(1000,0),(3749,0),(3751,16),(8000,16)}


def records():
    for line in (ART/'run/results.jsonl').read_text().splitlines():
        row=json.loads(line)
        if row['status']=='ok' and row.get('result'):
            entry=row['result']
            data=gzip.decompress(b64decode(entry['metrics_jsonl_gzip_base64'],validate=True))
            assert sha256(data).hexdigest()==entry['metrics_jsonl_sha256']
            assert entry['seed']==tape_seed(entry['tape'])
            yield entry,[json.loads(s) for s in data.splitlines()]


def small():
    entries=read(ART/'prefixes/index.json')
    expected=set(product(WEIGHTS,(0,1,2,3,16,17,18,19)))
    assert len(entries)==len(expected)
    results=[]
    for item in entries:
        w,t=item['weight'],item['tape']
        expected.remove((w,t))
        path=ART/'prefixes'/item['file']
        assert sha256(path.read_bytes()).hexdigest()==item['compressed_sha256']
        source=read(path)
        assert source['seed_integer']==item['seed']==tape_seed(t)
        assert source['names']==1024 and source['weight_thousandths']==w and source['seed_id']==t
        raw=source['knots']
        assert sha256(json.dumps(raw,separators=(',',':')).encode()).hexdigest()==item['knots_sha256']==source['knots_sha256']
        obtained=rebuild(w,t,1024,raw)
        assert obtained['write_hash']==source['write_hash'] and obtained['writes']==len(raw)==item['knots']
        results.append(obtained)
    assert not expected
    return {'distinct_physical_histories':len(results),'total_checked_writes':sum(r['writes'] for r in results),'histories':results}


def large():
    expected=set(LARGE)
    results=[]
    for e,rows in records():
        key=e['weight_thousandths'],e['tape']
        if key in expected:
            expected.remove(key)
            assert rows[0]['names']==62500
            path=ART/'prefixes'/f'w{key[0]:04d}_s{key[1]:02d}.json.gz'
            obtained=rebuild(*key,62500,read(path)['knots'],rows[0])
            results.append(obtained)
    assert not expected,expected
    return {'distinct_histories':len(results),'total_checked_writes':sum(r['writes'] for r in results),'full_metric_checkpoints':results}


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('part',choices=('small','large'))
    args=cli.parse_args()
    print(json.dumps(small() if args.part=='small' else large(),indent=2))
