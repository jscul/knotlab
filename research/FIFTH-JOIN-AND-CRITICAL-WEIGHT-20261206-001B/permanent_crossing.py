"""One two-sided difference with fixed ordinary and logical memberships in every extension."""
from collections import deque
from hashlib import sha256
import gzip
import json
import sys

from bracket_run import B,HERE,ROOT,load_source,Roster,costs,distances,packed
from verify_membership import check_physical
sys.path.insert(0,str(ROOT/'research/ROUGH-WEAVE-20261206-001A'))
from accretion import Growth


def path(graph,a,b):
    todo=deque([a]);parent={a:None}
    while todo:
        x=todo.popleft()
        if x==b:break
        for y in sorted(graph[x]):
            if y not in parent:
                parent[y]=x;todo.append(y)
    chain=[b]
    while chain[-1]!=a:
        chain.append(parent[chain[-1]])
    return chain[::-1]


def main():
    w,t,n=3740,0,1024
    source,origin=load_source(w,t)
    g=Growth.replay(source)
    assert len(g.knots)==1921 and len(g.incident)==1024
    a=Roster(source);ds=costs(a)
    case=B/'cases'/'w3740_s00_n1024.json.gz'
    result=json.loads(gzip.decompress(case.read_bytes()))
    x=59;y=106
    plain=distances(a.graph,[x])
    assert plain==result['profiles'][str(x)]['steps']
    bs={x}|set(map(int,result['profiles'][str(x)]['witnesses']))
    ss={v for v,d in enumerate(plain) if d<=6}
    possible={v for v in range(n) if ds[x][v]+ds[v][x]<=15}
    assert possible==bs
    assert bs-ss=={y} and ss-bs=={0,2,4,5,6,11} and (len(bs),len(ss))==(100,105)
    cross=check_physical(w,t,n)
    assert cross['pair']==[x,y] and cross['permanently_certified']
    support=cross['support']
    sub=[]
    for i,v in enumerate(support):
        u=support[(i+1)%len(support)]
        sub.append([v,u,ds[v][u]])
    assert sum(z[2] for z in sub)==15
    tests={v:[plain[v],ds[x][v],ds[v][x]] for v in sorted(ss-bs)}
    assert all(v[0]==6 and sum(v[1:])==18 for v in tests.values())
    depth=min(plain[v] for v in a.boundary)
    assert depth==19 and plain[y]==7 and ds[x][y]==7 and ds[y][x]==8
    receipt=dict(source=origin,case_sha256=sha256(case.read_bytes()).hexdigest(),names=n,knots=len(source),
        fresh_writes=n-3,old_closings=len(source)-1-(n-3),legal_writes_replayed=len(source)-1,
        root=x,partner=y,root_depth=depth,step_seven_path=path(a.graph,x,y),
        possible_by_round_trip=len(possible),selvage_names=len(a.boundary),
        direct_seven_projection=cross,cyclic_arc_costs=sub,round_trip_to_partner=[ds[x][y],ds[y][x]],
        distinct_step6_names_outside_bond6_with_step_forward_backward=tests,
        distinct_bond6_names=sorted(bs),distinct_step6_names=sorted(ss),
        full_source_chronological_sha256=sha256(packed(source)).hexdigest())
    (HERE/'permanent_crossing.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__=='__main__':
    main()
