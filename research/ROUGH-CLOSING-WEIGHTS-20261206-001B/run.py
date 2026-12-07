"""Run the registered paired finite-roster measurements and their controls."""

from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from multiprocessing import TimeoutError as PoolTimeout
from multiprocessing import get_context
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
import argparse
import gzip
import json
import shlex
import subprocess

import panel
from panel import Roster, bond_supports, distances, first_names, paired
from logical import clipped_bonds, knotlab_receipt, pressure_control, small_bonds


STUDY = 'ROUGH-CLOSING-WEIGHTS-20261206-001'
EXP = lambda leaf, name: f'{STUDY}{leaf}/{STUDY}{leaf}-E001_{name}'
SOURCE = panel.ROOT/'artifacts'/EXP('A','closing_weights')/'prefixes'
OUTPUT = panel.ROOT/'artifacts'/EXP('B','bond_balls')
WEIGHTS = [100, 200, *range(360, 391, 2), 800]
CASES = [(w,s,n,k) for n,k in [(12,0),(20,0),(64,6),(256,5)]
         for s in range(4) for w in WEIGHTS]
CASES += [(w,s,640,5) for s in range(2) for w in (100,360,374,390,800)]


def packed(data):
    return json.dumps(data, separators=(',',':')).encode()


def digest(data):
    return sha256(data).hexdigest()


def atom(path, data, gz=False):
    body = packed(data) if gz else (json.dumps(data, indent=2)+'\n').encode()
    if gz:
        body = gzip.compress(body, compresslevel=5, mtime=0)
    temporary = path.with_suffix(path.suffix+'.tmp')
    temporary.write_bytes(body)
    temporary.replace(path)
    return digest(body)


@lru_cache(maxsize=8)
def get_input(weight, tape):
    name=f'w{weight}_s{tape:02d}.json.gz'
    entry=next(a for a in json.loads((SOURCE/'index.json').read_text()) if a['file']==name)
    raw=(SOURCE/name).read_bytes()
    assert digest(raw)==entry['compressed_sha256']
    doc=json.loads(gzip.decompress(raw))
    assert doc['weight_hundredths']==weight and doc['seed_id']==tape
    assert digest(packed(doc['knots']))==entry['knots_sha256']==doc['knots_sha256']
    assert len(doc['knots'])==entry['knots']
    return doc['knots'], entry


def spot_checks(w, tape, n, roster, supports, matrix):
    actual={tuple(s) for s in supports}
    result={}
    if n==12:
        full=small_bonds(roster.knots,n)
        assert actual=={tuple(s) for s in full['minimal_supports']}
        assert full['bond_distance']==matrix
        result['literal_binary_assignments']=1<<n
        result['whole_allowed_states']=full['allowed']
        if (w,tape)==(374,0):
            unwritten=next(t for t in combinations(range(n),3) if t not in roster.written)
            result['canonical_written']=knotlab_receipt(roster.knots,roster.knots[0])
            result['canonical_unwritten']=knotlab_receipt(roster.knots,unwritten)
    if n==20 and tape==0 and w in (100,374,800):
        assert {s for s in actual if len(s)<=6}==set(bond_supports(roster,6))
        original=roster.colors
        try:
            roster.colors=[-c%3 for c in original]
            assert set(bond_supports(roster,0))==actual
        finally:
            roster.colors=original
        result.update(clipped_supports_and_reversed_class_order=True)
    if n in (64,256) and tape==0:
        slow=clipped_bonds(roster,0)
        assert {tuple(s) for s in slow['four_supports']}=={s for s in actual if len(s)==4 and 0 in s}
        result['six_step_walk_four_name_supports_through_root_zero']=len(slow['four_supports'])
    return result


def case_name(w,s,n):
    return f'w{w}_s{s:02d}_n{n}.json.gz'


def one_case(case):
    w,tape,n,order=case
    began=monotonic()
    knots,source=get_input(w,tape)
    rows=first_names(knots,n)
    roster=Roster(rows)
    assert len(roster.graph)==n and roster.attachments[3]==0
    effective=order
    capped=False
    try:
        supports=bond_supports(roster,order)
    except subprocess.TimeoutExpired:
        if not order:
            raise
        effective=order-1
        capped=True
        supports=bond_supports(roster,effective)
    profiles, bd=paired(roster,supports,effective)
    for i in range(n):
        step=distances(roster.graph,(i,))
        assert all(b is None or b==0 or 2*d<=3*(b-1) for b,d in zip(bd[i],step))
    checks=spot_checks(w,tape,n,roster,supports,bd)
    radius=effective-1 if effective else n-1
    record={
        'weight_hundredths':w,'tape':tape,'names':n,'knots':len(rows),'source':source,
        'prefix_sha256':digest(packed(rows)),'requested_max_support':order or n,
        'effective_max_support':effective or n,'exact_through_bond_radius':radius,
        'all_supports_exhausted':effective==0,'top_radius_timed_out':capped,
        'supports':sorted(supports,key=lambda x:(len(x),x)),
        'support_counts':dict(sorted(panel.Counter(map(len,supports)).items())),
        'pair_table_format':'row-major strict upper triangle, 255 means unbonded only when all supports were exhausted, otherwise not reached by the computed radius',
        'pair_table_hex':bytes(255 if bd[i][j] is None else bd[i][j] for i in range(n) for j in range(i+1,n)).hex(),
        'root_profiles':profiles,'selvage_names':sorted(roster.boundary),'checks':checks,
        'seconds':round(monotonic()-began,6),
    }
    name=case_name(w,tape,n)
    signature=atom(OUTPUT/'cases'/name,record,True)
    return {'file':name,'weight_hundredths':w,'tape':tape,'names':n,'radius':radius,
            'all_supports':effective==0,'capped':capped,'sha256':signature,'seconds':record['seconds']}


def controls():
    old=pressure_control()
    rows=[(0,1,2),(0,2,3),(0,3,4),(0,1,4)]
    roster=Roster(rows)
    assert set(bond_supports(roster,0))=={tuple(s) for s in old['minimal_supports']}
    assert set(bond_supports(roster,5))=={tuple(s) for s in old['minimal_supports']}
    return {'four_closed_control':{'rows':rows,'whole_allowed_states':old['allowed'],
                                  'minimal_supports':old['minimal_supports'],
                                  'all_subset_and_clipped_match_binary':True}}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,choices=(1,2),default=2)
    args=parser.parse_args()
    (OUTPUT/'cases').mkdir(exist_ok=True)
    started=monotonic()
    with TemporaryDirectory(prefix='rough-closing-bonds-') as scratch:
        folder=Path(scratch);exe=folder/'cyclic';limited=folder/'limited'
        subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra','-Werror','-o',str(exe),
                        str(panel.HERE/'cyclic_bonds.cpp')],check=True)
        limited.write_text('#!/bin/sh\nexec /usr/bin/prlimit --as=536870912 -- '+shlex.quote(str(exe))+' "$@"\n')
        limited.chmod(0o700)
        panel.BINARY=limited
        metadata=controls()
        records=[]
        cap=False
        with get_context('fork').Pool(args.workers) as pool:
            iterator=pool.imap_unordered(one_case,CASES,chunksize=1)
            for _ in CASES:
                left=720-(monotonic()-started)
                if left<=0:
                    cap=True;break
                try:
                    records.append(iterator.next(timeout=left))
                except PoolTimeout:
                    cap=True;break
                if len(records)%38==0 or len(records)==len(CASES):
                    print(f'Completed {len(records)} of {len(CASES)} rosters in {monotonic()-started:.1f}s.',flush=True)
        done={(r['weight_hundredths'],r['tape'],r['names']) for r in records}
        metadata.update(cases=sorted(records,key=lambda d:(d['names'],d['weight_hundredths'],d['tape'])),
                        case_count=len(records),intended=len(CASES),wall_cap=cap,
                        not_run=[c for c in CASES if c[:3] not in done],
                        workers=args.workers,seconds=round(monotonic()-started,4),
                        max_worker_child_kib=None)
        atom(OUTPUT/'index.json',metadata)


if __name__=='__main__':
    main()
