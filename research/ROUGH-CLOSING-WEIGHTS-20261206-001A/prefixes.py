"""Emit shared, independently checked, first-attainment prefixes; these contain no fitted measurements."""

from hashlib import sha256
import gzip
import json
from pathlib import Path
import sys


TICKET='ROUGH-CLOSING-WEIGHTS-20261206-001A'
HOME=Path(__file__).resolve().parent
ROOT=HOME.parents[1]
FAMILY=TICKET+'-E001_closing_weights'
OUT=ROOT/'artifacts'/TICKET/FAMILY
sys.path.insert(0,str(ROOT/'experiments'/TICKET/FAMILY))
sys.path.insert(0,str(ROOT/'research'/'ROUGH-WEAVE-20261206-001A'))
from accretion import Growth
from job import WEIGHTS, invoke, seed_for


def main():
    store=OUT/'prefixes'
    store.mkdir(exist_ok=True,parents=True)
    records=[]
    for weight in WEIGHTS:
        limit=16 if weight in (100,374,800) else 4
        for tape in range(limit):
            event=json.loads(invoke(weight,seed_for(tape),(640,),prefix=True))
            rows=list(map(tuple,event['knots']))
            g=Growth()
            assert rows[0]==(0,1,2)
            for t in rows[1:]:
                if t[-1]==len(g.incident):
                    assert t[:2] in g.fresh.index
                else:
                    assert t in g.close.index
                g.write(t)
            assert len(g.incident)==640 and rows[-1][-1]==639
            digest=sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest()
            data={**event,'seed_id':tape,'seed_integer':seed_for(tape),'weight_hundredths':weight,'knots_sha256':digest}
            payload=gzip.compress(json.dumps(data,separators=(',',':')).encode(),compresslevel=5,mtime=0)
            filename=f'w{weight:03d}_s{tape:02d}.json.gz'
            pending=store/(filename+'.part')
            pending.write_bytes(payload)
            pending.replace(store/filename)
            records.append({'file':filename,'weight':weight,'tape':tape,'names':640,'knots':len(rows),
                            'seed':seed_for(tape),'knots_sha256':digest,'compressed_sha256':sha256(payload).hexdigest()})
    (store/'index.json').write_text(json.dumps(records,indent=1)+'\n')
    print('verified physical prefixes',len(records))


if __name__=='__main__':main()
