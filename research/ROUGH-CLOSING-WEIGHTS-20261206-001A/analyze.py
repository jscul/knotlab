"""Compute the frozen paired height slopes, protected intrinsic balls, crossover and exact median intervals."""

from collections import defaultdict
from itertools import accumulate
from math import comb, log, log2, ceil
from pathlib import Path
from statistics import median
from bisect import bisect_left
from time import perf_counter
import csv
import gzip
import json
import sys

TICKET='ROUGH-CLOSING-WEIGHTS-20261206-001A'
HOME=Path(__file__).resolve().parent
ROOT=HOME.parents[1]
FAMILY=TICKET+'-E001_closing_weights'
OUT=ROOT/'artifacts'/TICKET/FAMILY
sys.path.insert(0,str(ROOT/'experiments'/TICKET/FAMILY))
from job import SIZES, WEIGHTS, TAPE_COUNT, read_metrics, seed_for

FINE=tuple(range(360,391,2))
SIZES=tuple(SIZES)
RADII=tuple(2**i for i in range(1,20))
GROUPS=('seed_set','seed','grown','closed','selvage','deepest')


def interval(data,simultaneous=False):
    """Distribution-free order-statistic interval around the median, with actual coverage."""
    data=sorted(v for v in data if v is not None)
    n=len(data)
    if not n:return {'n':0}
    obj={'n':n,'median':median(data),'range':[data[0],data[-1]]}
    if n<8:return obj
    if simultaneous:
        assert n==16
        k=2
    else:
        k=1
        while 1-2*sum(comb(n,i) for i in range(k+1))/2**n>=.95:k+=1
    obj.update({'ci':[data[k-1],data[-k]],'order':k,
                'coverage':1-2*sum(comb(n,i) for i in range(k))/2**n})
    return obj


def scalar(row,weight,previous):
    n=row['names']
    f,c=row['fresh_offers'],row['old_offers']
    w=weight/100
    h=row['closed_incident']
    k=row['closed_names']
    assert sum(h.values())==k
    s=row['selvage_depth_shells']
    accum=list(accumulate(s))
    before=previous['knots'] if previous is not None else 1
    expected_before=previous['expected_old_sum'] if previous is not None else 0
    old_fraction=(row['expected_old_sum']-expected_before)/(row['knots']-before)
    return {'eccentricity':row['seed_union_radius'],'route_height':row['parent_route_max'],
            'selvage':f,'selvage_fraction':f/n,'closed_names':k,'closed_fraction':k/n,
            'closed_mean':sum(int(d)*m for d,m in h.items())/k if k else None,
            'closed_four':h.get('4',0)/k if k else None,'closed_six':h.get('6',0)/k if k else None,
            'old_offers':c,'fresh_offers':f,'old_offer_probability_at_attainment':w*c/(f+w*c),
            'interval_expected_selvage_drift':1-2*old_fraction,
            'realized_interval_selvage_drift':(f-(previous['fresh_offers'] if previous is not None else 3))/(row['knots']-before),
            'seed_to_selvage':row['seed_union_nearest_selvage'],'maximum_depth_to_selvage':len(s)-1,
            'median_depth_to_selvage':bisect_left(accum,ceil(n/2)),'written_knots':row['knots']}


def extract_curve(shells,depth,n):
    c=list(accumulate(shells));s=c[0];assert c[-1]==n
    vals={}
    for r in RADII:
        if 2*r>=len(c):break
        a,b=c[r],c[2*r]
        assert a>s
        vals[r]=(log2((b-s)/(a-s)),b<=n/4,2*r<depth)
    # Exact ordinary step-ball counts and radius quantiles remain usable when the limits cut off a fit.
    chosen=set(range(min(33,len(c)))) | {i for r in RADII for i in (r,3*r//2,2*r) if i<len(c)}
    chosen.add(len(c)-1)
    return vals,{'minimum_steps_to_selvage':depth,'eccentricity':len(c)-1,'seed_size':s,
                 'ball_counts':[[r,c[r]] for r in sorted(chosen)],
                 'radius_to_fraction':{str(q):bisect_left(c,ceil(n*q/100)) for q in (1,5,10,25,50,75,90,95,99,100)}}


def one_roster(row):
    n=row['names']
    union,uc=extract_curve(row['seed_union_shells'],row['seed_union_nearest_selvage'],n)
    raw={}
    measures={}
    for item in row['roots']:
        key=item['name']
        vec,detail=extract_curve(item['shells'],item['selvage_depth'],n)
        measures[key]=vec
        raw[key]=detail
    categories={'seed_set':[union],**{group:[measures[v] for v in ids] for group,ids in row['root_groups'].items()}}
    by_group={}
    for group,seq in categories.items():
        values={}
        for r in RADII:
            sample=[d[r] for d in seq if r in d]
            if not sample:break
            base=[alpha for alpha,mass,inside in sample if mass]
            entire=[alpha for alpha,mass,inside in sample if mass and inside]
            values[r]={'all':median(v[0] for v in sample),'mass':median(base) if base else None,
                       'strict':median(entire) if entire else None,'eligible_roots':len(entire)}
        by_group[group]=values
    return by_group,{'seed_set':uc,'root_groups':row['root_groups'],'roots':raw}


def band(d):
    return 1/(1.2*d),1.2/d


def near(d,alpha):
    lo,hi=band(d)
    return lo<=alpha<=hi


def slope(a,b,r):
    return log(b/a)/log(r) if a>0 and b>0 else None


def in_direct_band(stats,d):
    return stats['n']>=8 and d/1.2<=stats['median']<=1.2*d


def load():
    cases={}
    perf={}
    streams={}
    raw=OUT/'run'/'results.jsonl'
    with raw.open() as f:
        for line in f:
            record=json.loads(line)
            assert record['status']=='ok'
            body=record['result']
            wt=body['weight_hundredths'];t=body['tape'];key=wt,t
            assert key not in cases and seed_for(t)==body['seed']
            assert tuple(body['sizes'])==SIZES
            cases[key]={};prev=None
            timings={'native_growth_seconds':0,'native_measure_seconds':0}
            for row in read_metrics(body):
                size=row['names']
                summary=scalar(row,wt,prev)
                balls,curves=one_roster(row)
                item={'scalar':summary,'balls':balls}
                cases[key][size]=item
                streams[(wt,t,size)]={'weight':wt,'tape':t,'N':size,'write_hash':row['write_hash'],
                                      'scalar':summary,'closed_incident':row['closed_incident'],'curves':curves}
                prev=row
                timings['native_growth_seconds']+=row['seconds_growth']
                timings['native_measure_seconds']+=row['seconds_metrics']
            assert tuple(cases[key])==SIZES
            perf[key]={'wall_seconds':record['seconds'],'peak_rss_mib':record['peak_rss_mb'],**timings}
    assert len(cases)==len(WEIGHTS)*TAPE_COUNT
    return cases,streams,perf


def summarize(cases):
    rows={}
    for w in WEIGHTS:
        bysize={}
        for j,n in enumerate(SIZES):
            readings=[cases[w,i][n] for i in range(TAPE_COUNT)]
            fields=readings[0]['scalar'].keys()
            scalars={v:interval([q['scalar'][v] for q in readings]) for v in fields}
            rates={}
            for k in (1,2):
                if j<k:continue
                a=SIZES[j-k]
                z={}
                for v in ('eccentricity','route_height','selvage'):
                    data=[slope(cases[w,i][a]['scalar'][v],readings[i]['scalar'][v],n/a) for i in range(TAPE_COUNT)]
                    z[v]={'tapes':data,'summary':interval(data),'simultaneous':interval(data,True)}
                rates[str(k)]={'from':a,**z}
            balls={}
            for g in GROUPS:
                small={}
                for r in RADII:
                    available=[v['balls'][g].get(r,{}) for v in readings]
                    if not any(available):break
                    small[r]={mode:interval([v.get(mode) for v in available]) for mode in ('all','mass','strict')}
                    small[r]['strict_roots']=sum(v.get('eligible_roots',0) for v in available)
                balls[g]=small
            bysize[n]={'metrics':scalars,'size_slopes':rates,'doublings':balls}
        rows[w]=bysize
    return rows


def separations(rows):
    half,maximum=SIZES[-2:]
    middle=SIZES[-3]
    windows=(middle,maximum)
    classifications={}
    for w in WEIGHTS:
        grade={}
        for d in (2,4):
            slopes=[rows[w][n]['size_slopes']['2']['eccentricity']['summary'] for n in windows]
            weak=all(near(d,s['median']) for s in slopes)
            strong=all(all(near(d,a) for a in s['ci']) for s in slopes)
            groups={}
            for g in GROUPS:
                radii=[]
                for r in RADII:
                    values=[rows[w][n]['doublings'][g].get(z,{}).get('strict',{'n':0}) for n in (half,maximum) for z in (r,2*r)]
                    if all(in_direct_band(v,d) for v in values):radii.append(r)
                groups[g]=radii
            grade[d]={'height_candidate':weak,'height_supported':strong,'direct_groups_and_lower_radii':groups}
        classifications[w]=grade
    crossing={}
    for n in windows:
        data=[]
        for u,v in zip(FINE,FINE[1:]):
            a=rows[u][n]['size_slopes']['2']['eccentricity'];b=rows[v][n]['size_slopes']['2']['eccentricity']
            x=a['summary']['median'];y=b['summary']['median']
            paired=[k-j for j,k in zip(a['tapes'],b['tapes'])]
            data.append({'low':u,'high':v,'difference_of_medians':y-x,'paired_difference':interval(paired),
                         'crossing':('up' if x<.375<=y else 'down' if y<.375<=x else None)})
        crossing[n]={'all':data,'strongest_upward':sorted(data,key=lambda v:v['difference_of_medians'],reverse=True)[:3]}
    return classifications,crossing


def write_review_csv():
    summary=json.loads((OUT/'physical_summary.json').read_text())
    with gzip.open(OUT/'direct_balls.json.gz','rt',encoding='utf8') as source:
        balls=json.load(source)
    with (OUT/'weight_grid.csv').open('w',newline='') as target:
        writer=csv.writer(target)
        writer.writerow(('closing_weight','height_at_1M','alpha_62500_to_250000','alpha_250000_to_1M',
                         'late_alpha_ci_low','late_alpha_ci_high','selvage_at_1M','selvage_fraction',
                         'closed_names','mean_incident_among_closed','fraction_of_closed_with_four',
                         'grown_strict_doubling_16_to_32','eligible_tapes_16_to_32',
                         'grown_strict_doubling_32_to_64','eligible_tapes_32_to_64'))
        for w in sorted(summary['per_weight_and_size'],key=int):
            values=summary['per_weight_and_size'][w]
            final=values['1000000']['metrics']
            early_slope=values['250000']['size_slopes']['2']['eccentricity']['summary']
            late_slope=values['1000000']['size_slopes']['2']['eccentricity']['summary']
            row=[int(w)/100,final['eccentricity']['median'],early_slope['median'],late_slope['median'],
                 *late_slope['ci']]
            row.extend(final[field]['median'] for field in
                       ('selvage','selvage_fraction','closed_names','closed_mean','closed_four'))
            for r in ('16','32'):
                group=balls[w]['1000000']['grown'].get(r,{}).get('strict',{'n':0})
                row.extend((group.get('median'),group['n']))
            writer.writerow(row)


def main():
    start=perf_counter()
    cases,streams,perf=load()
    rows=summarize(cases)
    classes,cross=separations(rows)
    scalar_panel={str(w):{str(n):{'metrics':v['metrics'],'size_slopes':v['size_slopes']} for n,v in dist.items()} for w,dist in rows.items()}
    measure={'weights':WEIGHTS,'name_sizes':SIZES,'case_count':len(cases),'streams':TAPE_COUNT,
             'model_grades':classes,'crossing_by_window_end':cross,'per_weight_and_size':scalar_panel,
             'case_wall_seconds':interval([v['wall_seconds'] for v in perf.values()]),
             'sum_case_wall_seconds':sum(v['wall_seconds'] for v in perf.values()),
             'max_case_rss_mib':max(v['peak_rss_mib'] for v in perf.values())}
    (OUT/'physical_summary.json').write_text(json.dumps(measure,separators=(',',':'),allow_nan=False)+'\n')
    direct={w:{n:item['doublings'] for n,item in values.items()} for w,values in rows.items()}
    with gzip.open(OUT/'direct_balls.json.gz','wt',encoding='utf8',compresslevel=5) as f:
        json.dump(direct,f,separators=(',',':'),allow_nan=False)
    with gzip.open(OUT/'compact_tape_measurements.jsonl.gz','wt',encoding='utf8',compresslevel=5) as f:
        for k,v in sorted(streams.items()):f.write(json.dumps(v,separators=(',',':'),allow_nan=False)+'\n')
    write_review_csv()
    print('finished',len(cases),'tapes',len(streams),'checkpoints, seconds',round(perf_counter()-start,2))


if __name__=='__main__':main()
