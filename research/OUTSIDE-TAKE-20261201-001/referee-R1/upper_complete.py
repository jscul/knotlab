"""Check the top on every grouping of nine disjoint participating lower blocks."""
import argparse
import ctypes as ct
import gzip
import hashlib
import json
import random
import subprocess
import tempfile
from collections import Counter
from functools import lru_cache
from itertools import islice
from pathlib import Path
from time import perf_counter
from upper_controls import RawReader, laws_for_control
from upper_grown import bits,mask
from upper_sample import HERE, REJECT, all_partitions


def packing_families(pool):
    by_name={}
    for i,b in enumerate(pool):
        for x in bits(b):by_name[x]=by_name.get(x,0)|(1<<i)
    incidences=tuple(by_name.values()); neighbours=[sum(1<<j for j,c in enumerate(pool) if not b&c) for b in pool]
    steps=[[]]
    @lru_cache(None)
    def solve(live,k):
        if not k:return 0
        if live.bit_count()<k:return -1
        if k==1:
            out=[(i,0) for i in bits(live)]
        else:
            left=live;pivot=None
            for j in range(k):
                overlap=max((a&left for a in incidences),key=int.bit_count)
                if not overlap:return -1
                if not j:pivot=overlap
                left &= ~overlap
            out=[]
            if left:
                child=solve(live & ~pivot,k)
                if child>=0:out.append((-1,child))
            for i in bits(pivot):
                child=solve(live & neighbours[i],k-1)
                if child>=0:out.append((i,child))
        if not out:return -1
        steps.append(out);return len(steps)-1
    root=solve((1<<len(pool))-1,9);offset=[0];moves=[];dest=[]
    for row in steps:
        for v,q in row:moves.append(v);dest.append(q)
        offset.append(len(moves))
    return root,offset,moves,dest


def raw_bank(reader, pool, law_masks, limit):
    middle=[reader.block(tuple(bits(b))) for b in pool];order=list(range(len(pool)));out={}
    rng=random.Random(hashlib.sha256(repr(law_masks).encode()).digest());n=reader.names
    for _ in range(limit*3):
        rng.shuffle(order)
        assumptions=reader.selectors.copy()
        reader.solver.set_phases([i+1 if rng.randrange(2) else -(i+1) for i in range(n)])
        assert reader.solver.solve(assumptions=assumptions)
        actual=set(reader.solver.get_model())
        for i in order:
            lit=-middle[i]
            if lit in actual:
                assumptions.append(lit)
            elif reader.solver.solve(assumptions=assumptions+[lit]):
                assumptions.append(lit);actual=set(reader.solver.get_model())
        word=sum(1<<(i-1) for i in actual if 0<i<=n)
        assert all((word&k) not in (0,k) for k in law_masks)
        projected=sum(1<<i for i,b in enumerate(pool) if (word&b).bit_count()>=2)
        out.setdefault(projected,word)
        if len(out)>=limit:break
    return sorted(out.items(),key=lambda item:(item[0].bit_count(),item[0]))


def audit(lib,stage,pool,expected,args):
    reader=RawReader(stage); bank=raw_bank(reader,pool,[mask(k) for k in stage],args.bank);m=len(bank)
    root,offset,moves,dest=packing_families(pool); assert root>=0
    u64=ct.c_uint64; i32=ct.c_int; u8=ct.c_ubyte
    def array(kind,values):return (kind*len(values))(*values)
    flags=[(p>>i)&1 for i in range(len(pool)) for p,v in bank]
    first=[sum(((p>>i)&1)<<j for j,(p,v) in enumerate(bank[:64])) for i in range(len(pool))]
    filter_masks=[]
    for i in range(512):
        reject=REJECT[i if i.bit_count()<=4 else i^511]
        filter_masks.extend((reject>>(64*j))&((1<<64)-1) for j in range(5))
    keep=args.keep;saved=(i32*(9*keep))();numbers=(u64*4)();limit=args.prefix or expected+1
    lib.census(array(i32,offset),array(i32,dest),array(i32,moves),array(u8,flags),array(u64,first),array(u64,filter_masks),
               i32(root),i32(m),i32(keep),u64(limit),saved,numbers)
    total,simple,combined,rest=map(int,numbers)
    assert total==min(expected,limit) and simple+combined+rest==total
    exact=0; all_const=0; true=[]
    for j in range(min(rest,keep)):
        roster=tuple(tuple(bits(pool[saved[9*j+k]])) for k in range(9)); fix=all_partitions(reader,roster)
        exact+=1;all_const+=fix['constant_top_partitions'];
        if fix['unequal_only_partitions']:true.append({'roster':roster,'result':fix})
    reader.close()
    return dict(rosters=total,one_witness_for_all_280=simple,multiple_witnesses_cover_all_280=combined,
                rosters_needing_direct_check=rest,directly_checked=exact,direct_equal_top_groupings=all_const,
                unresolved_rosters=rest-exact,unequal_only_examples=true,raw_witnesses=[b for p,b in bank])


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--start',type=int);ap.add_argument('--round',type=int)
    ap.add_argument('--control',action='store_true');ap.add_argument('--limit',type=int);ap.add_argument('--prefix',type=int);ap.add_argument('--bank',type=int,default=128)
    ap.add_argument('--keep',type=int,default=2000);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    began=perf_counter(); pack=json.loads((HERE/'upper_packing.json').read_text())['by_stage']
    active={tuple(r['key']):r['rosters'] for r in pack if r['rosters'] and (a.start is None or r['key'][1]==a.start)
            and (a.round is None or r['key'][2]==a.round)}
    if a.limit:active=dict(islice(active.items(),a.limit))
    stages={};pools={};rows={}; totals=Counter();cache={}
    for name,source,out in [('stages.jsonl.gz','stage',stages),('first_layer_stages.jsonl.gz','hits',pools)]:
        for line in gzip.open(HERE/name,'rt'):
            r=json.loads(line);key=r['form'],r['start'],r['round']
            if key in active:out[key]=r[source]
    with tempfile.TemporaryDirectory(dir=HERE,prefix='upper_build_') as d:
        so=Path(d)/'upper.so';subprocess.run(['c++','-O3','-shared','-fPIC',str(HERE/'upper_complete.cpp'),'-o',str(so)],check=True)
        lib=ct.CDLL(str(so));lib.census.restype=None
        if a.control:
            controls={}
            for c in ('six','four','tie'):
                raw=laws_for_control(c);blocks=tuple(mask(range(i,i+3)) for i in range(0,27,3))
                item=audit(lib,raw,blocks,1,a)
                assert item['rosters_needing_direct_check']==1 and item['direct_equal_top_groupings']==270
                assert sum(len(x['result']['NAE_top']) for x in item['unequal_only_examples'])==10
                controls[c]=item
            a.output.write_text(json.dumps({'positive_controls':controls,'seconds':round(perf_counter()-began,3)},indent=2)+'\n')
            return
        for key,expected in active.items():
            stage=tuple(tuple(k) for k in stages[key]);pool=tuple(sorted({mask(b) for h in pools[key] for b in h['blocks']}))
            if (stage,pool) not in cache:cache[stage,pool]=audit(lib,stage,pool,expected,a)
            result=cache[stage,pool];rows[str(key)]=result
            for field in ('rosters','one_witness_for_all_280','multiple_witnesses_cover_all_280','rosters_needing_direct_check','directly_checked','direct_equal_top_groupings','unresolved_rosters'):
                totals[field]+=result[field]
            totals['unequal_only_examples']+=len(result['unequal_only_examples'])
    out={'groupings_per_roster':280,'counts':totals,'stage_occurrences':len(active),'distinct_stage_and_pool':len(cache),
         'bank_limit':a.bank,'direct_check_limit':a.keep,'counts_and_witnesses':rows,'seconds':round(perf_counter()-began,3)}
    a.output.write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':main()
