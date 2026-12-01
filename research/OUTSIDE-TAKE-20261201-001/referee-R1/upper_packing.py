"""Count nine disjoint participating blocks by branching on a repeatedly used distinction."""
import argparse
import gzip
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path
from time import perf_counter
from upper_grown import bits, mask

HERE=Path(__file__).resolve().parent


def nine_packings(pool):
    by_name={}
    for i,b in enumerate(pool):
        for x in bits(b):
            by_name[x]=by_name.get(x,0) | (1<<i)
    neighbours=[sum(1<<j for j,c in enumerate(pool) if not b&c) for b in pool]
    incidences=tuple(by_name.values())
    @lru_cache(None)
    def count(live,k):
        if k==0:return 1
        size=live.bit_count()
        if size<k:return 0
        if k==1:return size
        # Each class of blocks sharing a raw distinction contributes at most
        # one to a packing. Greedily covering all live blocks in <k classes
        # is therefore a certificate that the branch is empty.
        left=live;pivot=0
        for j in range(k):
            relevant=max((a&left for a in incidences),key=int.bit_count)
            if not relevant:return 0
            if not j:pivot=relevant
            left &= ~relevant
        ways=count(live & ~pivot,k) if left else 0
        if not left:
            # Exactly k cover classes are in use, so one member of the first
            # class is mandatory. Any packing using k blocks must use it.
            ways=0
        for i in bits(pivot):
            ways+=count(live & neighbours[i],k-1)
        return ways
    n=count((1<<len(pool))-1,9)
    return n,count.cache_info().currsize


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--limit',type=int);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--start',type=int);p.add_argument('--round',type=int)
    a=p.parse_args();began=perf_counter();cache={};rows=[];totals=Counter()
    for line in gzip.open(HERE/'first_layer_stages.jsonl.gz','rt'):
        r=json.loads(line)
        if a.start is not None and r['start']!=a.start:continue
        if a.round is not None and r['round']!=a.round:continue
        pool=tuple(sorted({mask(b) for h in r['hits'] for b in h['blocks']})); names=0
        for b in pool:names |= b
        if names.bit_count()<27:continue
        if pool not in cache:cache[pool]=nine_packings(pool)
        n,states=cache[pool];rows.append({'key':(r['form'],r['start'],r['round']),'rosters':n,'subproblems':states});totals['packings']+=n;totals['packable_stages']+=bool(n)
        if a.limit and len(rows)>=a.limit:break
    out={'counts':totals,'stage_occurrences_considered':len(rows),'distinct_pools':len(cache),'by_stage':rows,'seconds':round(perf_counter()-began,3)}
    a.output.write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':main()
