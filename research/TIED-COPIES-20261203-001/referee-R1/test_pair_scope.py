"""Verify the distinction between a pair's original laws and all knots using its first two slots."""
import argparse
import json
from time import perf_counter

from readings import Stage, block_triple, gate, tensor_stage
from recount import HERE, P6
from slots_replay import symbolic_split

LOCAL = ('000','001','004','026','103','114','116','203','204','214','220','222','225')


def substituted(copies):
    knots={k for k in tensor_stage(P6,2) if k[0]//3 not in copies}
    for index in copies:
        for digits in LOCAL:
            a,b,c=map(int,digits)
            knots.add((3*index+a, 9+3*index+b, 18+3*((index+c//3)%3)+c%3))
    return sorted(knots)


def check(copies,masks):
    knots=substituted(copies)
    with Stage(knots,2,{1:P6}) as s:
        r=s.read()
    answer={'knots':knots,'strict':r['strict'],'top bound':r['top bound'],'gate':gate(knots),
            'top need count':len(r['top need set'] or ()), 'crossings':r['crossings'], 'work groups':r['groups'],
            'knots with mismatched first two slots':sum(a//3!=b//3-3 for a,b,_ in knots),
            'original parts':[], 'enlarged pairs':[]}
    for mask in masks:
        part={p for i,p in enumerate(P6) if mask & (1<<i)}
        a=[k for k in knots if block_triple(k) in part]
        b=[k for k in knots if block_triple(k) not in part]
        answer['original parts'].append({'mask':mask, 'part':sorted(part), **symbolic_split(a,b)})
    for p in range(3):
        a=[k for k in knots if k[0]//3==p]
        b=[k for k in knots if k[0]//3!=p]
        answer['enlarged pairs'].append(symbolic_split(a,b))
    return answer


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--pilot',action='store_true')
    pilot=cli.parse_args().pilot
    t=perf_counter()
    result={str(c):check(c,[9,1,29] if pilot else range(1,64)) for c in ((0,), (0,1,2))}
    result['seconds']=round(perf_counter()-t,4)
    (HERE/('pair_scope_pilot.json' if pilot else 'pair_scope.json')).write_text(json.dumps(result,indent=2)+'\n')
    for c,v in result.items():
        if isinstance(v,dict):
            print(c, v['strict'],v['gate'],v['work groups'],[s['mask'] for s in v['original parts'] if s['T does not reach S']])
    print(result['seconds'])
