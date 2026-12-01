"""Join exact reads to archived counts and to the independently replayed stages."""
import argparse
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent


def stage_key(row):
    return row['form'], row['start'], row['round']


def roster_key(blocks):
    return tuple(sorted(tuple(sorted(b)) for b in blocks))

def saved_order(h):
    """The archive keeps the lexicographically first tuple of three block masks."""
    return tuple(sorted(sum(1 << x for x in b) for b in h['blocks']))


def overlap_counts(hits):
    """Check signs independently from total shared distinctions and common blocks."""
    blocks={}
    summaries=[]
    for h in hits:
        identities=0
        raw=0
        for b in h['blocks']:
            b=tuple(b)
            number=blocks.setdefault(b,len(blocks))
            identities |= 1 << number
            raw |= sum(1 << x for x in b)
        summaries.append((identities,raw))
    profile=Counter()
    sign_ids=0
    for (ids_a,raw_a),(ids_b,raw_b) in combinations(summaries,2):
        common=ids_a & ids_b
        if common.bit_count()==1:
            extra=(raw_a & raw_b).bit_count()-3
            profile[extra]+=1
            if not extra:
                sign_ids |= common
    sign_blocks=sorted(list(k) for k,i in blocks.items() if (sign_ids >> i) & 1)
    return profile,sign_blocks


def load_rows(path):
    with gzip.open(path,'rt') as stream:
        for line in stream:
            yield json.loads(line)


def archive_rows():
    rows = {}
    for path in sorted((HERE.parent/'out/run').glob('*_*.jsonl')):
        form = path.stem.split('_')[0]
        with path.open() as stream:
            for line in stream:
                record = json.loads(line)
                for row in record['rounds']:
                    key = (form,record['start'],row['round'])
                    assert key not in rows
                    rows[key] = row
    return rows


class Tally:
    def __init__(self):
        self.count = Counter()
        self.starts = defaultdict(set)
        self.first = {}
        self.whole = []
        self.signs = []
        self.stages_lacking_sufficient_birth = []
        self.common = Counter()

    def event(self,event,r,value=True):
        if value:
            self.count[event] += value
            self.starts[event].add(r['start'])

    def read(self,r,s,groups,profile):
        hits = r['hits']
        t = len(hits)
        n = len({x for k in s['stage'] for x in k})
        m = len(s['stage'])
        self.event('stage',r)
        self.event('funded first round',r,r['round']==1 and m>r['n_start'])
        self.count['maximum distinctions'] = max(self.count['maximum distinctions'],n)
        self.count['maximum strict triples in one stage'] = max(self.count['maximum strict triples in one stage'],t)
        self.event('structural eligibility',r,r['eligible'])
        self.event('rosters excluding the equal words',r,r['zero_excluded'])
        self.event('rosters with six words',r,r['six_words'])
        self.event('strict triples',r,t)
        with_birth=[h for h in hits if any(j>=r['n_start'] for j in h['needed'])]
        sufficient_birth=any(h['alone'] for h in with_birth)
        self.event('stages with a birth-needed triple',r,bool(with_birth))
        self.event('stages with a sufficient birth-needed triple',r,sufficient_birth)
        self.event('stages with an insufficient birth-needed triple',r,any(not h['alone'] for h in with_birth))
        if with_birth and not sufficient_birth:
            self.stages_lacking_sufficient_birth.append([r['start'],r['round'],len(with_birth)])
        self.event('rosters locally determined',r,r['rejection'].get('locally_determined',0))
        self.event('rosters missing an unequal word',r,r['rejection'].get('missing_unequal_word',0))
        self.event('at least two strict triples',r,t>=2)
        self.event('at least four strict triples',r,t>=4)
        self.event('at least five strict triples',r,t>=5)
        self.event('at least 15 distinctions and two strict triples',r,n>=15 and t>=2)
        self.event('at least 18 distinctions and four strict triples',r,n>=18 and t>=4)
        self.event('at least 27 distinctions and four strict triples',r,n>=27 and t>=4)
        self.event('at least 27 distinctions and five strict triples',r,n>=27 and t>=5)
        self.event('at least 27 distinctions',r,n>=27)
        self.event('all unordered pairs of strict triples',r,t*(t-1)//2)
        self.event('pairs sharing exactly one block',r,r['pairs_sharing_one_block'])
        self.event('pairs sharing exactly two blocks',r,r['pairs_sharing_two_blocks'])
        self.event('pairs sharing exactly one block with other blocks disjoint',r,r['sign_pairs'])
        self.event('sign blocks',r,len(r['sign_blocks']))
        if r['sign_blocks']:
            self.signs.append({'start':r['start'],'round':r['round'],
                               'sign_blocks':r['sign_blocks'],'pairs':r['sign_pairs']})
        self.event('law projection failures',r,len(r['unfaithful']))
        law_numbers={j for N in groups for j in N}
        self.event('distinct needed law occurrences checked on full stage',r,len(law_numbers))
        self.event('complementary pairs of local words checked for needed laws',r,
                   sum((1 << (len(s['stage'][j])-1))-1 for j in law_numbers))
        self.event('separate block-to-law comparisons for strict triples',r,
                   len({tuple(b) for h in hits for b in h['blocks']})*m)
        self.common.update(profile)
        for N,examples in groups.items():
            birth = any(j>=r['n_start'] for j in N)
            born = bool(N) and all(j>=r['n_start'] for j in N)
            for h in examples:
                self.event('triples with a birth needed',r,birth)
                self.event('triples bound by the needed laws alone',r,h['alone'])
                self.event('triples with a birth needed and laws sufficient',r,birth and h['alone'])
                self.event('triples with all needed laws born',r,born)
                self.event('triples with all nine distinctions held by needed laws',r,h['full'])
                self.event('triples with every stage law needed',r,len(N)==m)
            sufficient = all(x['alone'] for x in examples)
            full = all(x['full'] for x in examples)
            self.event('distinct needed sets',r)
            self.event('needed sets with a birth',r,birth)
            self.event('sufficient needed sets with a birth',r,sufficient and birth)
            self.event('sufficient needed sets with a birth and all nine always held',r,sufficient and birth and full)
            self.event('sufficient born sets',r,sufficient and born)
            self.event('needed sets for which sufficiency varies between rosters',r,
                       not sufficient and any(h['alone'] for h in examples))
            self.event('needed sets for which holding all nine varies between rosters',r,
                       not full and any(h['full'] for h in examples))
            if sufficient and birth:
                self.first[r['start']] = min(self.first.get(r['start'], r['round']), r['round'])
            if len(N)==m:
                self.whole.append([r['start'],r['round'],m,n,len(examples)])

    def summary(self):
        return {'totals':dict(sorted(self.count.items())),
                'distinct starts':{k:len(v) for k,v in sorted(self.starts.items())},
                'first sufficient birth by round':dict(sorted(Counter(self.first.values()).items())),
                'whole-stage locations (start,round,laws,distinctions,triples)':sorted(self.whole),
                'birth-needed stages with no sufficient birth triple (start,round,triples)':
                    sorted(self.stages_lacking_sufficient_birth),
                'one-block pairs by number of additional shared distinctions':dict(sorted(self.common.items())),
                'sign locations':self.signs}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('inputs',nargs='+',type=Path)
    ap.add_argument('--partial',action='store_true')
    ap.add_argument('--output',type=Path,default=HERE/'first_layer_counts.json')
    ap.add_argument('--combined',type=Path)
    args=ap.parse_args()
    started=perf_counter()
    old = archive_rows()
    stages = {stage_key(s):s for s in load_rows(HERE/'stages.jsonl.gz')}
    counts=defaultdict(lambda:defaultdict(Tally))
    comparisons, discrepancies = Counter(), Counter()
    examples = defaultdict(list)
    insufficient, mixed = [], []
    seen=set()
    payload=hashlib.sha256()
    def check(field,actual,written,key):
        comparisons[field]+=1
        if actual!=written:
            discrepancies[field]+=1
            if len(examples[field])<8:
                examples[field].append({'stage':key,'computed':actual,'archived':written})
    combined = gzip.open(args.combined,'wt',compresslevel=6) if args.combined else None
    for path in args.inputs:
        for r in load_rows(path):
            key=stage_key(r)
            if key in seen:
                raise ValueError(f"duplicate {key}")
            seen.add(key)
            payload.update((json.dumps({k:v for k,v in r.items() if k!='seconds'},
                                       separators=(',',':'),sort_keys=True)+'\n').encode())
            s=stages[key]
            assert s['origin']==r['origin'] and s['n_start']==r['n_start']
            form,start,round_number=key
            groups=defaultdict(list)
            for h in r['hits']:
                groups[tuple(h['needed'])].append(h)
                if not h['alone']:
                    insufficient.append({'stage':key,'origin':r['origin'],'start_laws':r['n_start'],**h})
            for N,hs in groups.items():
                if hs and any(h['full'] for h in hs) and not all(h['full'] for h in hs):
                    mixed.append({'stage':key,'needed':N,
                                  'full_example':next(h['blocks'] for h in hs if h['full']),
                                  'nonfull_example':next(h['blocks'] for h in hs if not h['full']),
                                  'full_rosters':sum(h['full'] for h in hs),'rosters':len(hs)})
            profile,sign_blocks=overlap_counts(r['hits'])
            assert sum(profile.values())==r['pairs_sharing_one_block'] and profile[0]==r['sign_pairs'],key
            assert sign_blocks==r['sign_blocks'],key
            for scope in ('all',r['origin']):
                counts[form][scope].read(r,s,groups,profile)
            if combined:
                combined.write(json.dumps(r,separators=(',',':'))+'\n')
            if r['origin']!='read':
                continue
            o=old[key]
            size=len(s['stage'])
            def stage_check(field,value):
                check(field,value,o[field],key)
            stage_check('eligible',r['eligible'])
            stage_check('strict bound triples',len(r['hits']))
            stage_check('fewest laws needed',min(map(len,groups),default=None))
            stage_check('with a birth needed',sum(len(h) for N,h in groups.items() if any(j>=r['n_start'] for j in N)))
            stage_check('with every law needed',sum(len(h) for N,h in groups.items() if len(N)==size))
            stage_check('carriers',len(groups))
            stage_check('carriers bound alone, a birth in N',sum(all(x['alone'] for x in hs) and
                        any(j>=r['n_start'] for j in N) for N,hs in groups.items()))
            stage_check('born carriers',sum(bool(N) and all(j>=r['n_start'] for j in N) and
                        all(x['alone'] for x in hs) for N,hs in groups.items()))
            full_all=sum(any(j>=r['n_start'] for j in N) and all(x['alone'] and x['full'] for x in hs)
                         for N,hs in groups.items())
            full_any=sum(any(j>=r['n_start'] for j in N) and any(x['alone'] and x['full'] for x in hs)
                         for N,hs in groups.items())
            check('full carriers, in the interval between all and any representative',
                  full_all<=o['full carriers']<=full_any,True,key)
            if full_all==full_any:
                stage_check('full carriers',full_all)
            else:
                representatives={N:min(hs,key=saved_order) for N,hs in groups.items()}
                stage_check('full carriers',sum(any(j>=r['n_start'] for j in N) and h['alone'] and h['full']
                                                for N,h in representatives.items()))
            check('failed law projections',r['unfaithful'],o.get('laws failing the knot test',[]),key)
            screen=o['two-layer screen']
            if isinstance(screen,dict):
                check('screen triple count',len(r['hits']),screen['triples'],key)
                check('screen sign as distinct blocks',len(r['sign_blocks']),screen['sign'],key)
            reported = o['carrier list']
            first_examples={N:min(hs,key=saved_order) for N,hs in groups.items()}
            check('ordered first twenty examples',
                  [(N,roster_key(h['blocks'])) for N,h in
                   sorted(first_examples.items(),key=lambda z:saved_order(z[1]))[:20]],
                  [(tuple(c['needed laws']),roster_key(c['example blocks'])) for c in reported],key)
            check('number of retained needed sets',len(reported),min(20,len(groups)),key)
            check('distinct retained needed sets',len({tuple(c['needed laws']) for c in reported}),len(reported),key)
            for c in reported:
                N=tuple(c['needed laws'])
                rec=groups.get(N,[])
                check('retained needed set exists',bool(rec),True,key)
                matches=[h for h in rec if roster_key(h['blocks'])==roster_key(c['example blocks'])]
                check('retained example roster exists',len(matches),1,key)
                if matches:
                    h=matches[0]
                    check('retained example alone',h['alone'],c['bound by N alone'],key)
                    check('retained example full',h['full'],c['full'],key)
                check('retained example multiplicity',len(rec),c['triples'],key)
                check('retained example birth',any(j>=r['n_start'] for j in N),c['a birth in N'],key)
                check('retained example born',bool(N) and all(j>=r['n_start'] for j in N),c['born'],key)
                check('retained example birth records',[s['births'][j] for j in N if s['births'][j]],
                      c['births in N'],key)
    if combined:
        combined.close()
    if not args.partial:
        assert seen==stages.keys(),(len(seen),len(stages),list(stages.keys()-seen)[:8])
    report={'rows':len(seen),'stage_feed_rows':len(stages),'counts':
            {f:{k:v.summary() for k,v in scopes.items()} for f,scopes in counts.items()},
            'ordered rows sha256 excluding timing':payload.hexdigest(),
            'strict triples failing needed-alone':insufficient,
            'needed sets with both full and nonfull readings':mixed,
            'archive comparisons':dict(comparisons),'archive mismatches':dict(discrepancies),
            'mismatch examples':dict(examples),'paired starts':{},
            'starts gaining a sufficient birth after completing omitted reads':{}}
    for f,scopes in counts.items():
        hit='sufficient needed sets with a birth'
        full=scopes['all'].starts[hit]
        read=scopes['read'].starts[hit]
        report['starts gaining a sufficient birth after completing omitted reads'][f]={
            'any omission':sorted(full-read),
            'timeout only before cutoff':sorted(scopes['time'].starts[hit]-read),
            'absent start records':sorted(scopes['unstarted'].starts[hit])}
    for f,g in [('MO','M1'),('MN','N1'),('MO','MN'),('MO','MC'),('MC','MN')]:
        if f not in counts or g not in counts: continue
        for name in ('read','all'):
            a,b=counts[f][name].first,counts[g][name].first
            aa,bb=set(a),set(b)
            report['paired starts'][f+' vs '+g+' '+name]={'both':len(aa&bb),'left only':len(aa-bb),
                                                         'right only':len(bb-aa)}
    report['seconds']=round(perf_counter()-started,4)
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:report[k] for k in ['rows','stage_feed_rows','archive mismatches','seconds']}))


if __name__=='__main__':
    main()
