"""Profile the fixed role 4064 of the pre-enrolled common right fourth parent."""
from collections import Counter
from functools import partial,wraps
from time import perf_counter
from unittest.mock import patch
import faulthandler
import gzip
import json
import sys

from profile_w import ROOT,faithful_replay,matched_width,paid_search,read
from fourth_archive import RESULTS,object_sha,file_sha
from fifth_fast_paid_job import EarlierWords,exact_only

PLAN=RESULTS/'w100-s00-n640-C-topology_paid.json'
def fixed():
    p=read(PLAN);spec=p['future_paid_cases'][0]
    source=read(ROOT/spec['source']['file']);bank=read(ROOT/spec['bank']['file'])
    rows=[]
    for r in p['future_paid_cases']:
        selected=source['fifth_signed'][r['signed_position']-1]
        pair=source['fourth_signed_reads'][str(selected['fourth_indices'][1])]
        assert pair['ordered_role_ids']==[3537,4064]
        rows.append((r['signed_position'],object_sha(pair)))
    assert len(set(h for _,h in rows))==1
    return bank,rows,spec,source

if __name__=='__main__':
    bank,rows,spec,source=fixed()
    role=bank['roles'][4064]['proof']
    bound={'bank_sha256':spec['bank']['sha256'],'source_sha256':spec['source']['sha256']}
    start=perf_counter();events=Counter();runtime=Counter()
    def watch(module,attr):
        orig=getattr(module,attr)
        @wraps(orig)
        def call(*args,**kw):
            ts=perf_counter();events[attr]+=1;k=events[attr]
            if (k<=3 or (attr in ('top_raw','parent_raw','step') and (k%100)==0)):
                print('START',attr,k,round(ts-start,3),flush=True)
            ans=orig(*args,**kw)
            dt=perf_counter()-ts;runtime[attr]+=dt
            if attr=='paid_controls' and not ans.get('passes'):
                role=ans.get('failed_role');rejected=ans.get('literal',{}).get(role,{})
                print('DENIED',k,role,rejected.get('first_refusal'),flush=True)
            if attr=='top_raw' and k<=12:
                p=args[2]
                print('TOP',k,p['serial_order'],p['tape'][-2:],ans.get('stage'),ans.get('failed_cut'),flush=True)
            if k<=3 or dt>4:
                details=(ans.get('stage',ans.get('passes')) if isinstance(ans,dict) else None)
                print('END',attr,k,round(dt,2),details,flush=True)
            return ans
        setattr(module,attr,call)
    engine=faithful_replay.search;paid=sys.modules['paid_order']
    for m,items in [(engine,['parent_raw','top_raw','top_trials']),(sys.modules['readout'],['exact_table']),
                  (paid.ParentChoices,['step']), (matched_width,['compare_fork','paid_controls'])]:
        for name in items:watch(m,name)
    paid_fn=partial(matched_width.paid_controls,faithful_replay.NativeReplay(tuple(map(tuple,bank['base']))))
    print('FIXED',rows,object_sha(role),flush=True)
    faulthandler.dump_traceback_later(12,repeat=True)
    with exact_only(EarlierWords()):
        outcome,result=paid_search.older_parent(bank,role,bound,paid_fn)
    print('COMPLETE',bool(outcome),result['results'][0]['outcome'],events,runtime,perf_counter()-start,flush=True)
