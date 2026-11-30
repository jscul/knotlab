"""Read frozen files and the earlier objects index without changing the tracker."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent
ROOT=STUDY.parents[1]
FREEZE='c95734e116'
CLOSE='2b9d45d54a'
QUERIES=('four-clause','bare chain of nine','two layers up','2n-15','six disjoint agreement readings',
         'closing through a knot','block majority tower','signed majority not all equal')


def read(*cmd):
    return subprocess.check_output(cmd,cwd=ROOT)


def lookup(q):
    result=json.loads(read(sys.executable,'-B','scripts/track.py','objects',q,'--until','2026-11-30',
                           '--exclude',STUDY.name,'--limit','8','--json'))
    return {name:[{'id':r['id'],'record':r['record']} for r in section] for name,section in result.items()}


def run():
    ap=argparse.ArgumentParser()
    ap.add_argument('--pilot',action='store_true')
    args=ap.parse_args()
    t=perf_counter()
    prior={QUERIES[0]:lookup(QUERIES[0])}
    print('first index query seconds',perf_counter()-t)
    if args.pilot:
        return
    for q in QUERIES[1:]:
        prior[q]=lookup(q)
    digests={}
    for line in (STUDY/'frozen.sha256').read_text().splitlines():
        expected, path=line.split()
        matches={ref:sha256(read('git','show',ref+':'+path)).hexdigest()==expected for ref in (FREEZE,CLOSE)}
        matches['working record']=sha256((ROOT/path).read_bytes()).hexdigest()==expected
        assert all(matches.values())
        digests[path]=matches
    imported=['research/FOUR-CLAUSE-20261127-001/fourclause.py','research/UPPER-GROWN-20261127-001/boxes.py',
              'research/RING-BOND-20261127-001/ringbond.py']
    diff=read('git','diff','--name-only',FREEZE,CLOSE,'--',*imported).decode().splitlines()
    result={'frozen files':digests,'direct imports changed from freeze to close':diff,
            'dated commits':{ref:read('git','show','-s','--format=%aI',ref).decode().strip()
                             for ref in (FREEZE,CLOSE)},
            'post directory present':(STUDY/'post').is_dir(),'index queries excluding the reviewed study':prior}
    (HERE/'record_audit.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    run()
