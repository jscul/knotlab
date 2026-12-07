"""One rational closing weight and one fresh tape per runner case."""
from base64 import b64decode, b64encode
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess

TICKET = 'FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A'
HERE = Path(__file__).resolve().parent
EXE = HERE / 'fine_accretion'
CONTROL = (1000,2000,8000)
PRIMARY = tuple(range(3740,3761,2))
FINE = tuple(range(3740,3761))
WEIGHTS = (*CONTROL, *FINE)
COMMON = (62500,125000,250000,500000,1000000,2000000,4000000)
LARGE = (*COMMON,8000000,16000000)


def seed_for(tape):
    name = f'{TICKET}|accretion|tape_{tape:02d}'
    return int.from_bytes(sha256(name.encode()).digest()[:8],'big')


def setup(params):
    if params:
        raise ValueError('The complete weight, tape and size list is frozen')
    if not EXE.is_file():
        raise FileNotFoundError(EXE)


def cases():
    for tape in range(32):
        for weight in WEIGHTS:
            yield f'tape_{tape:02d}_weight_{weight:04d}', {
                'weight_thousandths':weight, 'tape':tape, 'seed':seed_for(tape),
                'cohort':'discovery' if tape<16 else 'validation',
                'sizes':COMMON if tape<16 else LARGE,
            }


def invoke(weight, seed, sizes, mode=None):
    cmd=[str(EXE),str(weight),str(seed),','.join(map(str,sizes))]
    if mode:
        cmd.append(mode)
    return subprocess.run(cmd,check=True,capture_output=True).stdout


def validate(row, n, previous):
    assert n == row['names'] and n+row['knots']==row['pairs']+1
    L=row['selvage']
    assert 2*n-row['knots']-2==L
    assert 0<=row['old_offers']<=L<=row['peak_selvage']<=n
    assert 1<=row['first_peak_write']<=row['knots']
    assert sum(row['closed_incident'].values())==n-L
    assert all(int(k)>=4 and int(k)%2==0 for k in row['closed_incident'])
    assert sum(row['selvage_incident'].values())==L
    assert len(set(row['grown_names']))==2 and min(row['grown_names'])>=3
    assert row['seed_set']['eccentricity']<=row['parent_route_max']
    assert row['depth_from_selvage']['counts']['0']==L
    assert row['seed_set']['counts']['0']==3
    assert row['root_curves'][str(row['deepest_name'])]['clearance']==row['depth_from_selvage']['eccentricity']
    for curve in (row['depth_from_selvage'],row['seed_set'],*row['root_curves'].values()):
        counts=list(curve['counts'].values())
        assert counts==sorted(counts) and counts[-1]==n and curve['radii_at_percent'][-1]==curve['eccentricity']
        assert curve['radii_at_percent']==sorted(curve['radii_at_percent'])
    if previous:
        assert row['peak_selvage']>=previous['peak_selvage'] and row['knots']>previous['knots']
        assert row['expected_old_sum']>=previous['expected_old_sum']
        if row['peak_selvage']==previous['peak_selvage']:
            assert row['first_peak_write']==previous['first_peak_write']


def run(_case_id,payload):
    raw=invoke(payload['weight_thousandths'],payload['seed'],payload['sizes'])
    previous=None
    for n,line in zip(payload['sizes'],raw.splitlines(),strict=True):
        row=json.loads(line)
        validate(row,n,previous)
        previous=row
    return {**payload,'metrics_jsonl_sha256':sha256(raw).hexdigest(),
            'metrics_jsonl_gzip_base64':b64encode(gzip.compress(raw,mtime=0,compresslevel=6)).decode()}


def read_metrics(case):
    raw=gzip.decompress(b64decode(case['metrics_jsonl_gzip_base64'],validate=True))
    assert sha256(raw).hexdigest()==case['metrics_jsonl_sha256']
    return [json.loads(line) for line in raw.splitlines()]
