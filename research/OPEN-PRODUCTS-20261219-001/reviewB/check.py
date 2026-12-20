"""Local original-word checks for the return, an alternative, and its iterated signs."""

from itertools import product
from time import perf_counter
from pathlib import Path
import argparse
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'reviewA'))
from witness import classify,four_free,pair_odd


def crossing_table(h,reads):
    out=set()
    for c,w,x,y,z in product((0,1),repeat=5):
        if any(required and not p for required,p in zip(reads,(x,y,z))):
            continue
        mask=(1-x)+2*(1-y)+4*(1-z)+8*(1-w)
        for a,b in product(range(4),repeat=2):
            for av in range(16):
                A=(a<<4)|av
                B=(b<<4)|(av^mask)
                sa,sb=A.bit_count()%2,B.bit_count()%2
                if A in (0,63) or B in (0,63) or sa^sb^c!=1^h or sa==sb==c==1:
                    break
            else:
                out.add((c,w,a,b))
    return out


def alternative():
    four=classify(four_free)
    firstpair=classify(pair_odd)
    assert firstpair==[(0,3)]
    spectrum={}
    for w in (0,1):
        lastpair=(0,3) if w else (1,2)
        successful=[]
        for pure_a,pure_b in product(four,repeat=2):
            signs=set()
            for a,b,x,y in product(pure_a,pure_b,firstpair[0],lastpair):
                A=a+16*(x&1)+32*(y&1)
                B=b+16*(x>>1)+32*(y>>1)
                if A in (0,63) or B in (0,63):
                    break
                signs.add((A.bit_count()%2,B.bit_count()%2))
            else:
                successful.append(sorted(signs))
        assert successful==[[(0,1),(1,0)] if not w else [(0,0),(1,1)]]
        spectrum[w]=successful[0]
    return spectrum


def run(pilot):
    cases=[(h,(1,1,1)) for h in (0,1)] if pilot else product((0,1),product((0,1),repeat=3))
    result={}
    for h,reads in cases:
        rows=crossing_table(h,reads)
        expected={(c,w,a,b) for c,w in product((0,1),repeat=2) for a,b in product((1,2),repeat=2)
                  if c<=h and (not all(reads) or c+w==h)}
        assert rows==expected
        result[f'{h}/{"".join(map(str,reads))}']=sorted({(c,w) for c,w,a,b in rows})
    output={'four_cross_restorations':result}
    if not pilot:
        output['one_reader_return']=alternative()
        for h in (0,1):
            masks={h}
            for k in range(1,18):
                position=(k*5+17)%k
                bit=1<<position
                masks={(w&~bit)|j for w in masks for j in ((bit,1<<k) if w&bit else (0,))}
                assert masks==({1<<j for j in range(k+1)} if h else {0})
        output['largest_checked_terminal_count']=18
    return output


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--pilot',action='store_true')
    start=perf_counter()
    results=run(parser.parse_args().pilot)
    results['seconds']=round(perf_counter()-start,6)
    print(json.dumps(results,indent=2))
