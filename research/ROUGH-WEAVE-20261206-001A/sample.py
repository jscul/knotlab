"""The fixed uniform-written-knot panel. A row prefix is the complete state at that knot count."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import resource
import sys
from time import perf_counter

from accretion import Growth, audit

HERE=Path(__file__).resolve().parent
SIZES=(256,1024,4096,16384,65536)


def compact(obj):
    return json.dumps(obj,separators=(',',':')).encode('utf-8')


def grow(seed_id):
    spelling=f'ROUGH-WEAVE-20261206-001A|uniform-written-knot|seed_{seed_id:02d}'
    digest=sha256(spelling.encode('utf-8')).digest()
    rng=Random(int.from_bytes(digest,'big'))
    growth=Growth()
    start=perf_counter()
    fresh_moves=0
    old_moves=0
    cumulative_old_share=0.0
    checks=[]
    terminal=False
    for size in SIZES:
        while len(growth.knots)<size:
            f,o=len(growth.fresh),len(growth.close)
            if f+o==0:
                terminal=True
                break
            cumulative_old_share+=o/(f+o)
            choice=growth.draw(rng)
            is_fresh=choice[-1]==len(growth.incident)
            growth.write(choice)
            fresh_moves+=int(is_fresh)
            old_moves+=int(not is_fresh)
        snap=audit(growth.knots)
        assert snap.pop('offered_knots')==growth.offered_knots()
        assert snap['fresh_offers']==len(growth.fresh) and snap['old_offers']==len(growth.close)
        actual=len(growth.knots)
        assert fresh_moves + old_moves == actual-1
        assert fresh_moves +3 == snap['names']
        assert not snap['final_offers']
        if not terminal:
            assert 3+fresh_moves-old_moves==snap['selvage_pairs']
            assert sum(snap['closed_degrees'].values())==old_moves
        snap.update({'requested_knots':size,'fresh_writes':fresh_moves,'old_writes':old_moves,
                     'cumulative_expected_old_choices':cumulative_old_share})
        checks.append(snap)
        if terminal: break
    raw=compact(growth.knots)
    row_hash=sha256(raw).hexdigest()
    stop='closed' if not growth.fresh.cards and not growth.close.cards else 'size horizon'
    head={'schema':'time-ordered-ternary-knots-v1','seed_id':seed_id,'seed_input':spelling,
          'seed_sha256':digest.hex(),'knots_sha256':row_hash,'stop':stop}
    payload=gzip.compress(compact({**head,'knots':growth.knots}),compresslevel=6,mtime=0)
    file=HERE/'samples'/f'seed_{seed_id:02d}.json.gz'
    pending=file.with_suffix(file.suffix+'.partial')
    pending.write_bytes(payload)
    stored=json.loads(gzip.decompress(pending.read_bytes()))
    assert len(stored['knots'])==len(growth.knots)
    assert sha256(compact(stored['knots'])).hexdigest()==row_hash
    pending.replace(file)
    return {**head,'file':file.name,'compressed_sha256':sha256(payload).hexdigest(),
            'bytes':len(payload),'actual_knots':len(growth.knots),'checks':checks,
            'seconds':round(perf_counter()-start,5)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    start=perf_counter()
    store=HERE/'samples'
    store.mkdir(exist_ok=True)
    completed=[]
    for i in range(16):
        case=grow(i)
        completed.append(case)
        print(case['seed_id'],case['actual_knots'],case['stop'],case['seconds'],flush=True)
    index=[{k:v for k,v in study.items() if k not in ('checks','seconds')} for study in completed]
    (store/'index.json').write_text(json.dumps(index,indent=1)+'\n')
    stats=[]
    for size in SIZES:
        snapshots=[v for tape in completed for v in tape['checks'] if v['knots']==size]
        closed=Counter()
        for v in snapshots:
            closed.update(v['closed_degrees'])
        stats.append({'knots':size,'reached_tapes':len(snapshots),'sum_names':sum(v['names'] for v in snapshots),
                      'sum_closed_names':sum(closed.values()),'pooled_closed_ring_lengths':dict(sorted(closed.items())),
                      'selvage_range':[min((v['selvage_pairs'] for v in snapshots),default=None),
                                       max((v['selvage_pairs'] for v in snapshots),default=None)],
                      'number_of_distinct_ring_lengths_on_each_tape':[len(v['closed_degrees']) for v in snapshots]})
    out={'python':sys.version,'sampling':'one equal slot per distinct admissible written triple',
         'sizes':SIZES,'panel':completed,'statistics':stats,'total_seconds':round(perf_counter()-start,4),
         'max_process_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (HERE/'run.json').write_text(json.dumps(out,indent=1)+'\n')
    print('seconds',out['total_seconds'],flush=True)


if __name__=='__main__':
    main()
