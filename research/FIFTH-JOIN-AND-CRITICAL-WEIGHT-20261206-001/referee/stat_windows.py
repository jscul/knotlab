"""Recompute the frozen per-tape selections, holdout comparisons and local gates."""

from itertools import pairwise
from hashlib import sha256
from math import comb, inf, isclose, log, log2
from statistics import median
import json

from weight_panel import ART,WEIGHTS,records,tape_seed


ENDS=(250000,1000000,4000000,16000000)
RADIUS=(('discovery',1000000,16),('discovery',1000000,32),('discovery',4000000,16),('discovery',4000000,32),
        ('validation',4000000,32),('validation',4000000,64),('validation',16000000,32),('validation',16000000,64))
IDS={'discovery':range(16),'validation':range(16,32)}


def close(a,b):
    return isclose(a,b,rel_tol=2e-13,abs_tol=2e-13)


def interval(values,rank=None):
    n=len(values)
    if not n:
        return None,[]
    order=sorted(values)
    if n<8:
        return median(order),[]
    if rank is None:
        ranks=[k for k in range(1,n//2+1) if 2*sum(comb(n,j) for j in range(k))<=.05*2**n]
        rank=max(ranks)
    return median(order),[order[rank-1],order[-rank]]


def ball(root,r,n):
    if root['eccentricity']<2*r or root['clearance']<=2*r:
        return None
    B=root['counts']
    last=B[str(2*r)]
    if 4*last>n:
        return None
    return log2((last-B['0'])/(B[str(r)]-B['0']))


def waves(data,weight,cohort,end,begin=None):
    start=begin or end//4
    return [log(data[weight,t,end]['seed_set']['eccentricity']/data[weight,t,start]['seed_set']['eccentricity'])/log(end/start)
            for t in IDS[cohort]]


def covers(x,power):
    return power/1.2<=x<=1.2*power


def check_window(reading,observed):
    m,b=interval(reading)
    assert len(reading)==observed['n']
    if m is not None:
        assert close(m,observed['median'])
    if b:
        assert all(close(x,y) for x,y in zip(b,observed['ci'],strict=True))


def check_model(data,archive,weight,name):
    free=median(waves(data,weight,'discovery',4000000,62500))
    if name.startswith('free') and not 0.15<=free<=0.85:
        return None
    if name=='free_distinct' and any(covers(free,alpha) for alpha in (.25,.5)):
        return None
    alpha={'one':1.0,'two':.5,'four':.25,'free':free,'free_distinct':free}[name]
    verdict=archive['per_weight'][str(weight)]
    assert close(alpha,verdict['alpha'])
    windows=[waves(data,weight,'discovery',e) for e in ENDS[:3]]
    windows.extend(waves(data,weight,'validation',e) for e in ENDS[2:])
    for values,observed in zip(windows,verdict['height_readings'],strict=True):
        check_window(values,observed)
    medians=list(map(median,windows))
    weak=all(covers(h,alpha) for h in medians)
    strong=all(covers(bound,alpha) for hits in windows for bound in interval(hits)[1])
    err=max(abs(log(m/alpha)) for m in medians[:3]) if min(medians[:3])>0 else inf
    assert (err==inf and verdict['infinite_discovery_error']) or close(err,verdict['discovery_worst_log_error'])
    assert all(covers(h,alpha) for h in medians[:3])==verdict['discovery_height_pass']
    assert (weak,strong)==(verdict['height_pass'],verdict['strong_height'])
    local={}
    for group in ('seed','grown','deepest'):
        eight=[]
        for i,(cohort,n,r) in enumerate(RADIUS):
            samples=[]
            for t in IDS[cohort]:
                row=data[weight,t,n]
                names=row['grown_names'] if group=='grown' else [row['deepest_name']]
                roots=[row['seed_set']] if group=='seed' else [row['root_curves'][str(v)] for v in names]
                a=[s for value in roots if (s:=ball(value,r,n)) is not None]
                if a:
                    samples.append(median(a))
            check_window(samples,verdict['protected'][group]['readings'][i])
            eight.append((len(samples),median(samples) if samples else None))
        passed=all(n>=8 and covers(value,1/alpha) for n,value in eight)
        assert passed==verdict['protected'][group]['pass']
        assert all(n>=8 for n,_ in eight)==verdict['protected'][group]['available']
        local[group]=passed
    assert close(verdict['predicted_fourfold_height_ratio'],4**alpha)
    assert (weak and local['grown'])==verdict['protected_grown_and_height']
    return {'weight':weight,'target_alpha':alpha,'medians_five':[round(x,6) for x in medians],
            'discovery':all(covers(h,alpha) for h in medians[:3]),'height':weak,'all_height_intervals':strong,
            'height_and_grown':weak and local['grown'],'height_and_seed':weak and local['seed'],'error':err}


def crossings(data,published,weights,k):
    ends={'discovery':(250000,500000,1000000,2000000,4000000),
          'validation':(250000,500000,1000000,2000000,4000000,8000000,16000000)}
    selected={}
    events=[]
    for cohort,sizes in ends.items():
        for size in sizes:
            rows=[]
            possible=[]
            rec=published['by_cohort'][cohort][str(size)]
            for (a,b),p in zip(pairwise(weights),rec['all'],strict=True):
                assert (a,b)==(p['low'],p['high'])
                wa,wb=waves(data,a,cohort,size),waves(data,b,cohort,size)
                la,lb=median(wa),median(wb)
                paired=[y-x for x,y in zip(wa,wb,strict=True)]
                check_window(paired,p['paired'])
                paired_family=interval(paired,k)[1]
                assert all(close(a0,b0) for a0,b0 in zip(paired_family,p['paired_family']['ci'],strict=True))
                ax,bx=interval(wa,k)[1],interval(wb,k)[1]
                if not (max(ax[1],bx[1])<.375 or min(ax[0],bx[0])>.375):
                    possible.append([a,b])
                label='down' if lb<.375<=la else 'up' if la<.375<=lb else None
                assert label==p['crossing'] and close(lb-la,p['change'])
                rows.append((lb-la,a,b,label,median(paired),interval(paired)[1][0]))
            assert rec['possible_cells']==possible
            ups=[r for r in rows if r[3]]
            best=max(rows,key=lambda r:(r[0],-r[1]))
            good=(len(ups)==1 and ups[0]==best and best[3]=='up' and best[0]>.10 and best[4]>0)
            chosen=[best[1],best[2]] if good else None
            assert chosen==rec['candidate_cell']
            selected[cohort,size]=chosen,good and best[5]>0
            events.append({'cohort':cohort,'end':size,'crossings':[[r[1],r[2],r[3]] for r in ups],
                           'largest_rise':[best[1],best[2],round(best[0],6)],'candidate':chosen})
    d,ds=selected['discovery',4000000]
    v,vs=selected['validation',16000000]
    passed=d is not None and d==v
    assert (passed,passed and ds and vs)==(published['finite_jump'],published['paired_intervals_exclude_zero'])
    return {'finite_jump':passed,'crossing_and_absolute_rise':events}


def main():
    decisions=json.loads((ART/'decisions.json').read_text())
    prediction=json.loads((ART/'discovery_prediction.json').read_text())
    data={}
    histories=set()
    first_sixteen={}
    sizes=tuple(62500*(2**j) for j in range(9))
    for e,rows in records():
        w,t=e['weight_thousandths'],e['tape']
        assert (w,t) not in histories
        histories.add((w,t))
        if t<16:
            first_sixteen[f'tape_{t:02d}_weight_{w}']=e['metrics_jsonl_sha256']
        assert tuple(row['names'] for row in rows)==(sizes[:7] if t<16 else sizes)
        peak,first=0,0
        for row in rows:
            n,L,K=row['names'],row['selvage'],row['knots']
            assert K==2*n-L-2 and row['pairs']==n+K-1
            assert row['peak_selvage']>=max(L,peak)
            if row['peak_selvage']==peak:
                assert row['first_peak_write']==first
            peak,first=row['peak_selvage'],row['first_peak_write']
            data[w,t,n]=row
    assert histories=={(w,t) for t in range(32) for w in WEIGHTS}
    assert len({tape_seed(t) for t in range(32)})==32
    forecast_binding=sha256(json.dumps(first_sixteen,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    assert prediction['discovery_cases']==len(first_sixteen)==384
    assert prediction['validation_payloads_decoded']==prediction['validation_records_skipped']==0
    assert forecast_binding==prediction['sha256_of_discovery_receipt_digest_map']
    answer={'distinct_seed_streams':32,'weighted_histories':len(histories),'n_checkpoints':len(data),
            'prevalidation_discovery_384_receipts_sha256':forecast_binding,'grids':{},'control_grades':{}}
    for grid,weights,k in [('primary',tuple(range(3740,3761,2)),2),('fine',tuple(range(3740,3761)),1)]:
        summary={}
        for model in ('two','four','free','free_distinct'):
            official=decisions['models'][grid][model]
            rows=[r for w in weights if (r:=check_model(data,official,w,model)) is not None]
            ordered=sorted(rows,key=lambda r:(r['error'],r['weight']))
            assert (ordered[0]['weight'] if ordered else None)==official['discovery_nominee']
            mapped={'discovery':'discovery_height_pass','height':'height_pass','height_and_grown':'protected_grown_and_height','height_and_seed':'protected_seed_and_height'}
            dispositions={key:[r['weight'] for r in ordered if r[key]] for key in mapped}
            for key,out in mapped.items():
                assert dispositions[key]==official[out]
            frozen=prediction[grid][model]
            assert dispositions['discovery']==frozen['all_discovery_height_pass']
            if ordered:
                old=frozen['nominee'];first=ordered[0]
                assert old['weight_thousandths']==first['weight'] and close(old['alpha'],first['target_alpha'])
                assert (old['worst_log_error'] is None and first['error']==inf) or close(old['worst_log_error'],first['error'])
                assert close(old['validation_fourfold_height_ratio_prediction'],4**first['target_alpha'])
            else:
                assert frozen['nominee'] is None
            summary[model]={**dispositions,'nominee':({key:v for key,v in ordered[0].items() if key!='error'} if ordered else None)}
        answer['grids'][grid]={'fitted_powers':summary,'threshold':crossings(data,decisions['crossings'][grid],weights,k)}
    for w in (1000,2000,8000):
        answer['control_grades'][w]={}
        for name,d in [('one',1),('two',2),('four',4)]:
            official={'per_weight':{str(w):decisions['control_grades'][str(w)][str(d)]}}
            g=check_model(data,official,w,name)
            answer['control_grades'][w][d]={key:v for key,v in g.items() if key!='error'}
    return answer


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
