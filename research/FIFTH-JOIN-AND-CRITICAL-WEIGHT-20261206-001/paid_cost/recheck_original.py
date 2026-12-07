"""Verify the largest stored fast cover with the unmodified original ternary reader."""
from time import perf_counter
import argparse
import gzip
import json

from profile_w import fixture,faithful_replay
from fast_ternary import HERE


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('n',type=int,choices=(640,1280));opts=ap.parse_args()
    n=opts.n;data=json.loads(gzip.decompress((HERE/f'W{n}_full_replay.json.gz').read_bytes()))
    base,prop,_=fixture(n)
    w=data['real_width21_read'];trace=w['paid']['literal']['intact']['trace']
    take=max((i,r['whole_stage']) for i,r in enumerate(trace,1) if 'full_states_hex' in r['whole_stage'])
    age,cover=take;stage=base+faithful_replay.menus.laws(prop['tape'][:age])
    states=[int(x,16) for x in cover['full_states_hex']]
    start=perf_counter()
    checked,used=faithful_replay.exact_gate(stage,states)
    assert checked['passes'] and checked['literal_sat_queries']==0
    assert len(used)==len(states)
    out=dict(names=n,upper_age=age,physical_laws=len(stage),full_models=len(states),
             all_triples=cover['total_ternary_projections'],old_reader=checked,
             seconds=round(perf_counter()-start,6))
    (HERE/f'W{n}_original_recheck.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out,flush=True)
