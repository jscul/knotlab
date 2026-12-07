"""Aggregate by weight and finite stopping size, retaining the four separate histories."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean
import gzip
import json
import sys

from panel import HERE, ROOT


OUT=ROOT/'artifacts/ROUGH-CLOSING-WEIGHTS-20261206-001B/ROUGH-CLOSING-WEIGHTS-20261206-001B-E001_bond_balls'
PANEL=['bond','step','bond_outside_step','step_outside_bond']


def aggregate_roots(roots, ids, rad):
    return {k:[sum(roots[v][k][r] for v in ids)/len(ids) for r in range(rad+1)] for k in PANEL}


def read(case):
    file=OUT/'cases'/case['file']
    compressed=file.read_bytes()
    assert sha256(compressed).hexdigest()==case['sha256']
    v=json.loads(gzip.decompress(compressed))
    n=v['names']; d=v['exact_through_bond_radius']
    roots=v['root_profiles']
    assert len(roots)==n
    data=bytes.fromhex(v['pair_table_hex'])
    assert len(data)==n*(n-1)//2
    assert len(v['supports'])==sum(v['support_counts'].values())
    for r in range(d+1):
        assert int((sum(x['bond'][r] for x in roots)-n)//2)==sum(q<=r for q in data)
    total=len(data)
    full=v['all_supports_exhausted']
    differences={str(r):{
        'roots_with_bond_outside_step':sum(bool(x['bond_outside_step'][r]) for x in roots),
        'roots_with_step_outside_bond':sum(bool(x['step_outside_bond'][r]) for x in roots),
        'roots_with_step_ball_strictly_short_of_selvage':sum(x['distance_to_selvage']>r for x in roots),
        'root_pairs_bond_outside_step_directed':sum(x['bond_outside_step'][r] for x in roots),
        'root_pairs_step_outside_bond_directed':sum(x['step_outside_bond'][r] for x in roots),
    } for r in range(d+1)}
    return {
        'tape':v['tape'],'n':n,'knot_count':v['knots'],'radius':d,'capped':v['top_radius_timed_out'],
        'all':aggregate_roots(roots,range(n),d),'seed':aggregate_roots(roots,(0,1,2),d),
        'differences':differences,'pairs':total,'unbonded':data.count(255) if full else None,
        'beyond_measured':data.count(255) if not full else None,
        'distance_to_selvage_max':max(x['distance_to_selvage'] for x in roots),
        'max_finite_bond_distance':max(q for q in data if q!=255) if full else None,
        'support_counts':v['support_counts'],'checks':list(v['checks']),
    }


def main():
    index=json.loads((OUT/'index.json').read_text())
    by=defaultdict(list)
    for info in index['cases']:
        key=info['weight_hundredths'],info['names']
        by[key].append(read(info))
    summarized={}
    for (w,n),runs in sorted(by.items()):
        d=min(t['radius'] for t in runs)
        output={'tapes':len(runs),'common_exact_radius':d,'capped_tapes':[t['tape'] for t in runs if t['capped']]}
        for scope in ('all','seed'):
            output[scope]={}
            for metric in PANEL:
                output[scope][metric]=[
                    {'mean':round(mean(t[scope][metric][r] for t in runs),6),
                     'tape_min':round(min(t[scope][metric][r] for t in runs),6),
                     'tape_max':round(max(t[scope][metric][r] for t in runs),6)}
                    for r in range(d+1)]
        output['disagreement_by_radius']={str(r):{key:sum(t['differences'][str(r)][key] for t in runs)
                     for key in runs[0]['differences'][str(r)]} for r in range(d+1)}
        output['pair_count']=sum(t['pairs'] for t in runs)
        if all(t['unbonded'] is not None for t in runs):
            output['unbonded_pairs']=sum(t['unbonded'] for t in runs)
            output['unbonded_fraction']=str(Fraction(output['unbonded_pairs'],output['pair_count']))
            output['range_of_largest_finite_bond_distance']=[
                min(t['max_finite_bond_distance'] for t in runs),max(t['max_finite_bond_distance'] for t in runs)]
        output['tape_receipts']=runs
        summarized.setdefault(str(w),{})[str(n)]=output
    result={'coverage':{k:v for k,v in index.items() if k!='cases'},'weighted_roster_cells':summarized}
    (HERE/'summary.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
    # Short table retains every weight and primary window, with one common all-root weighting.
    out=['| Closing weight | 20 names, unbonded pairs | 64 names, bond / step at 5 | 256 names, bond / step at 2 | At 3 | At 4 |',
         '| ---: | ---: | ---: | ---: | ---: | ---: |']
    for w, sizes in summarized.items():
        a=sizes['20'];b=sizes['64']['all'];c=sizes['256']['all']
        def cell(stats,r):
            if r>=len(stats['bond']):
                return 'incomplete'
            return f"{stats['bond'][r]['mean']:.2f} / {stats['step'][r]['mean']:.2f}"
        out.append(f"| {int(w)/100:.2f} | {a['unbonded_pairs']}/{a['pair_count']} | {cell(b,5)} | {cell(c,2)} | {cell(c,3)} | {cell(c,4)} |")
    (HERE/'weight_table.md').write_text('\n'.join(out)+'\n')


if __name__=='__main__':
    main()
