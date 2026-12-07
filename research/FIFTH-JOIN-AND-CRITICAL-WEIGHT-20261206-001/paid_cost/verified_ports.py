"""Repeat the registered W chronology and both ancestors using the exact ternary witness cover."""
from hashlib import sha256
from pathlib import Path
from resource import RUSAGE_SELF,RUSAGE_CHILDREN,getrusage
from time import perf_counter
from unittest.mock import patch
import argparse
import gzip
import json
import sys

from profile_w import OLD_W,ROOT,TAPE,faithful_replay,read
from fifth_port import run
from fourth_archive import paid_search
from fast_ternary import HERE,TRACE,exact_gate


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def expected_witness(original):
    return [original['verified']]+[a['results'][0]['top']['winner'] for a in original['parent_checks']]


def layout(paid):
    def entries(group):
        return {label:(row['anchor'],row['mark_age'],row['private'],row.get('reinstall_payer'),
                       sorted((arm,len(f['trace']),[item['age'] if 'age' in item else item.get('birth_age') for item in f['trace']]) for arm,f in row['arms'].items()))
                for label,row in paid[group].items()}
    return {g:entries(g) for g in ('final_forks','earlier_forks','nested_forks')}


def verify(n):
    now=perf_counter()
    expected=expected_witness(read(OLD_W))
    with patch.object(faithful_replay,'exact_gate',exact_gate):
        answer=run(n)
    physical=[answer['real_width21_read'],*answer['previous_depth3_parents_on_this_lower']]
    items=[]
    for i,winner in enumerate(physical):
        item={'status':winner['status'],'width':len(winner['proposal']['axes'])}
        if winner['status']=='passed':
            item.update(decoded=winner['paid']['decoded_comparisons'],independent=winner['independent']['passes'],
                        before_full=winner['raw']['table']['before_full'],after_missing=winner['raw']['table']['after_missing'])
            if n==320:
                ref=expected[i]
                assert tuple(ref['raw']['table']['after_missing'])==tuple(item['after_missing'])
                assert item['decoded']==ref['paid']['decoded_comparisons']
                assert json.dumps(layout(ref['paid']),sort_keys=True)==json.dumps(layout(winner['paid']),sort_keys=True)
                item['original_witness_tape_and_matched_payers']=True
        items.append(item)
    path=HERE/f'W{n}_full_replay.json.gz'
    body=json.dumps(answer,separators=(',',':'),sort_keys=True).encode()
    path.write_bytes(gzip.compress(body,compresslevel=3,mtime=0))
    receipt=dict(names=n,base_sha256=answer['base_sha256'],growth_sha256=answer['growth_sha256'],old_W_sha256=answer['old_W_sha256'],
                 proof_file=path.name,proof_sha256=digest(path),fully_requalified=answer['fully_requalified_W'],roles=items,
                 actual_full_ternary_calls=len(TRACE),call_seconds=[v['seconds'] for v in TRACE],
                 maximum_projections=max(v.get('total_ternary_projections',0) for v in TRACE),
                 seconds=round(perf_counter()-now,4),process_peak_kib=getrusage(RUSAGE_SELF).ru_maxrss,
                 child_peak_kib=getrusage(RUSAGE_CHILDREN).ru_maxrss,one_core=True)
    (HERE/f'W{n}_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(n,receipt['fully_requalified'],[(r['status'],r.get('decoded')) for r in items],receipt['seconds'],flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('n',type=int,choices=(320,640,1280));a=p.parse_args();verify(a.n)
