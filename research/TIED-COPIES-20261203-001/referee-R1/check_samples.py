"""Check stored knot lists, the two lifts of each selected pair, and copy projections."""
import argparse
import json
from collections import Counter
from functools import lru_cache
from itertools import combinations
from time import perf_counter

from readings import PATTERNS, Stage, gate, grow, split, tensor_stage
from recount import HERE, OUT, read


@lru_cache(maxsize=1024)
def check_stage(knots, h, cover, middle=()):
    crossings = {1:cover}
    if middle:
        crossings[2]=middle
    with Stage(knots, h, crossings) as stage:
        r=stage.read()
    return dict(strict=r['strict'], faithful=gate(knots), groups=r['groups'],
                needed=r['knots needed at the top'], bound=r['top bound'],
                crossings={str(k):v for k,v in r['crossings'].items()})


def compare(stats, expected, aliases):
    return {b:[stats[a],expected[b]] for a,b in aliases if b in expected and expected[b] is not None
            and stats[a]!=expected[b]}


def stage2_pairs(data, row):
    cover=PATTERNS['P6']
    plain=tensor_stage(cover,2)
    knots=set(plain)
    for (a,b), pair in zip(data['pairs'],row['pairs'],strict=True):
        p,q=cover[a],cover[b]
        assert p[:2]==q[:2]
        slots=(p[0],p[1],p[2],q[2])
        knots -= {k for k in plain if tuple(x//3 for x in k) in (p,q)}
        knots.update(tuple(3*slots[x//3]+x%3 for x in t) for t in pair['sample'])
    return tuple(sorted(knots))


@lru_cache(maxsize=1024)
def copy_checks(knots):
    result={}
    for p in PATTERNS['P6']:
        indices=[i for i,k in enumerate(knots) if tuple(x//3 for x in k)==p]
        result[str(p)]=split(knots,indices)['T does not reach S']
    return result


def run(pilot):
    diffs=[]
    output={'files':{},'copy readings':{},'height 3 from selected pairs':[]}
    counts=Counter()
    fields=[('strict','strict'),('faithful','faithful'),('groups','groups'),('bound','top bound'),('needed','knots needed')]
    for path in sorted(OUT.glob('*.json')):
        family=path.name.split('_',1)[0]
        if family not in ('layer','mix','near','near3','pairtie'):
            continue
        data=read(path)
        cover=PATTERNS[data.get('pattern','P6')]
        h=3 if family=='near3' else 2
        middle=tuple(map(tuple,read(OUT/data['source'].split('/')[-1])['rows'][data['row']]['knots list'])) if h==3 else ()
        valid=[(i,r) for i,r in enumerate(data['rows']) if r.get('binds') is not False]
        indices=valid
        if pilot:
            # Choose the first retained change where possible for the two weightings.
            q=next(((i,r) for i,r in valid if r.get('new joining kept',r.get('joining kept',1)) and r['strict']),None)
            indices=([q] if q else valid[:1])
        checked=0
        for i,r in indices:
            if family=='pairtie':
                knots=stage2_pairs(data,r)
            else:
                knots=tuple(sorted(map(tuple,r['knots'] if family=='layer' else r['knots list'])))
            v=check_stage(knots,h,cover,middle)
            diff=compare(v,r,fields)
            if not all(c['crossings']==c['bound'] for c in v['crossings'].values()):
                diff['bound crossings']=[v['crossings'],'all']
            if diff:
                diffs.append([path.name,i,diff])
            if family=='near' and data['pattern']=='P6' and not data.get('touch') and r['joining kept'] and v['strict'] and v['faithful']:
                copies=copy_checks(knots)
                counts[sum(copies.values())]+=1
                output['copy readings'].setdefault(path.name,{})[i]=[p for p,v in copies.items() if v]
            checked+=1
        output['files'][path.name]={'replayed':checked, 'no knot list because initial pool did not bind':len(data['rows'])-len(valid)}
    source=read(OUT/'pairtie_P6_0_3_1.json')
    archive=read(OUT/'height3_pairtie_P6_0_3_1_64_1.json')['rows']
    good=[(i,r) for i,r in enumerate(source['rows']) if r['strict'] and r['faithful'] and any(any(p['tied']) for p in r['pairs'])]
    assert len(good)==len(archive)
    cover=PATTERNS['P6']
    for i,((row,r),target) in enumerate(zip(good,archive)):
        if pilot and i: break
        mid=stage2_pairs(source,r)
        record={'source row':row}
        for rule in ['copy','write']:
            knots=grow(cover,mid,rule)
            v=check_stage(knots,3,cover,mid)
            diff=compare(v,target[rule],fields+[('crossings','crossings')])
            if diff: diffs.append(['pair lift',i,rule,diff])
            record[rule]={k:v[k] for k in ('strict','faithful','bound','crossings','needed','groups')}
        output['height 3 from selected pairs'].append(record)
    output['number of unrestricted copies per sample in the 546']=dict(sorted(counts.items()))
    output['archived field differences']=diffs
    return output


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--pilot',action='store_true')
    args=ap.parse_args()
    t=perf_counter()
    answer=run(args.pilot)
    answer['seconds']=round(perf_counter()-t,3)
    answer['distinct reading cache']=check_stage.cache_info()._asdict()
    (HERE/('samples_pilot.json' if args.pilot else 'samples.json')).write_text(json.dumps(answer,indent=2)+'\n')
    print(answer['seconds'], 'seconds', len(answer['archived field differences']), 'differences')
