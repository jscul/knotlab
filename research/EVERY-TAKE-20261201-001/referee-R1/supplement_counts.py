"""Summarize the bounded reads outside the recorded schedule and original time limit."""
import argparse
from collections import Counter
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def get(path):
    return json.loads((HERE/path).read_text())


def counts(rows):
    statuses=Counter()
    totals=Counter()
    hist=Counter()
    for r in rows:
        refs=r.get('refs',[None])
        statuses[r['status']]+=len(refs)
        if r['status']!='read': continue
        maximum=r.get('max_through_sign', r.get('most_through_sign',0))
        hist[maximum]+=len(refs)
        totals['stages_with_triples']+=len(refs)*bool(r['triples'])
        totals['stages_with_a_sign']+=len(refs)*bool(r['sign_pairs'])
        totals['stages_with_disjoint_sign_bearing_blocks']+=len(refs)*bool(r.get('disjoint',r.get('disjoint_sign_pairs',False)))
        totals['stages_with_four_through_a_sign']+=len(refs)*(maximum>=4)
        totals['stages_with_free_reading_binding']+=len(refs)*bool(r['binding'])
    return dict(statuses=statuses,events=totals,most_through_a_sign=hist)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    sources={}
    for name,pop in [('timeout',52),('predecessor',157)]:
        field='results' if name=='timeout' else 'stages'
        rows=get(name+'_pilot.json')[field]+get(name+'_counts.json')[field]
        ids=[(r['start'],r['history']) for r in rows] if name=='timeout' else [tuple(x) for r in rows for x in r['refs']]
        assert len(set(ids))==len(ids)
        sources[name]=dict(eligible=pop,attempted=len(ids),not_started=pop-len(ids),**counts(rows))
    sources['terminal']=get('early_cross_counts.json')['occurrences']
    sources['originally_untouched_starts']=get('omitted_summary.json')['departures']
    a.out.write_text(json.dumps(sources,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in sources.items() if k in ('timeout','predecessor')}))

if __name__=='__main__':
    main()
