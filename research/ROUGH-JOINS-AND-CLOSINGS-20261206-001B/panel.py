"""Generate the doubled-payer tapes and compare them with the fixed predecessor tapes."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from math import sqrt
from pathlib import Path
from random import Random
from statistics import mean, median
from time import perf_counter
import gzip
import json
import resource

from doubled import HERE, EARLIER, Growth, audit, paid_draw, all_slots, literal_slots, input_seed, control, verify_small_histories
from balls import Roster, step_panel

SIZES=(256,1024,4096,16384,65536)
FIELDS=('closed_fraction','share_six','mean','signed_from_six','mean_abs_from_six','rms_from_six','sd','share_at_least_10','share_at_least_12','share_at_least_16','maximum')


def bytes_for(value):
    return json.dumps(value,separators=(',',':'),allow_nan=False).encode('utf-8')


def read_gz(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def save_gz(path,data):
    payload=gzip.compress(bytes_for(data),compresslevel=6,mtime=0)
    pending=path.with_suffix(path.suffix+'.tmp')
    pending.write_bytes(payload)
    pending.replace(path)
    return {'file':path.name,'compressed_sha256':sha256(payload).hexdigest(),'bytes':len(payload)}


def measure_counts(hist,population):
    total=sum(hist.values())
    out={'closed':total,'population':population,'closed_fraction':total/population if population else None,
         'histogram':dict(sorted(hist.items()))}
    if not total:
        out.update({field:None for field in FIELDS if field!='closed_fraction'})
        return out
    mu=sum(d*n for d,n in hist.items())/total
    out.update({'share_six':hist[6]/total,'mean':mu,'signed_from_six':mu-6,
                'mean_abs_from_six':sum(abs(d-6)*n for d,n in hist.items())/total,
                'rms_from_six':sqrt(sum((d-6)**2*n for d,n in hist.items())/total),
                'sd':sqrt(sum((d-mu)**2*n for d,n in hist.items())/total),
                'maximum':max(hist)})
    for cutoff in (10,12,16):
        out[f'share_at_least_{cutoff}']=sum(v for d,v in hist.items() if d>=cutoff)/total
    return out


def degree_observations(rows):
    counts=Counter()
    holders=Counter()
    births={}
    panels={}
    for rank,t in enumerate(rows,1):
        for v in t:
            births.setdefault(v,rank)
            counts[v]+=1
        holders.update(combinations(t,2))
        if rank not in SIZES: continue
        boundary={v for p,n in holders.items() if n==1 for v in p}
        ages=Counter()
        closed=defaultdict(Counter)
        for v,born in births.items():
            cohorts=['all']
            if v<3: cohorts.append('seed')
            else:
                quarter=min(4,(4*(born-1))//rank+1)
                cohorts.append(f'birth_quarter_{quarter}')
                if born<=rank//16: cohorts.append('first_sixteenth')
                if born<=256: cohorts.append('first_256_knots')
            for key in cohorts:
                ages[key]+=1
                if v not in boundary: closed[key][counts[v]]+=1
        panels[rank]={'names':len(births),'selvage':len(boundary),
                      'cohorts':{k:measure_counts(closed[k],n) for k,n in sorted(ages.items())}}
    return panels


def replay_paid(rows,bits):
    """Decode every payer against preceding rows; no uniform-sampler indices are used."""
    holders=Counter()
    incident=Counter()
    singles=defaultdict(set)
    graph=defaultdict(set)
    fresh=0
    old=0
    first=[]
    for rank,t in enumerate(rows,1):
        pairs=list(combinations(t,2))
        held=[p for p in pairs if holders[p]]
        if rank>1:
            assert all(holders[p]==1 for p in held)
            new_names=[v for v in t if v not in incident]
            if new_names:
                assert new_names==[len(incident)] and len(held)==1
                payer,=held
                fresh+=1
            else:
                assert len(held)==2
                x,=set(held[0])&set(held[1]);a,b=sorted(set(t)-{x})
                assert singles[x]=={a,b} and incident[x]>=3 and incident[x]%2
                assert b not in graph[a] and graph[a]&graph[b]=={x}
                payer=held[int(bits[old])];old+=1
            if len(first)<16:
                first.append({'knot':t,'payer':payer})
        incident.update(t)
        for a,b in pairs:
            graph[a].add(b);graph[b].add(a)
            if holders[a,b]==1:
                singles[a].remove(b);singles[b].remove(a)
            else:
                singles[a].add(b);singles[b].add(a)
            holders[a,b]+=1
    assert old==len(bits) and old+fresh==len(rows)-1
    return {'age':len(rows),'fresh':fresh,'old':old,'first_16_paid_writes':first}


def produce(seed):
    g=Growth()
    rng=Random(input_seed(seed))
    bits=[]
    menus={}
    for size in SIZES:
        while len(g.knots)<size:
            t,p,index=paid_draw(g,rng)
            assert g.holders[p]==1
            if index is not None: bits.append(str(index))
            g.write(t)
        physical=audit(g.knots)
        expected=physical.pop('offered_knots')
        slots=literal_slots(g.knots)
        assert slots==all_slots(g)
        assert {t for _,t in slots}==expected==g.offered_knots()
        f,c=physical['fresh_offers'],physical['old_offers']
        assert len(slots)==f+2*c
        menus[size]={**physical,'paid_slots':len(slots),
                     'old_probability_on_this_menu_equal':c/(f+c),'old_probability_on_this_menu_doubled':2*c/(f+2*c)}
    bits=''.join(bits)
    proof=replay_paid(g.knots,bits)
    archive={'schema':'time-ordered-paid-ternary-knots-v1','seed_id':seed,'integer_seed_hex':f'{input_seed(seed):064x}',
             'knots_sha256':sha256(bytes_for(g.knots)).hexdigest(),'old_payer_bits':bits,'knots':g.knots}
    entry=save_gz(HERE/'samples'/f'seed_{seed:02d}.json.gz',archive)
    return g.knots,menus,proof,entry


def matched(seed):
    path=EARLIER/'samples'/f'seed_{seed:02d}.json.gz'
    previous=read_gz(path)
    assert previous['knots_sha256']==sha256(bytes_for(previous['knots'])).hexdigest()
    assert previous['seed_sha256']==f'{input_seed(seed):064x}'
    equal_rows=list(map(tuple,previous['knots']))
    rows,menus,proof,sample=produce(seed)
    common=next((i for i,(a,b) in enumerate(zip(equal_rows,rows)) if a!=b),len(rows))
    equal=degree_observations(equal_rows)
    doubled=degree_observations(rows)
    old_run=json.loads((EARLIER/'run.json').read_text())['panel'][seed]
    for entry in old_run['checks']:
        size=entry['knots']
        assert equal[size]['cohorts']['all']['histogram']=={int(d):n for d,n in entry['closed_degrees'].items()}
        assert equal[size]['selvage']==entry['selvage_pairs']
        assert doubled[size]['cohorts']['all']['histogram']==menus[size]['closed_degrees']
    new_steps={}
    for size in SIZES:
        if seed<4 or size<=16384:
            new_steps[size]=step_panel(Roster(rows[:size]),seed)
    steps=save_gz(HERE/'receipts'/f'step_{seed:02d}.json.gz',new_steps)
    return {'seed':seed,'common_initial_knots':common,'equal_sha256':previous['knots_sha256'],'doubled_rows':sample,
            'doubled_steps':steps,'doubled_paid_replay':proof,'doubled_menus':menus,
            'equal':equal,'doubled':doubled}


def aggregate(tapes):
    out={}
    for size in SIZES:
        result={}
        groups=tapes[0]['equal'][size]['cohorts']
        for g in groups:
            values={arm:[t[arm][size]['cohorts'][g] for t in tapes] for arm in ('equal','doubled')}
            pooled={}
            for arm,vv in values.items():
                merged=Counter()
                for v in vv: merged.update(v['histogram'])
                pooled[arm]=measure_counts(merged,sum(v['population'] for v in vv))
            paired={}
            for field in FIELDS:
                pairs=[(a[field],b[field]) for a,b in zip(values['equal'],values['doubled']) if a[field] is not None and b[field] is not None]
                if not pairs: continue
                deltas=[b-a for a,b in pairs]
                paired[field]={'tapes':len(pairs),'equal_mean_tape':mean(a for a,b in pairs),
                               'doubled_mean_tape':mean(b for a,b in pairs),'diff_mean':mean(deltas),
                               'diff_median':median(deltas),'diff_range':[min(deltas),max(deltas)],
                               'doubled_higher_equal_lower':[sum(d>0 for d in deltas),sum(d==0 for d in deltas),sum(d<0 for d in deltas)]}
            result[g]={'pooled':pooled,'matched_seeds':paired}
        out[size]=result
    return out


def main():
    start=perf_counter()
    for name in ('samples','receipts'): (HERE/name).mkdir(exist_ok=True)
    tapes=[]
    for seed in range(16):
        t=perf_counter()
        tape=matched(seed)
        tapes.append(tape)
        print(seed,round(perf_counter()-t,3),flush=True)
    (HERE/'samples'/'index.json').write_text(json.dumps([t['doubled_rows'] for t in tapes],indent=1)+'\n')
    save_gz(HERE/'receipts'/'degrees_and_menus.json.gz',tapes)
    data={'sizes':SIZES,'control':control(),'literal_small_key_checks':verify_small_histories(),
          'comparison':aggregate(tapes),'elapsed_seconds':round(perf_counter()-start,3),
          'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (HERE/'result.json').write_text(json.dumps(data,indent=1)+'\n')
    print('seconds',data['elapsed_seconds'],flush=True)


if __name__=='__main__': main()
