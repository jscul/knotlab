"""Verify the retained permutations directly on the reconstructed finite prefixes."""
import argparse
from collections import deque
from functools import lru_cache
import json
from pathlib import Path

from spiral import OFFSETS, spiral_cells


def pairs(coords):
    return {frozenset((p,(p[0]+dx,p[1]+dy))) for p in coords for dx,dy in OFFSETS
            if (p[0]+dx,p[1]+dy) in coords}


def graph_from(record,cells,r,mode,seed):
    count=record['prefix_places']
    root=tuple(record['root'])
    index={c:i for i,c in enumerate(cells[:count])}
    def tag(p):
        if mode=='zero': return 0
        if mode=='residue': return 3*(p[0]%3)+p[1]%3
        if p==cells[0]: return seed
        return sum(index.get((p[0]+a,p[1]+b),count)<index[p] for a,b in OFFSETS)
    todo=deque([root])
    steps={root:0}
    while todo:
        p=todo.popleft()
        if steps[p]==r: continue
        for dx,dy in OFFSETS:
            other=(p[0]+dx,p[1]+dy)
            if other in index and other not in steps:
                todo.append(other)
                steps[other]=steps[p]+1
    expected={(x-root[0],y-root[1]):tag((x,y)) for x,y in steps}
    assert {(x,y):t for x,y,t in record['root_relative_view']}==expected
    actual_head=root==cells[count-1]
    if actual_head:
        n=cells[count]
        off=[(q[0]-root[0],q[1]-root[1]) for a,b in OFFSETS
             if (q:=(n[0]+a,n[1]+b)) in index and q!=root]
        listed=record['additional_old_target']
        assert off==([] if listed is None else [tuple(listed)])
        child={'zero':0,'residue':3*(n[0]%3)+n[1]%3,'birth-bit':1+len(off)}[mode]
        assert record['new_label']==child
    return expected,actual_head


def check_bijection(left,right,entries):
    mapping={tuple(p):tuple(q) for p,q in entries}
    assert mapping.keys()==left.keys() and set(mapping.values())==right.keys() and mapping[(0,0)]==(0,0)
    assert all(left[u]==right[v] for u,v in mapping.items())
    assert {frozenset(mapping[i] for i in e) for e in pairs(left)}==pairs(right)
    return mapping


def verify(report):
    counts={}
    for row in report['data']:
        checks=0
        opts=(spiral_cells(row['turns']+1),row['radius'],row['mode'],row['seed'])
        for observation in row['site_clash_witnesses']:
            head,active=graph_from(observation['one'],*opts)
            idle,inactive=graph_from(observation['two'],*opts)
            assert active and not inactive
            check_bijection(head,idle,observation['rooted_isomorphism'])
            checks+=1
        record=row['first_nonfixed_target']
        if record:
            view,active=graph_from(record['head'],*opts)
            assert active
            mapping=check_bijection(view,view,record['automorphism'])
            target=tuple(record['head']['additional_old_target'])
            other=tuple(record['alternative_old_target'])
            assert mapping[target]==other and target!=other
            checks+=1
        for example in row['first_incompatible_actions']:
            _view,active=graph_from(example,*opts)
            assert active
        counts[f"{row['mode']}/{row['seed']}/r{row['radius']}"]=checks
    return counts


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',nargs='+',type=Path)
    args=parser.parse_args()
    for file in args.source:
        print(json.dumps(verify(json.loads(file.read_text())),sort_keys=True))
