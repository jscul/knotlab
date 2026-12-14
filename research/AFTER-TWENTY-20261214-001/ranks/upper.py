"""Bound fixed whole-family unused means. Reuse the checked live-set and reservation rules."""
from fractions import Fraction as F
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
PRIOR=HERE.parents[1]/'OFFERED-RETURNS-20261214-001'
def load(name):
    s=spec_from_file_location(name,PRIOR/'horizons'/(name+'.py'))
    m=module_from_spec(s)
    s.loader.exec_module(m)
    return m
live, reserve=load('live'),load('reserve')
menu=live.menu

def examine(e,last):
    a=len(e.acting.names)
    first=menu.coverage(e)
    share=live.live(e)
    price=F(share['upper_share'])
    assert 0<=price<=F(first['p'])
    # No matches may remain untouched at rank two for this particular use of the bound.
    result=menu.fresh.FixedRank(e,2,e.paid.output[-1]+1).run()
    assert not any(F(x) for x in result['fresh_means'][1:])
    service=reserve.service(e)
    table=reserve.table(a,service)
    assert F(service[0],service[1])==F(first['share'])
    for n in [3,8,21]:
        assert reserve.cap(a,table,n,True)<=reserve.cap(a,table,n)
    worst,first_miss=F(0),None
    by_rank={}
    for n in range(3,last+1):
        v=price*reserve.cap(a,table,n)
        if n in (3,6,12,13,16,20,21,22,24,26,30,34,50,64,128,256,512,last):
            by_rank[n]=v
        if v>=1:
            first_miss=[n,v]
            break
        worst=max(worst,v)
    return dict(source=e.number,acting=a,menu=first,live=share,through=n-int(first_miss is not None),largest_upper=worst,
                first_inconclusive=first_miss,selected_upper=by_rank)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument('roster',type=Path)
    p.add_argument('--first',type=int,default=112)
    p.add_argument('--stop',type=int)
    p.add_argument('--last',type=int,default=512)
    opts=p.parse_args()
    ledger=json.loads(opts.roster.read_text())
    base,book=menu.fresh.reload_candidates(ledger)
    rows=[]
    for e in book.entries[opts.first:opts.stop]:
        rows.append(examine(e,opts.last))
        print(e.number,rows[-1]['through'],float(rows[-1]['largest_upper']),file=sys.stderr,flush=True)
    print(json.dumps(rows,indent=2,default=str))
