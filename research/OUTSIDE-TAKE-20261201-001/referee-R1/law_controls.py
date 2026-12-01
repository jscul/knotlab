"""Small matched take, choice, ration and short-member controls, with exact finite-state reads."""
import argparse
from dataclasses import replace
from functools import lru_cache
from itertools import combinations
import json
import resource
import time

from law_replay import CENSUS, HERE, Setting, decode, meetings, step, write_json


@lru_cache(maxsize=8)
def masks(n):
    length = 1 << n
    full = (1 << length) - 1
    places = []
    for d in range(n):
        half = 1 << d
        period = 2 * half
        ones = ((1 << half) - 1) << half
        places.append((full // ((1 << period) - 1)) * ones)
    return full, places


def strict_read(stage, n_start, details=False):
    """Enumerate all binary assignments, roster blocks and disjoint triples on a small stage."""
    n = len(set().union(*map(set,stage)))
    assert n <= 19
    full, bits = masks(n)
    law_masks = []
    for knot in stage:
        some_one, every_one = 0, full
        for d in knot:
            some_one |= bits[d]
            every_one &= bits[d]
        law_masks.append(some_one & ~every_one)
    prefix = [full]
    for mask in law_masks:
        prefix.append(prefix[-1] & mask)
    allowed = prefix[-1]
    suffix = full
    deleted = [0]*len(stage)
    for j in reversed(range(len(stage))):
        deleted[j] = prefix[j] & suffix
        suffix &= law_masks[j]

    fibres = []
    for knot in stage:
        parts = [allowed]
        for d in knot:
            parts = [part & mask for part in parts for mask in (bits[d], ~bits[d]) if part & mask]
        fibres.append(parts)
    forbidden_pairs = {tuple(sorted(pair)) for knot in stage for pair in combinations(knot,2)}
    blocks = []
    for block in combinations(range(n),3):
        if not forbidden_pairs.isdisjoint(combinations(block,2)):
            continue
        a,b,c = [bits[x] for x in block]
        maj = (a & b) | (a & c) | (b & c)
        if any(not any(f & maj and f & ~maj for f in strata) for strata in fibres):
            continue
        blocks.append((sum(1 << x for x in block), block, full ^ maj))
    cases = []
    carrier_sets = set()
    strict = needed_birth = 0
    for ix, (a_set, a, a0) in enumerate(blocks):
        for iy in range(ix+1,len(blocks)):
            b_set,b,b0 = blocks[iy]
            if a_set & b_set:
                continue
            both_zero = allowed & a0 & b0
            equal_set = a_set | b_set
            for c_set,c,c0 in blocks[iy+1:]:
                if (equal_set & c_set) or (both_zero & c0):
                    continue
                # Simultaneous complementation preserves each law and swaps every reading.
                if not (both_zero & ~c0 and allowed & a0 & ~b0 & c0 and allowed & ~a0 & b0 & c0):
                    continue
                strict += 1
                z = a0 & b0 & c0
                needed = tuple(j for j,mask in enumerate(deleted) if mask & z)
                if any(j >= n_start for j in needed):
                    needed_birth += 1
                carrier_sets.add(needed)
                if details:
                    cases.append(dict(blocks=[a,b,c],needed=needed))
    result = dict(distinctions=n, allowed_states=allowed.bit_count(),strict_triples=strict,
                  with_birth_needed=needed_birth, distinct_needed_sets=len(carrier_sets))
    if details:
        result['readings'] = cases
    return result


def certified_step(raw, setting):
    stage = decode(raw)
    n_start = len(stage)
    metadata = [None]*n_start
    barred = set()
    original = [list(r) for r in stage]
    record = step(stage,metadata,barred,setting)
    return stage,n_start,original,record


def one_round(census):
    result = {}
    planned = {
        2030: dict(OLDEST=Setting('OLDEST',0)),
        2241: dict(OLDEST=Setting('OLDEST',0)),
        1119: dict(OLDEST=Setting('OLDEST',0))
    }
    for i, settings in planned.items():
        per_case = {}
        for name, base in settings.items():
            for variant, st in dict(
                    meeting=base, parent_offshoots=replace(base,take='Q'),
                    parent_at_all_births=replace(base,take='HELD'),
                    outside_offshoots_only=replace(base,take='MET-OFFSHOOT'),
                    no_extra_take=replace(base,take='NONE'),
                    new_choice=replace(base,choice='NEWEST'), by_count=replace(base,choice='BY-COUNT'),
                    fresh_at_every_birth=replace(base,floor=1),
                    short_wait=replace(base,treatment='CANCEL-WAIT'),
                    short_retire=replace(base,treatment='CANCEL-RETIRE'),
                    short_stall=replace(base,treatment='STALL'),
                    hold=replace(base,release='HOLD')).items():
                stage,n,original,r = certified_step(census[i], st)
                counts = strict_read(stage,n,details=variant in ('meeting','parent_at_all_births','parent_offshoots'))
                per_case[variant] = dict(short=r['short'],cancelled=r['cancelled'],births=r['births'], **counts)
            # Change just one outside distinction, retaining the other births and the fresh ration exactly.
            stage,n,_,r=certified_step(census[i],base)
            start_holders,_ = meetings(original)
            swaps = []
            for j,b in enumerate(r['births']):
                if b['take'] is None:
                    continue
                held_options = sorted({d for p in b['parents'] for d in original[p] if len(start_holders[d]) >= 2})
                for replacement in held_options:
                    altered = [list(k) for k in stage]
                    place = len(b['given'])
                    altered[n+j][place] = replacement
                    swaps.append(dict(birth_id=n+j, original_extra=b['take'], held_extra=replacement,
                                      **strict_read(altered,n)))
            per_case['change_one_extra_at_fixed_birth'] = swaps
        result[str(i)] = dict(start_knots=original, forms=per_case)
    return result


def rename_control(census):
    """Transpose two shared labels, leaving the order of all loose distinctions and parents fixed."""
    i = 2030
    stage = decode(census[i])
    pairs = {0:1,1:0}
    relabel = lambda row: [pairs.get(d,d) for d in row]
    changed = [relabel(row) for row in stage]
    n = len(stage)
    data = {}
    for key,initial in [('original',stage),('transposed',changed)]:
        grown = [list(row) for row in initial]
        r = step(grown,[None]*n,set(),Setting('BY-COUNT',0))
        data[key] = dict(start=initial, births=r['births'],**strict_read(grown,n,details=True))
    assert data['original']['with_birth_needed'] != data['transposed']['with_birth_needed']
    return dict(start=i,labels_exchanged=[0,1],outcomes=data)


def pilot(census):
    base = Setting('OLDEST',0)
    rows = []
    for i, st in ((2030,base),(2241,base),(2241,replace(base,take="NONE"))):
        stage,n,_,_=certified_step(census[i],st)
        t=time.monotonic()
        x=strict_read(stage,n,details=True)
        rows.append(dict(start=i,steps_seconds=round(time.monotonic()-t,4),**x))
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot',action='store_true')
    args=parser.parse_args()
    raw=json.loads(CENSUS.read_text())
    t=time.monotonic()
    if args.pilot:
        out=dict(cases=pilot(raw))
    else:
        out=dict(cases=one_round(raw),by_count_relabelling=rename_control(raw))
    out['elapsed_seconds']=round(time.monotonic()-t,4)
    out['maximum_resident_kib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    write_json(HERE / ('law_controls_pilot.json' if args.pilot else 'law_controls.json'),out)
    print('seconds',out['elapsed_seconds'],'maximum resident KiB',out['maximum_resident_kib'])
    if not args.pilot:
        for i,c in out['cases'].items():
            print(i,{k:[v['strict_triples'],v['with_birth_needed']] for k,v in c['forms'].items() if isinstance(v,dict)})
        print('renaming',[(k,v['strict_triples']) for k,v in out['by_count_relabelling']['outcomes'].items()])


if __name__=='__main__':
    main()
