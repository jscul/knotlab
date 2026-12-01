"""Compare random histories on the selected newest-positive starts; count departures from newest."""
from collections import Counter
import json
from record_audit import archive, OUT, HERE, SIGN_STARTS

def compare():
    pilot=archive(OUT/'pilot_dev.jsonl.gz')[0]
    result={'prefreeze_disjoint':[dict(start=r['start'], history=r['history'],deviation=r['deviation'],
        rounds=[s['round'] for s in r['rounds'] if s.get('two disjoint sign-bearing blocks')])
        for r in pilot if any(s.get('two disjoint sign-bearing blocks') for s in r['rounds'])]}
    for arm in ('W1','ROUTES'):
        counts={}
        for path in sorted((OUT/'run').glob(arm+'_*.gz')):
            for r in archive(path)[0]:
                diff=sum(t[0]-1!=t[1] for t in r['takes'])
                stages=[s for s in r['rounds'] if 'triples' in s]
                sign=any(s['sign pairs'] for s in stages)
                for name, take in [('all',True),('fifteen_newest_positive',r['start'] in SIGN_STARTS),
                                   ('seven_reached_in_departures',r['start'] in SIGN_STARTS[:7])]:
                    if not take: continue
                    c=counts.setdefault(name,Counter())
                    c['histories']+=1
                    c['sign']+=sign
                    c['round12_sign']+=any(s['sign pairs'] and s['round']==12 for s in stages)
                    c['two_disjoint']+=any(s['two disjoint sign-bearing blocks'] for s in stages)
                    c['at_least_two_choices_nonnewest']+=diff>=2
                    c['multiple_departures_with_sign']+=diff>=2 and sign
        result[arm]=counts
    (HERE/'selection_counts.json').write_text(json.dumps(result, indent=2)+'\n')

if __name__=='__main__':
    compare()
