"""Benchmark the first inherited ternary test, or an entire registered W replay."""
from time import perf_counter
from unittest.mock import patch
import argparse
import json
import sys

from profile_w import fixture,faithful_replay,wide_reading,matched_width
import fast_ternary

p=argparse.ArgumentParser();p.add_argument('n',type=int);p.add_argument('--full',action='store_true');opts=p.parse_args()
base,prop,context=fixture(opts.n);trace=[]
start=perf_counter()
def logged(stage,prior=()):
    r,m=fast_ternary.exact_gate(stage,prior);print('GATE',len(stage),{k:v for k,v in r.items() if k!='full_states_hex'},flush=True);return r,m
with patch.object(faithful_replay,'exact_gate',logged):
    if opts.full:
        with patch.object(sys.modules['readout'],'exact_table',wide_reading.exact_table):
            raw=faithful_replay.search.top_raw(opts.n,base,prop,context)
        print('RAW',raw['passes'],round(perf_counter()-start,4),flush=True)
        if raw['passes']:
            receipt=matched_width.paid_controls(faithful_replay.NativeReplay(base),opts.n,base,prop['tape'],prop['axes'],raw['signs'],raw['interventions'])
            print('PAID',receipt['passes'],receipt.get('stage'),receipt.get('failed_role'),receipt.get('decoded_comparisons'),round(perf_counter()-start,3),flush=True)
    else:
        s=base
        for move in prop['tape']:
            after=s+(faithful_replay.law(move),)
            if not move[2] and not (faithful_replay.companion(s,move) or faithful_replay.color_certificate(after)):
                r=logged(after);break
            s=after
