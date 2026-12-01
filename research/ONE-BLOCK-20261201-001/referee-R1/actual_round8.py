"""Complete the first-sign-round participating-block search when its count fits the declared bound."""
import argparse
import json
import random
import resource
from functools import lru_cache
from time import perf_counter
from pathlib import Path

from actual_rosters import RosterTester, coverage_table, model_reader, participating_rosters, read_rosters
from actual_top import DATA, HERE, SEED, bits, complete_states, rows, source_rows, stage_key


def capped_count(pool, cap):
    by = {}
    for i, b in enumerate(pool):
        for v in b:
            by[v] = by.get(v,0) | (1 << i)
    incidence = tuple(by.values())
    clashes = [by[u] | by[v] | by[w] for u,v,w in pool]

    @lru_cache(maxsize=40000)
    def visit(live, need):
        if live.bit_count() < need:
            return 0
        if need == 1:
            return min(cap+1, live.bit_count())
        remaining = live
        pivot = 0
        for j in range(need):
            if not remaining:
                return 0
            group = max((p & remaining for p in incidence), key=int.bit_count)
            if not j:
                pivot = group
            remaining ^= group
        result = visit(live & ~pivot, need) if remaining else 0
        for i in bits(pivot):
            result += visit(live & ~clashes[i], need-1)
            if result > cap:
                return cap+1
        return result

    if len(by) < 27:
        return 0
    return visit((1 << len(pool))-1, 9)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--cap',type=int,default=200000)
    p.add_argument('--starts', nargs='*', type=int)
    args = p.parse_args()
    began = perf_counter()
    raw = {stage_key(r): r['stage'] for r in rows(DATA/'later_stages.jsonl.gz')}
    cover, full = coverage_table()
    native = model_reader()
    table = []
    for args.inventory in (None, HERE/'recount_wide.jsonl.gz'):
        for row, triple_listing in source_rows(args):
            k = stage_key(row)
            if k[0] != 'MN' or k[2] != 8 or not row['sign_pairs']:
                continue
            if args.starts and k[1] not in args.starts:
                continue
            pool = sorted({tuple(sorted(b)) for h in triple_listing for b in h})
            n = capped_count(pool, args.cap)
            detail = {'key': k, 'count_through_cap_plus_one': n}
            if n <= args.cap:
                rng = random.Random(SEED + 1009*k[1] + 13*k[2])
                states = complete_states(raw[k], 256, rng)
                check = RosterTester(raw[k], states, native, cover, full)
                counts = read_rosters(participating_rosters(pool, args.cap), check, args.cap)
                assert counts.get('rosters',0) == n
                assert not counts.get('reached_roster_limit_before_exhaustion')
                detail.update({'counts':counts, 'initial_states':list(map(hex,states)), 'additional_states':list(map(hex,check.extra)), 'unequal_only_groupings':check.found})
                check.close()
            table.append(detail)
    out = {'cap': args.cap, 'rows': table, 'seconds':round(perf_counter()-began,3), 'peak_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    args.out.write_text(json.dumps(out,separators=(',',':'))+'\n')
    print([(r['key'],r['count_through_cap_plus_one']) for r in table],out['seconds'])


if __name__ == '__main__':
    main()
