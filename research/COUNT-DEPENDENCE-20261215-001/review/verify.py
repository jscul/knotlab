"""Reconcile the serialised producer receipt against simultaneous hidden-letter elimination."""
import json
from collections import Counter
from itertools import combinations,product
from math import comb
from pathlib import Path
import sys

study = Path(__file__).resolve().parents[1]
prior = study.parent/"SAME-LAW-ODDS-20261215-001"
base = study.parents[1]/"artifacts"
t = study.name+"A"
output = base/t/(t+"-E001_fifth")/"run"
sys.path.insert(0,str(prior/"review"))
from reconcile import code_groups,decode_relation
from relation import project,canonical_relation,named_pairs
from readings import role_key,read_table,exact_reading,signatures,verify_map
F=(1,3,7,9)


def reading(x):
    sizes,bits=x['reading']
    keys=sorted({role_key(k,ids) for k in range(3)
                 for ids in product(range(len(sizes)),repeat=2+k)
                 if all(ids.count(j)<=n for j,n in enumerate(sizes))})
    assert len(keys)==len(bits)<=378 and set(bits)<={'0','1'}
    return exact_reading(code_groups(sizes),dict(zip(keys,(v=='1' for v in bits))))[0]


def inspect(rows):
    incoming=Counter({0:1})
    want=[]
    data=[]
    for n,row in enumerate(rows):
        assert (row['r'],tuple(row['F']),row['rank'])==(10,F,n)
        entries=row['classes']
        assert incoming==Counter({j:x['paths'] for j,x in enumerate(entries)})
        assert row['paths']==sum(incoming.values())
        codes=[]
        obs=[]
        named=[]
        for x in entries:
            assert len(x['history'])==n
            (shape,raw),groups=canonical_relation(*project(10,F,x['history']))
            assert any(raw) and (shape,raw)==decode_relation(x)
            assert sum(shape)==10+6*n
            codes.append((shape,raw))
            answers=read_table(shape,raw)
            named.append((groups,answers))
            obs.append(exact_reading(groups,answers)[0])
            assert obs[-1]==reading(x)
            s,o,u,d=map(sum,zip(*signatures(shape,answers)))
            assert [s,o,u,d]==[2*x['totals'][0],x['totals'][1],2*x['totals'][1],4*x['totals'][2]]
            assert x['offered']==x['totals'][0]
        assert len(set(codes))==len(entries)
        assert len(set(obs))==row['readings']
        assert all(j>=0 and codes[j]==code for j,code in want)
        matches={(i,j) for i,j in combinations(range(len(obs)),2) if obs[i]==obs[j]}
        assert sorted(matches)==sorted(tuple(a['openings']) for a in row['matches'])
        for m in row['matches']:
            i,j=m['openings']
            verify_map(*named[i],*named[j],dict(m['permutation']))
        incoming=Counter()
        want=[]
        if n<len(rows)-1:
            for x in entries:
                legal={}
                groups,_=project(10,F,x['history'])
                for p,w in named_pairs(groups):
                    g,table=project(10,F,x['history']+[p])
                    if any(table):
                        legal[tuple(sorted(p))]=w,canonical_relation(g,table)[0]
                assert sum(w for w,c in legal.values())==x['offered']
                for p,w,j in x['steps']:
                    k,code=legal.pop(tuple(sorted(p)))
                    assert w==k
                    want.append((j,code))
                    incoming[j]+=x['paths']*w
                assert not legal
        else:
            assert all(not x['steps'] for x in entries)
        data.append(dict(stage=n,classes=len(entries),steps=len(want),histories=row['paths'],
                         offers=sum(x['offered'] for x in entries),matches=len(matches)))
    return data


def classify(rows,summary):
    items=rows[-1]['classes']
    def classes(x):
        s,o,d=x['totals']
        return o+d,(o,d),x['reading']
    counts=Counter()
    ties=[]
    for i,j in combinations(range(len(items)),2):
        x,y=items[i],items[j]
        differences=[a!=b for a,b in zip(classes(x),classes(y))]
        first=['total','components','indexed','full_match'][(differences+[True]).index(True)]
        counts[first]+=1
        if first!='total':
            ties.append(([i,j],first,[x['history'],y['history']]))
    assert counts==summary['first']
    assert ties==[(m['ids'],m['first_separation'],m['histories']) for m in summary['ties']]
    assert sum(counts.values())==summary['comparisons']==comb(len(items),2)
    return dict(counts)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    if sys.argv[1:]==["--pilot"]:
        v=prior.name+"B"
        path=base/v/(v+'-E001_four_meetings')/'run/levels.jsonl'
        rows=[x for x in map(json.loads,path.read_text().splitlines()) if tuple(x['F'])==F and x['r']==10]
        assert len(rows)==5
        print(inspect(rows))
    else:
        rows=list(map(json.loads,(output/'levels.jsonl').read_text().splitlines()))
        assert len(rows)==6 and rows[-1]['paths']==52292580480
        result=inspect(rows)
        first=classify(rows,json.loads((output/'comparison.json').read_text()))
        print(json.dumps(dict(checked=result,first=first),indent=2))
