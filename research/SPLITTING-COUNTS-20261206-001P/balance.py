"""Check balanced upper cuts, lower section bounds, and integer path congestion."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
from time import perf_counter
import argparse, json, sys
import numpy as np
import networkx as nx
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import breadth_first_order, connected_components

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
C=next((ROOT/'experiments/SPLITTING-COUNTS-20261206-001C').iterdir());D=next((ROOT/'artifacts/SPLITTING-COUNTS-20261206-001D').iterdir())
sys.path.insert(0,str(C));import patterns;from radial import switch


def graph(n,rows):
    edges={tuple(sorted(pair)) for row in rows for pair in combinations(row,2)};g=nx.Graph();g.add_nodes_from(range(n));g.add_edges_from(edges);return g


def intact_components(g,cut=frozenset()):
    remain=set(g)-set(cut);groups=[]
    while remain:
        a=remain.pop();group=[a]
        for u in group:
            new=remain.intersection(g[u]);remain-=new;group.extend(new)
        groups.append(set(group))
    return groups


def exhaustive(g,k):
    """Exclude up to k deletions by explicitly allowing one more after each prefix."""
    if k==0:return
    cap=2*len(g)//3
    assert k<=3
    for prefix in combinations(g,k-1):
        retained=g.subgraph(set(g)-set(prefix))
        pieces=list(nx.connected_components(retained)); big=[p for p in pieces if len(p)>cap];assert len(big)==1
        if len(big[0])==cap+1:raise AssertionError('one more arbitrary name balances this graph')
        # A non-articulation can trim the large component by only one.
        for a in nx.articulation_points(retained.subgraph(big[0])):
            assert max(map(len,intact_components(g,(*prefix,a))))>cap


def route_bound(g,certificate):
    k=certificate['route_lower']; p=certificate['route_sources']; n=len(g); cap=2*n//3
    if k==0:return
    labels=sorted(g); index={v:i for i,v in enumerate(labels)}; pairs=sorted((index[v],index[w]) for v in labels for w in g[v]); rr,cc=zip(*pairs);tri=csr_matrix((np.ones(len(pairs),dtype=np.int8),(rr,cc)),shape=(n,n)); total=[0]*n
    for j in range(p):
        ordered,paren=breadth_first_order(tri,n*j//p,directed=True);order=ordered.tolist();parent=paren.tolist();assert len(order)==n
        weight=[1]*n
        for a in reversed(order):
            total[a]+=weight[a]
            if parent[a]>=0:weight[parent[a]]+=weight[a]
    highest=sorted(total,reverse=True)[:k];assert highest==certificate['top_route_counts']
    for d in range(k):
        forced=p*(n-cap) if p<n else n*n-min(cap,n-d)**2-max(0,n-d-cap)**2
        assert sum(highest[:d])<forced


def weave_floor(w,h,closed):
    # t[j] is the number of physical sections containing >= j names of the smaller side.
    n=w*h;half=n//2;inf=3*n+1;expand=lambda x:min(h,x+(2 if closed else 1)) if x else 0
    current=np.full((h+1,half+1),inf,dtype=int)
    for first in range(h+1): current[first,first]=(2 if closed else 1)*expand(first)
    for j in range(2,w+1):
        nxt=np.full_like(current,inf)
        for prev in range(h+1):
            for t in range(prev+1):
                added=0 if closed and j==w else max(prev,expand(t))
                source=current[prev,:half+1-t]; target=nxt[t,t:]
                np.minimum(target,source+added,out=target)
        current=nxt
    limit=2*n//3;best=n;neigh=current.min(axis=0)
    for a,neighbor in enumerate(neigh):
        d=max(int(neighbor)-a,n-limit-a)
        if 0<=d<=n-2*a:best=min(best,d)
    return best


def direct_section(g,names,raw):
    h,w,wrap=raw['sections'],raw['width'],raw['closed'];shear=raw['shear']; seq={tuple(names[i]):i for i in g}; expected=set()
    for (x,y),u in seq.items():
        for dx,dy in [(0,1),(1,0),(1,1 if wrap else -1)]:
            xx,yy=x+dx,y+dy
            if wrap: laps,xx=divmod(xx,h);yy=(yy-laps*shear)%w
            if (xx,yy) in seq:expected.add(tuple(sorted((u,seq[xx,yy]))))
    assert expected==set(tuple(sorted(e)) for e in g.edges); return weave_floor(w,h,wrap)


def cycle(g,names,proof):
    # In each consecutive half-cycle there are 2 edge-disjoint thru-routes.
    # Thus every pair of untouched blocks has 4 disjoint routes around the ring.
    k=proof['copies']; assert k==24; row_names=[names[i] for i in g]; used=[set() for _ in range(k)]
    joins=[set() for _ in range(k)];internal=[nx.Graph() for _ in range(k)]
    for i,((a,u),(b,v)) in zip(g,row_names):
        used[a].add(i);used[b].add(i)
        if a==b:internal[a].add_edge(u,v)
        else:
            if (b+1)%k==a:a,b,u,v=b,a,v,u
            assert b==(a+1)%k and (u,v) in ((2,0),(3,1));joins[a].add((u,v))
    for i in range(k):
        assert len(joins[i])==2 and nx.is_connected(internal[i]); X=internal[i].copy();X.add_edges_from([(-1,0),(-1,1),(2,10),(3,10)]);
        assert nx.edge_connectivity(X,-1,10)==2
    assert len(g)-6*max(map(len,used))>2*len(g)//3
    return 4


def verify_view(p,obs,rows,is_null):
    assert sha256(patterns.canonical_bytes([p.names,rows])).hexdigest()==obs['incidence_sha256'];g=graph(p.n,rows);list_parts=sorted(intact_components(g),key=lambda part:(-len(part),min(part))); points={r['root']:r for r in obs['roots']}; summaries=[]
    for physical,rec in zip(list_parts,obs['components'],strict=True):
        k=min(physical); assert k==rec['component'] and len(physical)==rec['n']; sub=g.subgraph(physical).copy();n=len(sub);cap=2*n//3
        roots=[s for s in points if s in sub]
        for s in roots:assert points[s]['eccentricity']==max(nx.single_source_shortest_path_length(sub,s).values())
        assert rec['enrolled_roots']==[s for s in roots if points[s]['eccentricity']>=10]
        if not rec['enrolled_roots']:assert rec['status']=='not_enrolled';continue
        cut=rec['deleted'];sizes=sorted((len(c) for c in intact_components(sub,cut)),reverse=True);assert set(cut)<=physical and len(set(cut))==len(cut)==rec['upper'] and sizes==sorted(rec['remaining_sizes'],reverse=True) and max(sizes,default=0)<=cap==rec['cap']
        c=rec['certificates']; low=1
        if 'section' in c:low=direct_section(sub,p.names,c['section']); assert low==c['section']['lower']
        if 'copies' in c: low=cycle(sub,p.names,c['copies']); assert low==c['copies']['lower']
        d=c.get('deletion_and_route_checks');
        if d:
            route_bound(sub,d);low=max(low,d['route_lower']);
            if low<rec['lower'] and len(sub)<=220:
                exhaustive(sub,min(3,rec['lower']-1));low=max(low,min(4,rec['lower']))
            elif low<rec['lower'] and rec['lower']<=3:
                exhaustive(sub,rec['lower']-1);low=max(low,rec['lower'])
        assert low>=rec['lower'],(p.key,n,low,rec['lower'],c.get('decisions'))
        assert (rec['lower']==rec['upper'])==(rec['status']=='exact')
        summaries.append([k,n,rec['lower'],len(cut)])
    return summaries


def main(part,pilot):
    f=D/part/'results.jsonl';old=tuple(json.loads(row) for row in f.read_bytes().splitlines()); assert all(r['status']=='ok' for r in old); source={r['case']:r['result'] for r in old}; assert len(old)==len(source)==63
    out={};start=perf_counter();times={};budget_draws=0
    for p in patterns.load_patterns():
        if pilot and p.key not in pilot: continue
        mark=perf_counter();r=source[p.key]; assert r['source_incidence_sha256']==p.incidence_sha256
        if part=='observed': out[p.key]=verify_view(p,r['observed'],p.knots,False)
        else:
            out[p.key]={}
            for rep,nul in enumerate(r['unconditional']):
                seed=patterns.null_seed(p,'unconditional',rep);assert seed==nul['seed'];rows,receipt=switch(p.knots,2*p.m,Random(seed));assert receipt==nul['switch'];
                assert tuple(map(len,p.knots))==tuple(map(len,rows)) and Counter(x for s in rows for x in s)==Counter(x for s in p.knots for x in s)
                out[p.key][rep]=verify_view(p,nul,rows,True);budget_draws+=1
        times[p.key]=round(perf_counter()-mark,3)
    if pilot:print(times);return
    payload={'source_sha256':sha256(f.read_bytes()).hexdigest(),'counts':out,'tested_exchange_draws':budget_draws,'wall_seconds':perf_counter()-start,'seconds_by_view':times}
    (HERE/f'balance_{part}.json').write_text(json.dumps(payload,indent=2)+'\n');print(part,len(out),budget_draws,round(payload['wall_seconds'],3))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('part',choices=['observed','null']);p.add_argument('--pilot',nargs='+');a=p.parse_args();main(a.part,a.pilot)
