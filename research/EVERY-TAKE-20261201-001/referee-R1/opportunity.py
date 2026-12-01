"""Count stages eligible for a sign-free family of four, compare matched starts, and rescore predictions."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from record_audit import OUT, STARTS, SIGN_STARTS, events, archive

HERE = Path(__file__).resolve().parent

def audit(limit):
    hits, rounds, fund, prior_hits = {}, {}, {}, {}
    pairs = {}
    archive_stats = {}
    for arm in ('W1','ROUTES','DEV'):
        rows = [r for path in sorted((OUT/'run').glob(f'{arm}_*.gz')) for r in archive(path, limit)[0]]
        appearances = []
        sets=defaultdict(set)
        funded=set()
        omitted = Counter()
        gates=Counter()
        rest = Counter()
        pilot_file={'W1':'pilot_W1','ROUTES':'pilot_R','DEV':'pilot_dev'}[arm]
        pilot_records=archive(OUT/(pilot_file+'.jsonl.gz'))[0]
        pilot_keys={(r['start'],r['history']) for r in pilot_records}
        for r in rows:
            i=r['start']
            if 'rounds' not in r:
                continue
            for s in r['rounds']:
                if 'triples' in s:
                    count = s['pairs sharing two blocks']
                    if count>=2 and s['distinctions']>=24:
                        appearances.append((s['stage hash'],arm,i,r['history'],s['round'],count,s['sign pairs']))
                    if count: gates['two_shared_any']+=1
                    if count>=2: gates['two_shared_twice']+=1
                    if s['two disjoint sign-bearing blocks']: gates['two_disjoint']+=1
                    if s.get('most compatible',0)>=3: gates['sign_and_third']+=1
                    if s.get('most compatible',0)>=3 and s['two disjoint sign-bearing blocks']: gates['two_disjoint_and_third']+=1
                    if s['sign pairs'] and s['distinctions']>=27: gates['sign_and_27']+=1
                    if s['sign pairs'] and s['triples']>=4: gates['sign_and_four_triples']+=1
            sample=[s for s in r['rounds'] if 'triples' in s]
            funded_here=r['rounds'][0]['knots']>STARTS[i][0]
            if funded_here:
                funded.add(i)
            found=set().union(*(events(s) for s in sample))
            for k in found:
                sets[k].add(i)
            if any(s['round']==12 and s['sign pairs'] for s in sample):
                sets['round12sign'].add(i)
            if not sample:
                omitted['growths_without_any_read']+=1
                omitted['funded_growths_without_any_read']+=funded_here
            if (i,r['history']) not in pilot_keys and (arm!='DEV' or r['deviation'] is not None):
                rest['completed']+=1; rest['with_read']+=bool(sample); rest.update(found)
        hits[arm]=sets; fund[arm]=funded
        pairs[arm]=appearances
        prior_hits[arm]=dict(rest)
        archive_stats[arm]=dict(gates|omitted)
    comp={}
    for e in ('birth_needed','sign','two_blocks'):
        a,b=hits['W1'][e],hits['ROUTES'][e]
        comp[e]=dict(both=len(a&b),w1_only=len(a-b),routes_only=len(b-a), neither_funded=len((fund['W1']&fund['ROUTES'])-(a|b)))
    return dict(matched_starts=comp,after_removing_reused_pilots_and_newest_controls=prior_hits,
                necessary_stage_counts=archive_stats, possible_sign_free_four={a:len(rows) for a,rows in pairs.items()},
                possible_sign_free_four_distinct=len({r[0] for rows in pairs.values() for r in rows}),
                sign_free_four_candidates=[r for rows in pairs.values() for r in rows])

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--limit-per-file',type=int); ap.add_argument('--save',action='store_true')
    args=ap.parse_args(); result=audit(args.limit_per_file)
    if args.save: (HERE/'opportunities.json').write_text(json.dumps(result,indent=1)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='sign_free_four_candidates'}))
