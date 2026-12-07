"""Portable primary output and checked chronological first-attainment rosters."""
from argparse import ArgumentParser
from hashlib import sha256
import gzip
import json
from pathlib import Path
import sys

from analysis import TICKET,ROOT,FAMILY,OUT
from job import WEIGHTS,seed_for,invoke
sys.path.insert(0,str(ROOT/'research'/'ROUGH-WEAVE-20261206-001A'))
from accretion import Growth


def prefixes():
    store=OUT/'prefixes'
    store.mkdir(exist_ok=True,parents=True)
    index=[]
    for w in WEIGHTS:
        for t in (0,1,2,3,16,17,18,19):
            obj=json.loads(invoke(w,seed_for(t),[1024],'prefix'))
            rows=list(map(tuple,obj['knots']))
            g=Growth()
            assert rows[0]==(0,1,2)
            for row in rows[1:]:
                if row[-1]==len(g.incident):
                    assert row[:2] in g.fresh.index
                else:
                    assert row in g.close.index
                g.write(row)
            assert len(g.incident)==1024 and rows[-1][-1]==1023
            row_hash=sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest()
            obj.update(seed_id=t,seed_integer=seed_for(t),weight_thousandths=w,knots_sha256=row_hash)
            content=gzip.compress(json.dumps(obj,separators=(',',':')).encode(),compresslevel=6,mtime=0)
            name=f'w{w:04d}_s{t:02d}.json.gz';tmp=store/(name+'.part')
            tmp.write_bytes(content);tmp.replace(store/name)
            index.append(dict(file=name,tape=t,weight=w,names=1024,knots=len(rows),seed=seed_for(t),
                              knots_sha256=row_hash,compressed_sha256=sha256(content).hexdigest()))
    tmp=store/'index.json.part';tmp.write_text(json.dumps(index,indent=1)+'\n');tmp.replace(store/'index.json')
    print('physically verified and exported',len(index),'exact prefixes')


def archive():
    source=OUT/'run/results.jsonl';data=source.read_bytes()
    chunks=[]
    for offset in range(0,len(data),16*2**20):
        raw=data[offset:offset+16*2**20]
        compressed=gzip.compress(raw,compresslevel=6,mtime=0)
        name=f'full_results_{len(chunks):02}.gz'
        (OUT/name).write_bytes(compressed)
        chunks.append({'file':name,'raw_bytes':len(raw),'gzip_bytes':len(compressed),'gzip_sha256':sha256(compressed).hexdigest()})
    full=sha256(data).hexdigest()
    reloaded=b''.join(gzip.decompress((OUT/v['file']).read_bytes())for v in chunks)
    assert reloaded==data and reloaded.count(b'\n')==32*len(WEIGHTS)
    manifest={'records':reloaded.count(b'\n'),'raw_bytes':len(data),'raw_sha256':full,
              'payload':'Concatenate decompressed parts in the given order to rebuild run/results.jsonl.','parts':chunks}
    (OUT/'full_results.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('all bytes verified',len(data),full)


if __name__=='__main__':
    parser=ArgumentParser();parser.add_argument('action',choices=['prefixes','archive'])
    args=parser.parse_args()
    if args.action=='prefixes':prefixes()
    else:archive()
