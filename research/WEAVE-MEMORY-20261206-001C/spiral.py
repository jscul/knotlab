"""Exact local readings on the archived square-spiral tape, with a separately gated bit panel."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import argparse
import json
from time import perf_counter

import networkx as nx


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = next((ROOT/'proofs/GROW-FACE-20261110-001A').glob('*/check.py'))
OFFSETS = ((1,0),(0,1),(-1,0),(0,-1))


def spiral_cells(turns):
    spec = spec_from_file_location('archived_grow_face',SOURCE)
    source = module_from_spec(spec)
    spec.loader.exec_module(source)
    return source.spiral_cells(turns)


@lru_cache(maxsize=None)
def neighborhood_offsets(r):
    return tuple((dx,dy) for dx in range(-r,r+1) for dy in range(-r+abs(dx),r-abs(dx)+1))


def local_view(c,board,labels,r):
    x,y = c
    reached={(0,0)}
    frontier={(0,0)}
    for step in range(r):
        adjacent={(i+u,j+v) for i,j in frontier for u,v in OFFSETS}
        frontier={p for p in adjacent-reached if (x+p[0],y+p[1]) in board}
        reached.update(frontier)
    return tuple(sorted((u,v,labels[x+u,y+v]) for u,v in reached))


@lru_cache(maxsize=30000)
def rooted_graph(view,target=None):
    graph=nx.Graph()
    labels={(x,y):tag for x,y,tag in view}
    for v,tag in labels.items():
        graph.add_node(v,kind=(tag,v==(0,0),v==target))
    for x,y in labels:
        for w in ((x+1,y),(x,y+1)):
            if w in labels:
                graph.add_edge((x,y),w)
    return graph


def isomorphism(view,other,target=None,other_target=None):
    return nx.vf2pp_isomorphism(rooted_graph(view,target),rooted_graph(other,other_target),node_label='kind')


def invariant(view):
    graph=rooted_graph(view)
    return (len(graph),graph.number_of_edges(),tuple(sorted((node['kind'],graph.degree(v))
                                                           for v,node in graph.nodes(data=True))))


def record(view,example,target,offered_tag):
    return {'view':view, 'prefix':example[0], 'root':example[1], 'additional_old_target':target,
            'new_label':offered_tag}


def serial(record):
    return {'prefix_places':record['prefix'],'root':record['root'],
            'root_relative_view':record['view'],'additional_old_target':record['additional_old_target'],
            'new_label':record['new_label']}


def paired_witness(one,two):
    correspondence=isomorphism(one['view'],two['view'])
    assert correspondence and correspondence[(0,0)]==(0,0)
    return {'one':serial(one),'two':serial(two),'rooted_isomorphism':[[p,q] for p,q in sorted(correspondence.items())]}


class Catalogue:
    def __init__(self):
        self.lookup={}
        self.likely=defaultdict(list)
        self.examples=[]
        self.head_actions=defaultdict(list)
        self.heads={}
        self.others={}
        self.head_local=set()
        self.other_local=set()
        self.ambiguous={}
        self.seen_actions=set()

    def classify(self,view):
        if view in self.lookup:
            return self.lookup[view]
        bucket=self.likely[invariant(view)]
        k=next((k for k in bucket if isomorphism(view,self.examples[k]) is not None),None)
        if k is None:
            k=len(self.examples)
            self.examples.append(view)
            bucket.append(k)
        self.lookup[view]=k
        return k

    def read(self,view,prefix,root,is_head,target=None,new_label=None):
        k=self.classify(view)
        item=record(view,(prefix,root),target,new_label)
        if not is_head:
            self.other_local.add(view)
            self.others.setdefault(k,item)
            return
        self.heads.setdefault(k,item)
        self.head_local.add(view)
        if (view,target,new_label) in self.seen_actions:
            return
        self.seen_actions.add((view,target,new_label))
        marks=self.head_actions[k]
        if not any(new_label==old['new_label'] and ((target is None)==(old['additional_old_target'] is None)) and
                   isomorphism(view,old['view'],target,old['additional_old_target']) is not None for old in marks):
            marks.append(item)
        if target is not None and k not in self.ambiguous:
            for x,y,tag in view:
                rival=(x,y)
                if rival in (target,(0,0)):
                    continue
                mapping=isomorphism(view,view,target,rival)
                if mapping is not None:
                    self.ambiguous[k]={'head':serial(item),'alternative_old_target':rival,
                                       'automorphism':[[p,q] for p,q in sorted(mapping.items())]}
                    break

    def summary(self):
        clashes=self.heads.keys()&self.others.keys()
        ordered=sorted(clashes,key=lambda k:(max(self.heads[k]['prefix'],self.others[k]['prefix']),k))
        incompatible=[k for k,forms in self.head_actions.items() if len(forms)>1]
        return {'head_classes':len(self.heads),'inactive_classes':len(self.others),'rooted_site_clashes':len(clashes),
                'oriented_shape_site_clashes':len(self.head_local&self.other_local),
                'head_classes_with_incompatible_action_or_child_label':len(incompatible),
                'head_classes_with_nonfixed_extra_target':len(self.ambiguous),
                'site_clash_witnesses':[paired_witness(self.heads[k],self.others[k]) for k in ordered[:4]],
                'first_incompatible_actions':([serial(item) for item in self.head_actions[incompatible[0]][:2]]
                                             if incompatible else []),
                'first_nonfixed_target':next(iter(self.ambiguous.values()),None)}


def audit(turns,r,mode,seed):
    cells=spiral_cells(turns+1)
    length=(2*turns+1)**2
    labels={}
    board=set()
    catalog=Catalogue()
    for age,(x,y) in enumerate(cells[:length]):
        site=(x,y)
        previous=sum((x+dx,y+dy) in board for dx,dy in OFFSETS)
        if mode=='zero':
            label=0
        elif mode=='residue':
            label=(x%3)*3+y%3
        else:
            assert mode=='birth-bit' and seed in (1,2,3)
            assert age==0 or previous in (1,2)
            label=seed if age==0 else previous
        labels[site]=label
        board.add(site)
        nx_,ny_=cells[age+1]
        targets={(nx_+u,ny_+v) for u,v in OFFSETS if (nx_+u,ny_+v) in board}
        assert site in targets and len(targets) in (1,2)
        other=next(iter(targets-{site}),None)
        target=(other[0]-x,other[1]-y) if other is not None else None
        next_label={'zero':0,'residue':(nx_%3)*3+ny_%3,'birth-bit':len(targets)}[mode]
        for dx,dy in neighborhood_offsets(r):
            c=(x+dx,y+dy)
            if c not in board: continue
            view=local_view(c,board,labels,r)
            head=(c==site)
            if head and target is not None:
                assert target in {(u,v) for u,v,_ in view}
            catalog.read(view,age+1,c,head,target if head else None,next_label if head else None)
    return {'mode':mode,'seed':seed,'turns':turns,'radius':r,'prefixes':length,**catalog.summary()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('zero','residue','birth-bit'))
    parser.add_argument('--turns',type=int,default=8)
    parser.add_argument('--radii',type=int,nargs='+',default=[2,3])
    parser.add_argument('--seeds',type=int,nargs='+',default=[1,2,3])
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    seeds=args.seeds if args.mode=='birth-bit' else [None]
    start=perf_counter()
    rows=[audit(args.turns,r,args.mode,s) for s in seeds for r in args.radii]
    report={'source':str(SOURCE.relative_to(ROOT)),'source_sha256':sha256(SOURCE.read_bytes()).hexdigest(),
            'data':rows,'seconds':round(perf_counter()-start,4)}
    if args.output:
        args.output.write_text(json.dumps(report,indent=1)+'\n')
    for row in rows:
        print({k:v for k,v in row.items() if 'witness' not in k and 'first_' not in k})
    print('seconds',report['seconds'])

if __name__=='__main__':
    main()
