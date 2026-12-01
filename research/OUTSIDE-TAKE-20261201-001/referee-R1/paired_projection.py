"""Contrast rations on paired starts, and audit strict readings on faithful growth histories."""
import argparse
from collections import Counter,defaultdict
import gzip
import json
from pathlib import Path
from projection_audit import missing_words

HERE=Path(__file__).resolve().parent


def records(path):
    with gzip.open(path,'rt') as stream:
        for line in stream:
            yield json.loads(line)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot',action='store_true')
    a=p.parse_args()
    allowed={r['start'] for r in records(HERE/'stages_pilot.jsonl.gz')} if a.pilot else None
    bad={(f,i,t):set(js) for f,i,t,js in json.loads((HERE/'projection_counts.json').read_text())
         ['stages with incomplete projections by form start round law indices']}
    evidence={}
    supports={}
    for r in records(HERE/'first_layer_stages.jsonl.gz'):
        if allowed is not None and r['start'] not in allowed:continue
        key=(r['form'],r['start'],r['round'])
        supports[key]={tuple(h['needed']) for h in r['hits'] if h['alone'] and any(j>=r['n_start'] for j in h['needed'])}
        evidence[key]=bool(supports[key])
    pairs=defaultdict(dict)
    founders={}
    status={}
    totals=defaultdict(Counter)
    sets=defaultdict(lambda:defaultdict(set))
    for r in records(HERE/'stages.jsonl.gz'):
        i,t,f=r['start'],r['round'],r['form']
        if allowed is not None and i not in allowed:continue
        key=f,i,t
        n=r['n_start']
        if i not in founders:
            founders[i]=set(missing_words(r['stage'][:n]))
        if t==1:
            status[f,i]=bool(founders[i])
        failed=bad.get(key,set())
        status[f,i] |= bool(failed)
        ctr=totals[f]
        events={'funded': t==1 and len(r['stage'])>n,'founder fails':t==1 and bool(founders[i]),
                'incomplete stage projection':bool(failed),'earlier or current failed projection':status[f,i],
                'failure beyond founder laws':any(j>=n for j in failed),
                'a positive reading without a zero-fresh law':any(
                    all(not r['births'][j] or r['births'][j][2] for j in ids) for ids in supports[key]),
                'positive':evidence[key], 'positive at a stage containing a failed law': evidence[key] and bool(failed),
                'positive with a fully faithful history':evidence[key] and not status[f,i]}
        for event,occurs in events.items():
            if occurs:
                sets[f][event].add(i)
                ctr[event]+=1
        pairs[f,i][t]=(r['stage'],evidence[key],any(b and b[2]==0 for b in r['births']))
    paired={}
    for f,g in [('MN','N1'),('MO','M1')]:
        aggregates=Counter()
        for i in sorted(sets[f]['funded'] & sets[g]['funded']):
            x=pairs[f,i]; y=pairs[g,i]
            pos=lambda d:any(val[1] for val in d.values())
            hx,hy=pos(x),pos(y)
            key=('both' if hx and hy else 'floor only' if hx else 'one fresh only' if hy else 'neither')
            aggregates[key]+=1
            divergent=next((t for t in range(1,max(len(x),len(y))+1)
                            if t not in x or t not in y or x[t][0]!=y[t][0]),None)
            if divergent is None:
                assert hx==hy
                aggregates['identical histories']+=1
            else:
                assert x[divergent][2]
                aggregates['different histories']+=1
            if key=='one fresh only':
                aggregates['one fresh only and all its hits after the other law stopped']+=not any(
                    y[t][1] for t in x.keys() & y.keys())
            if key=='floor only':
                aggregates['floor only and at least one positive reading without a zero-fresh law']+=i in sets[f]['a positive reading without a zero-fresh law']
                aggregates['floor only and all its hits after the other law stopped']+=not any(
                    x[t][1] for t in x.keys() & y.keys())
        paired[f+' vs '+g]=aggregates
    result={'paired funded starts':paired,'by form':{f:{'stage counts':totals[f],
        'start counts':{k:len(s) for k,s in tags.items()},
        'starts losing all positives under a faithful-history requirement':sorted(
            tags['positive']-tags['positive with a fully faithful history'])} for f,tags in sets.items()}}
    if a.pilot:print(paired)
    else:(HERE/'paired_projection_counts.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    main()
