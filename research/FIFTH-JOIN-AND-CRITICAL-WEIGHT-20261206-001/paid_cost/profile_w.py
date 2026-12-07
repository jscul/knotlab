"""Phase-isolate the unchanged registered W readout. No new tapes are selected."""
from contextlib import contextmanager
from functools import wraps
from pathlib import Path
from time import process_time,perf_counter
from unittest.mock import patch
import argparse
import faulthandler
import os
import signal
import sys

ROOT=Path(__file__).resolve().parents[3]
STUDY='FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001D'
DOC=ROOT/'experiments'/STUDY/(STUDY+'-E001_fifth_level')
sys.path.insert(0,str(DOC))
from fifth_growth import OUT as TAPE
from fifth_port import transfer
from fifth_source import OLD_W
from fourth_archive import faithful_replay,read,wide_reading,matched_width,paid_search

def fixture(n):
    source=read(TAPE)['checkpoints'][str(n)]
    prior=read(OLD_W);signed=prior['conditional_route_row']
    x=signed['shared']
    return tuple(map(tuple,source['base'])),transfer(prior['verified']['proposal'],n),(x,dict(signed['signed']['nominated_original_pins'])[x])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--n',type=int,default=640);p.add_argument('--phase',choices=('table','raw','full'),default='full');args=p.parse_args()
    base,prop,context=fixture(args.n)
    clock=perf_counter()
    def logged(fn):
        @wraps(fn)
        def run(*a,**k):
            begin=perf_counter();print('BEGIN',fn.__module__,fn.__name__,round(begin-clock,3),flush=True)
            result=fn(*a,**k)
            print('END',fn.__module__,fn.__name__,round(perf_counter()-begin,3),result.get('stage',result.get('status',result.get('passes',''))) if isinstance(result,dict) else '',flush=True)
            return result
        return run
    proj=sys.modules['measured_projection']
    for m,n in [(proj,'elimination'),(wide_reading,'elimination'),(wide_reading,'project'),(wide_reading,'exact_table'),(faithful_replay,'exact_gate'),(matched_width,'verified_cuts')]:
        setattr(m,n,logged(getattr(m,n)))
    faulthandler.dump_traceback_later(12,repeat=True)
    moves=prop['tape']
    if args.phase=='table':
        after=base+faithful_replay.menus.laws(moves)
        print('width',len(prop['axes']),flush=True)
        reply=wide_reading.exact_table(after[:-1],after,prop['axes'],prop['losses'])
        print('TABLE',reply['passes'],reply.get('stage'),flush=True)
    else:
        with patch.object(sys.modules['readout'],'exact_table',wide_reading.exact_table):
            raw=faithful_replay.search.top_raw(args.n,base,prop,context)
        print('RAW',raw['passes'],raw.get('stage'),flush=True)
        if args.phase=='full' and raw['passes']:
            out=matched_width.paid_controls(faithful_replay.NativeReplay(base),args.n,base,moves,prop['axes'],raw['signs'],raw['interventions'])
            print('PAID',out['passes'],out.get('stage'),out.get('decoded_comparisons'),flush=True)
