"""An explicit formula on at most two hidden names, then a native-law supplied-copy control."""
from collections import Counter
from itertools import combinations, product
from hashlib import sha256
from pathlib import Path
import gzip,json,sys
import networkx as nx
from pysat.solvers import Minisat22

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];BC=next((ROOT/'experiments/SPLITTING-COUNTS-20261206-001B').iterdir());sys.path.insert(0,str(BC));from splitting import Lower,mask

def five():
    roles=[];T=set(range(5)); knots=list(combinations(range(5),3));out=Counter()
    for colors in product((0,1,2),repeat=4):
        L={v+1 for v,c in enumerate(colors) if c==1};R={v+1 for v,c in enumerate(colors) if c==2}
        if L and R:roles.append((L,R))
    for flags in range(1<<10):
        rows=[k for i,k in enumerate(knots) if (flags>>i)&1]; checker=Lower(rows,5);adj={v:set() for v in T}
        for row in rows:
            for a,b in combinations(row,2):adj[a].add(b);adj[b].add(a)
        for L,R in roles:
            H=T-{0}-L-R; A={h for h in H if adj[h]&L}; B={h for h in H if adj[h]&R};direct=any(adj[v]&R for v in L)
            expected=len(A&B)+int(any(adj[a]&(B-A) for a in A-B)); signature=checker.split(mask(L|{0}),mask(R|{0}));
            assert signature.hidden==expected and signature.protected==(None if direct else expected)
            out[str((expected,'infinite' if direct else expected))]+=1
    assert sum(out.values())==51200;return out

def controls():
    pp,=list((ROOT/'artifacts/GROWN-LOWER-SUPPLY-20261206-001B').rglob('screen-seek-paired-positive-fixture-first-signed-CC.json.gz'));qq=ROOT/'research/GROWN-LOWER-SUPPLY-20261206-001Q/paid_check/bridge.json';p=json.loads(gzip.decompress(pp.read_bytes()));q=json.loads(qq.read_bytes()); L0,R0=[{v for v,b in side['original_pins']} for side in p['passing_candidates'][0]['parents']];r,=L0&R0;assert r==11 and q['bridge']==[11,21,47]; measured=sorted(L0|R0);L,R=L0-{r},R0-{r};H=set(range(p['n']))-set(measured);results=[]
    for added in ([],[q['bridge']]):
        rows=p['base']+added;g=nx.Graph();g.add_edges_from(pair for k in rows for pair in combinations(k,2)); assert not any(set(g[u])&R for u in L)
        reduced=g.subgraph(H).copy();A,B='left','right';reduced.add_nodes_from((A,B));reduced.add_edges_from((A,h) for h in H if set(g[h])&L);reduced.add_edges_from((B,h) for h in H if set(g[h])&R)
        if nx.has_path(reduced,A,B):
            path=nx.shortest_path(reduced,A,B)[1:-1];keys=[v for v in H if not nx.has_path(reduced.subgraph(set(reduced)-{v}),A,B)];assert keys
        else:path=[];keys=[]
        with Minisat22(bootstrap_with=[[s*(v+1) for v in k] for k in rows for s in (1,-1)]) as b:
            free=sum(b.solve(assumptions=[s*(v+1) for s,v in zip(word,measured)]) for word in product((1,-1),repeat=len(measured)))
        results.append({'extra_knot':added,'single_deletions':sorted(keys),'shortest_hidden_route':path,'hidden_and_protected':int(bool(path)),'open_original_words':free})
    assert [(r['hidden_and_protected'],r['open_original_words']) for r in results]==[(0,2048),(1,2048)]
    return {'intact_archive_sha256':sha256(pp.read_bytes()).hexdigest(),'paid_write_sha256':sha256(qq.read_bytes()).hexdigest(),'measured':measured,'cases':results}

if __name__=='__main__':
    results={'all_five_name_nominal_carriers':five(),'paid_supplied_copies':controls()};(HERE/'small.json').write_text(json.dumps(results,indent=2)+'\n');print(results['paid_supplied_copies']['cases'])
