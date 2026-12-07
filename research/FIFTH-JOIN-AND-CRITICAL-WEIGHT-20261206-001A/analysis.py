"""Frozen discovery ranking, held-out grades and paired fine-grid comparisons."""
import csv
import gzip
import hashlib
import json
from math import comb, log, log2, ceil
from pathlib import Path
from statistics import median
import sys

TICKET='FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A'
ROOT=Path(__file__).resolve().parents[2]
FAMILY=TICKET+'-E001_fine_weights'
OUT=ROOT/'artifacts'/TICKET/FAMILY
sys.path.insert(0,str(ROOT/'experiments'/TICKET/FAMILY))
from job import WEIGHTS, PRIMARY, FINE, COMMON, LARGE, read_metrics, seed_for
COHORTS={'discovery':tuple(range(16)),'validation':tuple(range(16,32))}
ENDS=(250000,1000000,4000000,16000000)
RADII=tuple(2**j for j in range(1,24))
GROUPS=('seed','grown','deepest')


def interval(xs,order=None):
    data=sorted(x for x in xs if x is not None)
    n=len(data)
    if n==0:return {'n':0}
    out={'n':n,'median':median(data),'range':[data[0],data[-1]]}
    if n<8:return out
    if order is None:
        order=1
        while 1-2*sum(comb(n,j) for j in range(order+1))/2**n>=.95:order+=1
    out.update(ci=[data[order-1],data[-order]],order=order,
               coverage=1-2*sum(comb(n,j) for j in range(order))/2**n)
    return out


def load():
    data={}
    runs={}
    with (OUT/'run/results.jsonl').open()as source:
        for line in source:
            rec=json.loads(line)
            if rec['status']!='ok':raise ValueError(rec['case_id'])
            body=rec['result'];t=body['tape'];w=body['weight_thousandths']
            expect=COMMON if t<16 else LARGE
            assert (w,t) not in data and body['seed']==seed_for(t)
            rows=read_metrics(body)
            assert tuple(r['names'] for r in rows)==expect
            data[w,t]={r['names']:r for r in rows}
            runs[w,t]={'wall_seconds':rec['seconds'],'peak_rss_mib':rec['peak_rss_mb'],
                       'metric_seconds':sum(v['metric_seconds']for v in rows),
                       'growth_seconds':sum(v['growth_seconds']for v in rows)}
    assert len(data)==len(WEIGHTS)*32
    return data,runs


def size_slope(a,b):
    return log(b['seed_set']['eccentricity']/a['seed_set']['eccentricity'])/log(b['names']/a['names'])


def root_slopes(row):
    n=row['names']
    strata={'seed':[row['seed_set']],'grown':[row['root_curves'][str(i)]for i in row['grown_names']],
            'deepest':[row['root_curves'][str(row['deepest_name'])]]}
    out={}
    for group,curves in strata.items():
        out[group]={}
        for r in RADII:
            wave={'all':[],'mass':[],'strict':[]}
            for curve in curves:
                if 2*r>curve['eccentricity']:continue
                counts=curve['counts'];s=counts['0'];a=counts[str(r)];b=counts[str(2*r)]
                alpha=log2((b-s)/(a-s))
                wave['all'].append(alpha)
                if b*4<=n:
                    wave['mass'].append(alpha)
                    if 2*r<curve['clearance']:wave['strict'].append(alpha)
            if not wave['all']:break
            out[group][r]={k:median(v) if v else None for k,v in wave.items()}
    return out


def summarize(data):
    tables={}
    for c,ids in COHORTS.items():
        sizes=COMMON if c=='discovery' else LARGE
        tables[c]={}
        for w in WEIGHTS:
            by_size={}
            for i,n in enumerate(sizes):
                obs=[data[w,t][n]for t in ids]
                curves=[root_slopes(row)for row in obs]
                local={}
                for group in GROUPS:
                    local[group]={}
                    for r in RADII:
                        if not any(r in roots[group] for roots in curves):break
                        local[group][r]={k:interval([roots[group].get(r,{}).get(k) for roots in curves])
                                          for k in ('all','mass','strict')}
                scalars={}
                for row in obs:
                    L=row['selvage'];K=n-L; hist=row['closed_incident']
                    measures={'height':row['seed_set']['eccentricity'],'seed_clearance':row['seed_set']['clearance'],
                              'selvage':L,'selvage_fraction':L/n,'peak_selvage':row['peak_selvage'],
                              'first_peak_write':row['first_peak_write'],'peak_over_current':row['peak_selvage']/L,
                              'closed':K,'closed_mean':sum(int(k)*v for k,v in hist.items())/K,
                              'closed_four':hist.get('4',0)/K,'written_knots':row['knots']}
                    for key,v in measures.items():scalars.setdefault(key,[]).append(v)
                entry={'metrics':{k:interval(v)for k,v in scalars.items()},'local':local}
                if i>=2:
                    slopes=[size_slope(data[w,t][sizes[i-2]],data[w,t][n])for t in ids]
                    entry['slope']={'tapes':slopes,'summary':interval(slopes),
                                    'primary_family':interval(slopes,2),'fine_family':interval(slopes,1)}
                by_size[n]=entry
            overall=[size_slope(data[w,t][62500],data[w,t][4000000])for t in ids]
            tables[c][w]={'sizes':by_size,'free_discovery_or_replication':interval(overall)}
    return tables


def band(value,center):
    return value is not None and center/1.2<=value<=center*1.2


def grades(table,w,target_alpha):
    d=1/target_alpha
    schedule=[('discovery',n)for n in ENDS[:3]]+[('validation',4000000),('validation',16000000)]
    heights=[table[c][w]['sizes'][n]['slope']['summary'] for c,n in schedule]
    medians=[h['median'] for h in heights]
    error=max(abs(log(m/target_alpha)) for m in medians[:3]) if all(m>0 for m in medians[:3]) else None
    local={}
    for group in GROUPS:
        selected=[]
        for c,ns,rs in [('discovery',(1000000,4000000),(16,32)),('validation',(4000000,16000000),(32,64))]:
            for n in ns:
                for r in rs:
                    val=table[c][w]['sizes'][n]['local'][group].get(r,{}).get('strict',{'n':0})
                    selected.append(val)
        local[group]={'available':all(v['n']>=8 for v in selected),
                      'pass':all(v['n']>=8 and band(v['median'],d) for v in selected),'readings':selected}
    hp=all(band(x,target_alpha)for x in medians)
    v4=table['validation'][w]['sizes'][16000000]['slope']['summary']
    return {'weight':w,'alpha':target_alpha,'implied_power':d,'discovery_worst_log_error':error,'infinite_discovery_error':error is None,
            'discovery_height_pass':all(band(x,target_alpha)for x in medians[:3]),'height_pass':hp,
            'strong_height':all(all(band(x,target_alpha) for x in h['ci'])for h in heights),
            'protected_grown_and_height':hp and local['grown']['pass'],'protected_seed_and_height':hp and local['seed']['pass'],
            'height_readings':heights,'protected':local,'predicted_fourfold_height_ratio':4**target_alpha,
            'validation_fourfold_height_ratio':4**v4['median'],
            'validation_fourfold_ratio_ci':[4**x for x in v4['ci']]}


def rank(table,weights):
    models={}
    for key in ('two','four','free','free_distinct'):
        reports=[]
        for w in weights:
            f=table['discovery'][w]['free_discovery_or_replication']['median']
            if key in ('free','free_distinct'):
                if not .15<=f<=.85:continue
                if key=='free_distinct' and (band(f,.5)or band(f,.25)):continue
            target={'two':.5,'four':.25,'free':f,'free_distinct':f}[key]
            reports.append(grades(table,w,target))
        ordered=sorted(reports,key=lambda x:(x['discovery_worst_log_error'] if x['discovery_worst_log_error'] is not None else float('inf'),x['weight']))
        models[key]={'discovery_nominee':ordered[0]['weight'] if ordered else None,
                     'discovery_height_pass':[v['weight']for v in ordered if v['discovery_height_pass']],
                     'height_pass':[v['weight']for v in ordered if v['height_pass']],
                     'protected_grown_and_height':[v['weight']for v in ordered if v['protected_grown_and_height']],
                     'protected_seed_and_height':[v['weight']for v in ordered if v['protected_seed_and_height']],
                     'per_weight':{v['weight']:v for v in reports}}
    return models


def crossings(table,weights,family):
    outputs={}
    field='primary_family' if family=='primary' else 'fine_family'
    order=2 if family=='primary' else 1
    for c in COHORTS:
        by_end={}
        for n in (COMMON if c=='discovery' else LARGE)[2:]:
            lines=[];possible=[]
            for a,b in zip(weights,weights[1:]):
                x=table[c][a]['sizes'][n]['slope'];y=table[c][b]['sizes'][n]['slope']
                p=x['summary']['median'];q=y['summary']['median']
                d=[k-j for j,k in zip(x['tapes'],y['tapes'],strict=True)]
                lines.append({'low':a,'high':b,'change':q-p,'paired':interval(d),
                              'paired_family':interval(d,order),'crossing':('up' if p<.375<=q else 'down' if q<.375<=p else None)})
                ci=x[field]['ci'];cj=y[field]['ci']
                if not ((ci[1]<.375 and cj[1]<.375) or (ci[0]>.375 and cj[0]>.375)):possible.append([a,b])
            observed=[v for v in lines if v['crossing']]
            largest=sorted(lines,key=lambda v:(-v['change'],v['low']))
            highest=largest[0]
            passed=len(observed)==1 and observed[0]['crossing']=='up' and observed[0]==highest and highest['change']>.1 and highest['paired']['median']>0
            by_end[n]={'crossings':observed,'largest':largest[:3],'possible_cells':possible,'all':lines,
                       'candidate_cell':[highest['low'],highest['high']] if passed else None,
                       'positive_paired_interval':highest['paired']['ci'][0]>0 if passed else False}
        outputs[c]=by_end
    x=outputs['discovery'][4000000];y=outputs['validation'][16000000]
    go=x['candidate_cell'] is not None and x['candidate_cell']==y['candidate_cell']
    return {'finite_jump':go,'paired_intervals_exclude_zero':go and x['positive_paired_interval'] and y['positive_paired_interval'],
            'cell':x['candidate_cell'] if go else None,'by_cohort':outputs}


def grid_csv(table):
    with (OUT/'finite_grid.csv').open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow(['weight','cohort','names','median_H','alpha_factor4','alpha_ci_low','alpha_ci_high',
                                     'current_selvage','historical_peak_selvage','mean_incident_closed','closed_at_four',
                                     'grown_doubling_r32','eligible_tapes_r32','grown_doubling_r64','eligible_tapes_r64'])
        for w in WEIGHTS:
            for c in COHORTS:
                for n,v in table[c][w]['sizes'].items():
                    m=v['metrics'];sl=v.get('slope',{}).get('summary',{})
                    a=[w/1000,c,n,m['height']['median'],sl.get('median'),*sl.get('ci',[None,None])]
                    a.extend(m[k]['median']for k in ('selvage','peak_selvage','closed_mean','closed_four'))
                    for r in (32,64):
                        loc=v['local']['grown'].get(r,{}).get('strict',{'n':0})
                        a.extend((loc.get('median'),loc['n']))
                    wr.writerow(a)


def main():
    data,perf=load()
    table=summarize(data)
    result={'models':{},'crossings':{},'control_grades':{}}
    for family,weights in [('primary',PRIMARY),('fine',FINE)]:
        result['models'][family]=rank(table,weights)
        result['crossings'][family]=crossings(table,weights,family)
    for w in (1000,2000,8000):
        result['control_grades'][w]={str(d):grades(table,w,1/d) for d in (1,2,4)}
    result['performance']={'cases':len(perf),'checkpoints':sum(map(len,data.values())),
          **{k:{'sum':sum(v[k] for v in perf.values()),'max':max(v[k]for v in perf.values())}
             for k in next(iter(perf.values()))}}
    (OUT/'decisions.json').write_text(json.dumps(result,separators=(',',':'),allow_nan=False)+'\n')
    with (OUT/'measurements.json.gz').open('wb') as target:
        with gzip.GzipFile(filename='',fileobj=target,mode='wb',mtime=0,compresslevel=6) as zipped:
            zipped.write(json.dumps(table,separators=(',',':'),allow_nan=False).encode())
    grid_csv(table)
    print('completed',result['performance']['cases'],'cases;',result['performance']['checkpoints'],'snapshots')


if __name__=='__main__':main()
