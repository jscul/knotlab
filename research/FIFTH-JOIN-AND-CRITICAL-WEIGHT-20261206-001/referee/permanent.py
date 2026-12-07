"""Prove the entire 59-centered radius-six set by exact round trips and direct projections."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import gzip
import json

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

from bonds import A,B,direct
from rational_tapes import bfs


def main():
    raw=A/'prefixes/w3740_s00.json.gz'
    source=json.loads(gzip.decompress(raw.read_bytes()))
    rows=source['knots']
    data=json.loads(gzip.decompress((B/'cases/w3740_s00_n1024.json.gz').read_bytes()))
    assert len(rows)==1921 and data['prefix_sha256']==source['knots_sha256']
    x=59
    record=data['profiles'][str(x)]
    n=source['names']
    colors={0:0,1:1,2:2}
    graph={v:set() for v in range(n)}
    pairs=Counter()
    for row in rows:
        blank=set(row)-colors.keys()
        if blank:
            assert len(blank)==1
            colors[blank.pop()]=3-sum(colors[v] for v in row if v in colors)
        assert {colors[v] for v in row}=={0,1,2}
        for a,b in combinations(row,2):
            pairs[a,b]+=1
            graph[a].add(b)
            graph[b].add(a)
    fringe={v for pair,k in pairs.items() if k==1 for v in pair}
    ordinary=bfs(graph,(x,))
    clearance=min(ordinary[v] for v in fringe)
    assert clearance==19
    arc={(a,b):(colors[b]-colors[a])%3 for a in range(n) for b in graph[a]}
    first,last=zip(*arc)
    matrix=csr_matrix((list(arc.values()),(first,last)),shape=(n,n))
    forward=dijkstra(matrix,indices=x).astype(int)
    reverse=dijkstra(matrix.T.tocsr(),indices=x).astype(int)
    necessary=set(np.where(forward+reverse<=15)[0].tolist())
    witness={int(v):q for v,q in record['witnesses'].items()}
    assert set(witness)|{x}==necessary
    exact={}
    targets=Counter()
    for v,hit in witness.items():
        axes=tuple(hit['cyclic_witness'])
        assert len(set(axes))==len(axes)==hit['b']+1<=7 and {x,v}<=set(axes)
        if axes not in exact:
            exact[axes]=direct(rows,axes)
        targets[hit['b']]+=1
    seedsteps={v for v,h in enumerate(ordinary) if h<=6}
    assert necessary-seedsteps=={106} and seedsteps-necessary=={0,2,4,5,6,11}
    support=tuple(witness[106]['cyclic_witness'])
    assert support==(59,63,43,94,97,106,70) and exact[support]==['0000001','1111110']
    assert (int(forward[106]),int(reverse[106]),ordinary[106])==(7,8,7)
    assert clearance>7+6 and clearance>7
    return {'source_compressed_sha256':sha256(raw.read_bytes()).hexdigest(),'ordered_knots_sha256':source['knots_sha256'],
            'names':n,'written_knots':len(rows),'root':x,'ordinary_root_to_selvage':clearance,
            'round_trip_histogram_through_15':dict(sorted(Counter(int(forward[v]+reverse[v]) for v in necessary).items())),
            'direct_physical_support_readings':len(exact),'targets_with_direct_projected_readings':len(witness),
            'target_counts_by_recorded_bond':dict(targets),'bond_ball':len(necessary),'ordinary_ball':len(seedsteps),
            'intersection':len(necessary&seedsteps),'bond_only':list(sorted(necessary-seedsteps)),
            'ordinary_only_with_forward_and_reverse':[[v,int(forward[v]),int(reverse[v])] for v in sorted(seedsteps-necessary)],
            'strict_target_support':support,'physical_missing_words':exact[support],'ordinary_strict_target':ordinary[106],
            'ordinary_depth_bound_needed_for_bond':13,'ordinary_depth_bound_needed_for_ordinary':7}


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
