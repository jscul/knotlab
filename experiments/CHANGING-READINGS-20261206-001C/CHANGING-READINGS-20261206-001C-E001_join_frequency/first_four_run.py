"""Supervise sealed per-donor computations, persisting each completed donor."""
import gzip
from hashlib import sha256
import json
from multiprocessing import get_context
from pathlib import Path
from subprocess import check_output
import sys
from time import perf_counter

import first_four as sealed

SEAL = '32326148a7e1b59e38d3bda216985b5303dd39b7'
HERE = Path(__file__).resolve().parent
ART = sealed.ROOT / 'artifacts' / HERE.parent.name / HERE.name

def main():
    component = HERE / 'first_four.py'
    blob = check_output(['git','show',SEAL+':'+component.relative_to(sealed.ROOT).as_posix()],cwd=sealed.ROOT)
    if component.read_bytes()!=blob:
        raise ValueError('The four-draw scoring code differs from its freeze')
    start=perf_counter()
    size=32
    destination=Path(sys.argv[1])
    destination.mkdir(parents=True,exist_ok=True)
    cases=[(arm,i,size) for arm in sealed.ARMS for i in range(128)]
    filename=lambda arm,i: destination / f'{arm}-{i:03d}.json.gz'
    todo=[item for item in cases if not filename(*item[:2]).is_file()]
    with get_context('fork').Pool(4,maxtasksperchild=12) as pool:
        for row in pool.imap_unordered(sealed.choose,todo):
            name=filename(row['source_arm'],row['index'])
            scratch=name.with_suffix('.tmp')
            scratch.write_bytes(gzip.compress(json.dumps(row,separators=(',',':')).encode(),mtime=0))
            scratch.replace(name)
    rows=[json.loads(gzip.decompress(filename(arm,i).read_bytes())) for arm,i,_ in cases]
    for row,(arm,i,_) in zip(rows,cases,strict=True):
        if (row['source_arm'],row['index'],row['draws'])!=(arm,i,size):
            raise ValueError('Incomplete fixed lower frame')
    evidence={'estimand':'First four raw offers, paid ordered four-spelling family, exact signed two-lower witness.',
              'lower_seal':sealed.SEAL,'settings':dict(namespace=sealed.NAMESPACE,per_donor=size,pilot=False),
              'scoring_sha256':sha256(blob).hexdigest(),'seconds':perf_counter()-start,'summary':sealed.summary(rows,size),'donors':rows}
    p=ART/'first_four.json.gz'
    p.write_bytes(gzip.compress((json.dumps(evidence,separators=(',',':'))+'\n').encode(),mtime=0))
    print(evidence['summary'],flush=True)
if __name__=='__main__':
    main()
