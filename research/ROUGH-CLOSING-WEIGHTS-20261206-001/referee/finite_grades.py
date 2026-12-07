"""Recompute the preregistered height and interior step-ball decisions from tape-level counts."""

from collections import defaultdict
import gzip
from hashlib import sha256
import json
from math import isclose, log2
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[3]
OUT = next((ROOT / 'artifacts/ROUGH-CLOSING-WEIGHTS-20261206-001A').glob('*E001*'))
WEIGHTS = (100,200,*range(360,391,2),800)
GROUPS = ('seed_set','seed','grown','closed','selvage','deepest')


def main():
    path = OUT/'compact_tape_measurements.jsonl.gz'
    summaries = json.loads((OUT/'physical_summary.json').read_bytes())
    ball_archive = json.loads(gzip.decompress((OUT/'direct_balls.json.gz').read_bytes()))
    heights = {}
    rooted = defaultdict(dict)
    raw_count = 0
    million = defaultdict(list)
    with gzip.open(path,'rt') as f:
        for line in f:
            r = json.loads(line)
            w,t,n = r['weight'],r['tape'],r['N']
            raw_count += 1
            heights[w,t,n] = r['scalar']['eccentricity']
            if n == 1_000_000:
                million[w].append(r['scalar']['selvage'])
            if n not in (500_000,1_000_000):
                continue
            curves=r['curves']
            for g in GROUPS:
                population = ([curves['seed_set']] if g=='seed_set' else
                              [curves['roots'][str(k)] for k in curves['root_groups'][g]])
                per_radius = defaultdict(list)
                for record in population:
                    B = dict(record['ball_counts']); s = record['seed_size']
                    radius = 2
                    while 2*radius < record['minimum_steps_to_selvage'] and 2*radius <= record['eccentricity']:
                        if B[2*radius] <= n//4:
                            per_radius[radius].append(log2((B[2*radius]-s)/(B[radius]-s)))
                        radius *= 2
                for radius, values in per_radius.items():
                    rooted[w,n,g,radius][t]=median(values)
    assert len(heights)==raw_count==3040
    exponents={}; by_weight={}
    for w in WEIGHTS:
        z={}
        for n in (250000,1000000):
            alpha=[log2(heights[w,i,n]/heights[w,i,n//4])/2 for i in range(16)]
            exponents[w,n]=alpha
            o=sorted(alpha)
            z[n]={'median':median(o),'pointwise':[o[3],o[-4]],'simultaneous':[o[1],o[-2]]}
            issued=summaries['per_weight_and_size'][str(w)][str(n)]['size_slopes']['2']['eccentricity']
            assert all(isclose(a,b,abs_tol=1e-12) for a,b in zip(alpha,issued['tapes'],strict=True))
            for label,key in (('pointwise','summary'),('simultaneous','simultaneous')):
                assert all(isclose(a,b,abs_tol=1e-12) for a,b in zip(z[n][label],issued[key]['ci'],strict=True))
        by_weight[w]={'height_windows':z,'selvage_at_million':[min(million[w]),median(million[w]),max(million[w])],
                      'height_at_million':[min(heights[w,t,1000000] for t in range(16)),
                                           median(heights[w,t,1000000] for t in range(16)),
                                           max(heights[w,t,1000000] for t in range(16))], 'grades':{}}
        for dimension in (2,4):
            lo,hi=1/(1.2*dimension),1.2/dimension
            passes=all(lo<=d['median']<=hi for d in z.values())
            strong=all(lo<=min(d['pointwise'])<=max(d['pointwise'])<=hi for d in z.values())
            sources=summaries['model_grades'][str(w)][str(dimension)]
            assert passes==sources['height_candidate'] and strong==sources['height_supported']
            ball_pass={}
            for g in GROUPS:
                accepted=[]
                for radius in (1<<p for p in range(1,20)):
                    subs=[rooted.get((w,n,g,r),{}) for n in (500000,1000000) for r in (radius,2*radius)]
                    for j,values in enumerate(subs):
                        n=(500000,1000000)[j//2]; r=(radius,2*radius)[j%2]
                        old=ball_archive[str(w)][str(n)][g].get(str(r),{}).get('strict',{'n':0})
                        assert old['n']==len(values)
                        if values:
                            assert isclose(old['median'],median(values.values()),abs_tol=1e-11)
                    if all(len(vals)>=8 and dimension/1.2<=median(vals.values())<=1.2*dimension for vals in subs):
                        accepted.append({'first_radius':radius,'tapes_each':[len(v) for v in subs],
                                         'medians':[median(v.values()) for v in subs],
                                         'tapes_in_all_four_cells':len(set.intersection(*(set(v) for v in subs)))})
                assert [v['first_radius'] for v in accepted] == sources['direct_groups_and_lower_radii'][g]
                if accepted:
                    ball_pass[g]=accepted
            by_weight[w]['grades'][dimension]={'height_both_windows':passes,'strict_balls':ball_pass}
    crossings={}
    for n in (250000,1000000):
        cases=[]
        for low in range(360,390,2):
            a=exponents[low,n]; b=exponents[low+2,n]
            x,y=median(a),median(b)
            shift=sorted(z-u for u,z in zip(a,b,strict=True))
            cases.append({'low':low,'high':low+2,'median_slope_difference':y-x,'crossing':
                          'up' if x<.375<=y else 'down' if y<.375<=x else None,'paired_median':median(shift),
                          'pairs_positive':sum(v>0 for v in shift),'paired_pointwise':[shift[3],shift[-4]],
                          'paired_conservative':[shift[1],shift[-2]]})
        crossings[n]={'all_crossings':[c for c in cases if c['crossing']],
                      'largest_upward':sorted(cases,key=lambda c:-c['median_slope_difference'])[:3]}
    return {'input_sha256':sha256(path.read_bytes()).hexdigest(),'individual_histories':304,'independent_streams':16,
            'age_weight_tape_records':raw_count,'terminal_weights':by_weight,'fine_grid':crossings}


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
