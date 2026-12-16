"""Exact open fifth draw, given the two reachable preparations. No weight on word witnesses."""
from collections import defaultdict,Counter
from itertools import combinations
from fractions import Fraction as Q
from math import prod
from pathlib import Path
import json,sys
from local import before,tail,law,protected
from parts import parts,ordinary

here=Path(__file__).resolve().parent
local={tuple(i+50 for i in row['pair']):row for row in json.loads((here/'local.json').read_text())['rows']}
guarded={i+50 for i in protected}
suffix=[(i+50,j+50) for i,j in tail]

def start(branch):
    mid=[(1,2),(3,4),(5,6),(7,8),(13,19) if branch=='copy' else (9,13),(10,25),(11,12)]
    old=[(1,2)]+[(i+8,j+8) for i,j in mid]
    h,base=law.route(law.seed(),9,old)
    assert law.weights(h,51)==([2,4] if branch=='clear' else [1,2,3,4,5])
    h,t=law.route(h,57,[(i+50,j+50) for i,j in before])
    assert len(law.labels(h))==56
    return h,dict(transfer=base,setup=t,probability=str(Q(base['named'])*Q(t['named'])))

def reset():
    # Release only local memo tables between branches of a completed projection.
    for f in vars(law).values():
        if hasattr(f,'cache_clear'):f.cache_clear()
    del law.nodes[2:]

def paid(p,adj,d,n):
    a,b=p
    if not (adj[a]>>b&1):return Q()
    return (Q(1,d[a])+Q(1,d[b]))/n

def roles(p):
    return tuple(sorted(law.issue(i) for i in p))
def section(p):
    return ['outside','across','internal'][sum(i>=57 for i in p)]
def conflict(p):
    return 'spent6' if set(p)&{59,65} else 'spent7' if set(p)&guarded else ''

def one(branch,p):
    reset()
    h=start(branch)[0]
    gs=parts(h)
    actual=[];null=[]
    for j,pair in enumerate([p]+suffix,5):
        if j>5 and conflict(p):break
        gs,a=ordinary(gs,pair,51+6*j)
        assert Q(a['named'])
        null.append(a['named'])
        if h:
            h,r=law.step(h,pair,51+6*j)
            actual.append(r)
            if not h:fail='refused'+str(j)
    assert Q(actual[0]['named'])==Q(null[0])
    def price(xs):
        return str(Q() if conflict(p) else prod(map(Q,xs)))
    return dict(outcome=conflict(p) or ('yes' if h else fail),actual=actual,
                price=price([r['named'] for r in actual]),permanent=null,comparison=price(null))

def summary():
    return defaultdict(Q)

def calculate(branch,pilot):
    reset()
    h,base=start(branch)
    adj,d,n,offers=law.menu(h)
    groups=[sorted(a) for a in parts(h)]
    live=sorted(adj)
    assert len(live)==n==56
    ps=list(combinations(live,2))
    prices={p:paid(p,adj,d,n) for p in ps}
    assert sum(prices.values())==1 and sum(map(bool,prices.values()))==offers
    internal=sorted({i for p in local for i in p})
    di={i:sum(bool(adj[i]>>j&1) for j in internal) for i in internal}
    assert len(di)==22 and all(di.values())
    within=sum(prices[p] for p in local)
    chosen='odd' if branch=='copy' else 'even'
    counts=Counter();buckets=defaultdict(list)
    mass=summary();conditional=summary();isolated=summary()
    for p,w in prices.items():
        if p in local:assert bool(w)==(local[p][chosen]!='absent')
        if not w:continue
        tags=['all',section(p)]
        if p in local:
            row=local[p]
            tags.append(row['group'])
            tags.append('new' if row['even']=='absent' else 'shared')
            if row['odd']=='yes':tags.append('odd_mark')
            if row['even']=='yes':tags.append('both_mark')
            if row['odd']=='yes' and row['even']=='absent':tags.append('new_mark')
        for x in tags:
            counts[x]+=1;mass[x]+=w
            if p in local:
                conditional[x]+=w/within
                isolated[x]+=paid(p,adj,di,22)
        buckets[(roles(p),conflict(p))].append(p)
    assert conditional['all']==isolated['all']==1
    outcomes=Counter();weights=summary();costs=summary()
    records=[]
    for (key,spent),pairs in sorted(buckets.items()):
        p=pairs[0]
        if pilot and not (key in [(9,10),(10,11),(0,0),(0,10),(9,9)] and not spent):continue
        w=prices[p];m=len(pairs)
        assert all(prices[t]==w and section(t)==section(p) for t in pairs)
        entry=one(branch,p)
        outcome=entry['outcome']
        assert w==Q(entry['actual'][0]['named'])
        if p in local:
            assert all(local[z][chosen]==('spent' if spent else outcome) for z in pairs)
        records.append(dict(origins=key,section=section(p),pair=p,slots=m,**entry))
        for x in ('all',section(p)):
            outcomes[x+' '+outcome]+=m; weights[x+' '+outcome]+=w*m
            if not spent:weights[x+' retained']+=w*m
            costs[x]+=Q(entry['price'])*m
            costs[x+' permanent']+=Q(entry['comparison'])*m
    if not pilot:
        assert sum(t['slots'] for t in records)==offers
        assert weights['internal yes']==mass['odd_mark']
        assert sum(v for k,v in weights.items() if k.startswith('all ') and k!='all retained')==1
        assert all(r['stop']==0 for a in records for r in a['actual'])
    return dict(preparation=base,parts=groups,offers=offers,classes=len(buckets),
                counts=dict(counts),mass=dict(mass),conditional=dict(conditional),
                isolated=dict(isolated),outcomes=dict(outcomes),weights=dict(weights),
                costs=dict(costs),records=records)

if __name__=='__main__':
    out={b:calculate(b,'--pilot' in sys.argv) for b in ('clear','copy')}
    print(json.dumps(out,default=str,sort_keys=True,separators=(',',':')))
