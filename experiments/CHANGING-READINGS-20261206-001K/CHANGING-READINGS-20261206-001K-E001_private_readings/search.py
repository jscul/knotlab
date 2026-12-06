"""Exhaust the frozen five-birth prefix or retain the first doubly private grown witness."""
from collections import Counter
from hashlib import sha256
from itertools import islice
import json
import gzip
from pathlib import Path
import subprocess
import sys
from time import perf_counter

ROOT=Path(__file__).resolve().parents[3]
K=Path(__file__).resolve().parent.parent.name
B=K[:-1]+'B'
sys.path.insert(0,str(ROOT/'experiments'/B/(B+'-E001_separate_parts')))
from shortest import OriginalBook, check, cuts_to_events, depth_five
from observer import evaluate
from reading import ORIGINALS, read_words

REV='da460c2d9ee8286ef9a3f38826939674cb9eb4f8'
J='GROWN-RECURSION-20261205-001J'
name=f'artifacts/{J}/{J}-E001_unselected/donors/group-0.json'

def main():
    start=perf_counter()
    raw=subprocess.check_output(['git','show',REV+':'+name],cwd=ROOT)
    base=tuple(map(tuple,json.loads(raw)['base']))
    book=OriginalBook(base)
    failures=Counter()
    tested=comps=0
    first=None
    for rank,offer in enumerate(islice(depth_five(base),256),1):
        tested=rank
        before,after=book.read(offer)
        for axes,tables in book.candidates(offer,before,after):
            comps+=1
            out=check(base,offer,axes,tables)
            failures[out['at']]+=1
            if not out['passes']:
                continue
            events=cuts_to_events(base,offer.writes)
            rosters=(base+tuple(w.knot for w in offer.writes[:-1]),base+tuple(w.knot for w in offer.writes))
            assert all(tuple(read_words(s,axes))==w for s,w in zip(rosters,tables,strict=True))
            broad=evaluate(base,events[:-1],events[-1],limits=dict(original_private_measurement=False,colorings_per_pair=16384,distinct_quartets=400000,conflicts_per_query=1000000,backgrounds_per_comparison=4096))
            assert broad['status']=='qualified' and all(x not in ORIGINALS for x in out['own_measured_names'])
            first=dict(rank=rank,base=base,events=events,read=out,black_box=broad)
            break
        if first:break
    receipt=dict(revision=REV,path=name,sha256=sha256(raw).hexdigest(),source_class='Existing independently grown J lower, legal enumerated offers.',
                 limit=256,total_shapes_tested=tested,comparisons=comps,outcomes=failures,first=first,seconds=perf_counter()-start)
    p=ROOT/'artifacts'/K/(K+'-E001_private_readings')/'reading.json.gz'
    p.write_bytes(gzip.compress(json.dumps(receipt,separators=(',',':')).encode(),mtime=0))
    print({k:v for k,v in receipt.items() if k!='first'},'witness',first is not None,flush=True)
if __name__=='__main__':main()
