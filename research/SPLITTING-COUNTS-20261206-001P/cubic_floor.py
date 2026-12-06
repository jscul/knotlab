"""Recover cubic holder labels by four graph distances; minimize the literal section recurrence."""
from collections import Counter
from itertools import combinations
from math import comb,isqrt
from time import perf_counter
import json
import networkx as nx
import numpy as np
from balance import HERE,patterns

def labels(p,t):
    holders=[[] for _ in p.names]; graph=nx.Graph();graph.add_nodes_from(range(p.m))
    for i,row in enumerate(p.knots):
        new=0
        for v in row:
            if holders[v]:graph.add_edge(i,holders[v][0]);assert len(holders[v])==1
            else:new+=1
            holders[v].append(i)
        assert new==3
    distances=nx.single_source_shortest_path_length(graph,0);tips=[n for n in graph if distances[n]==t and graph.degree(n)==1];assert len(tips)==3
    dist=[nx.single_source_shortest_path_length(graph,n) for n in tips];ids={u:tuple((t+distances[u]-s[u])//2 for s in dist) for u in graph}
    assert all(all(t+distances[u]-s[u]==2*z for s,z in zip(dist,ids[u])) and min(ids[u])>=0 and sum(ids[u])==distances[u]<=t for u in graph)
    assert len(set(ids.values()))==p.m==comb(t+3,3); actual=Counter(tuple(sorted(ids[n] for n in d)) for d in holders);expected=Counter()
    for p0 in ids.values():
        for i in range(3):
            q=tuple(a+(j==i) for j,a in enumerate(p0));expected[(p0,q) if sum(q)<=t else (p0,)]+=1
    assert actual==expected

def floor(t):
    M=comb(t+3,3); H=M//2;inf=30000
    # For each possible terminal count x and preceding count y the cost below is the literal bound.
    # NumPy batches only the number of earlier selected holders, never the section-to-section minimization.
    prev=np.array([[0,inf],[inf,0]],dtype=np.int16)
    for m in range(1,t+1):
        N=comb(m+2,2);total=min(H,comb(m+3,3)); limits=prev.shape[1];candidate=np.full((N+1,total+1),inf,dtype=np.int16)
        for x in range(min(total,N)+1):
            minority=min(x,N-x); k=(isqrt(1+8*minority)-1)//2;k+=k*(k+1)//2<minority;length=min(limits,total+1-x);best=candidate[x,x:x+length]
            for y in range(len(prev)):
                price=k+max(0,y-x,x-y-(m+1));np.minimum(best,prev[y,:length]+price,out=best)
        prev=candidate
    return min(max(M-3*s,int(v)) for s,v in enumerate(prev.min(axis=0)))

if __name__=='__main__':
    started=perf_counter();result={}
    for t in (12,28):
        p,=patterns.load_patterns(keys={f'cubic_{t}'});labels(p,t);value=floor(t);assert value=={12:34,28:159}[t];result[t]={'holder_count':p.m,'incidence_sha256':p.incidence_sha256,'lower':value}
    (HERE/'cubic_floor.json').write_text(json.dumps({'literal_recurrence':result,'seconds':perf_counter()-started},indent=2)+'\n');print(result)
