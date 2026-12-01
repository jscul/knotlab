"""A second, literal truth-table count on small grown stages and on the controls."""
import argparse
import gzip
import json
import random
from collections import defaultdict
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent


def loaded(path):
    with gzip.open(path,'rt') as stream:
        yield from (json.loads(line) for line in stream)


def direct(stage):
    names=sorted({i for k in stage for i in k})
    code=lambda group: sum(1 << names.index(i) for i in group)
    knots=[code(k) for k in stage]
    n=len(names)
    states=range(1<<n)
    full=(1<<(1<<n))-1
    laws=[sum(1<<s for s in states if s & k not in (0,k)) for k in knots]
    def relation(indices):
        mask=full
        for j in indices:
            mask &= laws[j]
        return mask
    allowed=relation(range(len(laws)))
    drops=[relation([j for j in range(len(laws)) if j!=i]) for i in range(len(laws))]
    positions=[{u:sum(1<<s for s in states if s & k==u) & allowed for u in {s & k for s in states}}
               for k in knots]
    blocks=[]
    for trip in combinations(names,3):
        b=code(trip)
        if any((k&b).bit_count()>1 for k in knots):
            continue
        ones=sum(1<<s for s in states if (s&b).bit_count()>=2)
        nonlocal_reading=all(any(z&ones and z&~ones for z in table.values()) for table in positions)
        blocks.append((trip,b,ones,nonlocal_reading))
    eligible=False
    hits={}
    structural = 0
    excluding = 0
    for i,(_,a,wa,oka) in enumerate(blocks):
        for j in range(i+1,len(blocks)):
            _,b,wb,okb=blocks[j]
            if a&b:continue
            together=a|b
            for k in range(j+1,len(blocks)):
                _,c,wc,okc=blocks[k]
                if together&c:continue
                eligible=True
                structural += 1
                zero=full & ~(wa|wb|wc)
                if zero & allowed:continue
                assert not (allowed & wa & wb & wc)
                excluding += 1
                if not (oka and okb and okc):continue
                if not all(allowed & q & ~r & ~s for q,r,s in [(wa,wb,wc),(wb,wc,wa),(wc,wa,wb)]):continue
                needed=tuple(h for h,drop in enumerate(drops) if drop & zero)
                roster=tuple(blocks[h][0] for h in (i,j,k))
                hits[roster]=(needed, not bool(zero & relation(needed)))
    return eligible, hits, structural, excluding, allowed.bit_count()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot',action='store_true')
    a=p.parse_args()
    archived={}
    for path in sorted((HERE.parent/'out/run').glob('*.jsonl')):
        with path.open() as stream:
            for line in stream:
                rec=json.loads(line)
                for t in rec['rounds']:
                    archived[path.stem.split('_')[0],rec['start'],t['round']]=t.get('strict bound triples',0)
    strata=defaultdict(list)
    seen=set()
    for r in loaded(HERE/'stages.jsonl.gz'):
        stage=tuple(tuple(sorted(k)) for k in r['stage'])
        n=len(set().union(*stage))
        if n not in (9,10,11,12) or stage in seen:continue
        seen.add(stage)
        key=(r['form'],r['start'],r['round'])
        strata[n,bool(archived.get(key))].append((key,stage))
    rng=random.Random(20261204)
    chosen=[]
    for k,items in sorted(strata.items()):
        rng.shuffle(items)
        chosen.extend(items[:1 if a.pilot else 12])
    cases=[]
    expected={}
    for key,stage in chosen:
        eligible,hits,s,e,states=direct(stage)
        expected[key]=(eligible,hits)
        cases.append({'form start round':key,'laws':len(stage),'distinctions':len(set().union(*stage)),
                      'allowed states':states,'structurally eligible rosters':s,'exclude 000':e,'qualified':len(hits)})
    fixtures=[('five-law', ((1,4,7),(2,5,8),(0,4,8),(0,5,7),(0,3,6))),
              ('six-law', ((0,3,6),(1,3,6),(1,4,8),(1,5,7),(2,4,8),(2,5,7))),
              ('four needed plus a disjoint law', ((0,1,2),(0,3,4),(1,3,5),(2,4,5),(6,7,8)))]
    controls={}
    for label, stage in fixtures:
        _,h,_,_,num=direct(stage)
        controls[label]={'states':num,'strict triples':len(h),'needed sets':sorted(set(ids for ids,alone in h.values())),
                         'triple bound by needed laws alone':sum(alone for ids,alone in h.values())}
    if a.pilot:
        print(len(cases),sum(x['structurally eligible rosters'] for x in cases),controls)
        return
    checked=set()
    for r in loaded(HERE/'first_layer_stages.jsonl.gz'):
        key=(r['form'],r['start'],r['round'])
        if key not in expected:continue
        actual={tuple(sorted(tuple(sorted(b)) for b in x['blocks'])):(tuple(x['needed']),x['alone']) for x in r['hits']}
        assert (r['eligible'],actual)==expected[key],key
        checked.add(key)
    assert checked==set(expected)
    (HERE/'direct_counts.json').write_text(json.dumps({'seed':20261204,'cases':cases,'controls':controls},indent=1)+'\n')


if __name__=='__main__':
    main()
