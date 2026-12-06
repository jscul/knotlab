"""Balanced deletion with independently verifiable witnesses and integer lower bounds."""
from collections import deque
from heapq import heappop, heappush
from itertools import combinations
import json
from pathlib import Path
import subprocess
import tempfile

from weaves import bounds as weave_bounds

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ART = ROOT/'artifacts'/HERE.parent.name/HERE.name
DRAT = next((ROOT/'experiments/LUBIW-NATURAL-CERTIFIED-SEARCH-001A1').glob('*/vendor/extracted/usr/bin/drat-trim'))


def adjacency(n,knots):
    graph = [set() for _ in range(n)]
    for row in knots:
        for a,b in combinations(row,2):
            graph[a].add(b)
            graph[b].add(a)
    return tuple(tuple(sorted(row)) for row in graph)


def parts(graph,missing=()):
    allowed = bytearray([1])*len(graph)
    for u in missing:
        allowed[u] = 0
    out = []
    for u in range(len(graph)):
        if not allowed[u]:
            continue
        queue = [u]
        allowed[u] = 0
        for v in queue:
            for w in graph[v]:
                if allowed[w]:
                    allowed[w] = 0
                    queue.append(w)
        out.append(sorted(queue))
    return sorted(out,key=lambda group:(-len(group),group[0]))


def bfs_order(graph,source):
    order = [source]
    seen = bytearray(len(graph))
    seen[source] = 1
    for v in order:
        for w in graph[v]:
            if not seen[w]:
                seen[w] = 1
                order.append(w)
    return order


def greedy_order(graph,source):
    """Grow one connected group by the number of new neighbors a name would reach."""
    n = len(graph)
    used = bytearray(n)
    covered = bytearray(n)
    fresh = [len(row)+1 for row in graph]
    pending = [(fresh[source],source)]
    order = []
    while pending and len(order)<2*n//3:
        score,v = heappop(pending)
        if used[v] or score!=fresh[v]:
            continue
        used[v] = 1
        order.append(v)
        for z in (v,*graph[v]):
            if covered[z]:
                continue
            covered[z] = 1
            for w in (z,*graph[z]):
                fresh[w] -= 1
                if covered[w] and not used[w]:
                    heappush(pending,(fresh[w],w))
            if not used[z]:
                heappush(pending,(fresh[z],z))
    return order


def prefix_group(graph,order):
    n = len(graph)
    cap = 2*n//3
    touched = bytearray(n)
    best,cnt,best_size = n,0,0
    for i,v in enumerate(order[:cap],1):
        for w in (v,*graph[v]):
            if not touched[w]:
                touched[w] = 1
                cnt += 1
        erase = max(cnt-i,n-cap-i)
        if erase < best:
            best,best_size = erase,i
    return order[:best_size]


def separate_group(graph,group):
    n = len(graph)
    group = set(group)
    bound = 2*n//3
    assert len(group)<=bound
    remove = {v for u in group for v in graph[u] if v not in group}
    need = max(0,n-bound-len(group)-len(remove))
    if need:
        rest = (i for i in range(n) if i not in group and i not in remove)
        remove.update(next(rest) for _ in range(need))
    return tuple(sorted(remove))


def checked(graph,cut):
    assert len(set(cut))==len(cut)
    sizes = list(map(len,parts(graph,cut)))
    assert max(sizes,default=0)<=2*len(graph)//3 and sum(sizes)+len(cut)==len(graph)
    return sizes


def small_checks(graph,pairs,binary,is_null):
    n,m=len(graph),len(pairs)
    limit = 30_000_000 if is_null else 120_000_000
    per = n+2*m
    exhaustive = 1
    if n*per<=limit:
        exhaustive = 2
    if (1+n+n*(n-1)//2)*per<=limit:
        exhaustive = 3
    sources = n if n*per<=80_000_000 else min(n,192,max(1,80_000_000//per))
    header = f'{n} {m} {exhaustive} {sources}\n'
    data = header+''.join(f'{a} {b}\n' for a,b in pairs)
    return json.loads(subprocess.check_output([binary],input=data,text=True))


def copy_structure(names,knots):
    """Four obligatory removed physical meetings if enough copies remain untouched."""
    import networkx as nx
    contacts = [tuple(tuple(p) for p in name) for name in names]
    copies = 1+max(i for row in contacts for i,u in row)
    seen = set()
    for row in knots:
        common = set(contacts[row[0]])
        for v in row[1:]:
            common.intersection_update(contacts[v])
        assert len(common)==1 and len(row)==3
        seen.update(common)
    assert seen=={(i,u) for i in range(copies) for u in range(10)}
    internal = [set() for _ in range(copies)]
    joining = [set() for _ in range(copies)]
    size = [0]*copies
    for v,((i,u),(j,w)) in enumerate(contacts):
        size[i]+=1
        if i==j:
            internal[i].add(tuple(sorted((u,w))))
            continue
        size[j]+=1
        if j!=(i+1)%copies:
            i,j,u,w=j,i,w,u
        assert j==(i+1)%copies and (u,w) in ((2,0),(3,1))
        joining[i].add(v)
    assert all(len(r)==2 for r in joining) and all(r==internal[0] for r in internal)
    routes = nx.Graph()
    routes.add_edges_from(sorted(internal[0]))
    assert nx.is_connected(routes)
    routes.add_edges_from([('left',0),('left',1),(2,'right'),(3,'right')])
    paths = list(nx.edge_disjoint_paths(routes,'left','right'))
    assert len(paths)==2
    physical_paths = [[tuple(sorted(e)) for e in zip(p[1:-1],p[2:-1])] for p in paths]
    assert set(physical_paths[0]).isdisjoint(physical_paths[1])
    n = len(names)
    lower = 4 if n-6*max(size)>2*n//3 else 1
    return {'lower':lower,'copies':copies,'incident_names_per_copy':max(size),
            'route_positions':[p[1:-1] for p in paths]}, sorted(joining[0]|joining[copies//2])


def sat_probe(graph,pairs,k,max_conflicts):
    """A true assignment supplies deletions; an infeasible budget requires checked DRAT."""
    from pysat.card import CardEnc, EncType
    from pysat.formula import CNF, IDPool
    from pysat.solvers import Solver
    n = len(graph)
    cap = 2*n//3
    pool = IDPool(start_from=3*n+1)
    a,b,removed = [[offset*n+i+1 for i in range(n)] for offset in range(3)]
    clauses = CNF()
    for av,bv,dv in zip(a,b,removed,strict=True):
        clauses.extend([[av,bv,dv],[-av,-bv],[-dv,-av],[-dv,-bv]])
    clauses.append([-b[0]])  # swap the two survivor group labels when necessary
    for u,v in pairs:
        clauses.extend([[-a[u],-b[v]],[-b[u],-a[v]]])
    for lits,bound in ((a,cap),(b,cap),(removed,k)):
        clauses.extend(CardEnc.atmost(lits,bound=bound,vpool=pool,encoding=EncType.cardnetwrk).clauses)
    with Solver(name='g4',bootstrap_with=clauses.clauses,with_proof=True) as solver:
        solver.conf_budget(max_conflicts)
        result=solver.solve_limited()
        trace={'budget':k,'variables':clauses.nv,'clauses':len(clauses.clauses),
               'conflicts':solver.accum_stats()['conflicts']}
        if result is None:
            return trace|{'answer':'unknown'},None
        if result:
            true={v for v in solver.get_model() if v>0}
            cut=[i for i,d in enumerate(removed) if d in true]
            assert len(cut)<=k
            checked(graph,cut)
            return trace|{'answer':'feasible','witness_size':len(cut)},cut
        proof=solver.get_proof()
    with tempfile.TemporaryDirectory(prefix='splitting-d-proof-') as tmp:
        source=Path(tmp)/'decision.cnf'
        evidence=Path(tmp)/'decision.drat'
        clauses.to_file(source)
        evidence.write_text('\n'.join(proof)+'\n')
        verified=subprocess.run([str(DRAT),str(source),str(evidence),'-t','30'],capture_output=True,text=True)
        passed='s VERIFIED' in verified.stdout
        return trace|{'answer':'verified_infeasible' if passed else 'unverified',
                      'drat_lines':len(proof)},None


def measure(graph,knots,names,metadata,binary,is_null=False):
    n = len(graph)
    cap = 2*n//3
    all_pairs = [(u,v) for u,adj in enumerate(graph) for v in adj if u<v]
    receipt={}
    lower=1
    best=tuple(range(n-cap))
    route='remove enough names to fit the cap'
    def witness(cut,method):
        nonlocal best,route
        cut=tuple(sorted(cut))
        if len(cut)<len(best):
            checked(graph,cut)
            best,route=cut,method
    kind=metadata.get('kind')
    if not is_null and kind in ('weave_patch','closed_weave'):
        closed=kind=='closed_weave'
        shear=metadata['args'][1] if closed else 0
        receipt['section'],groups=weave_bounds(names,all_pairs,closed,shear)
        lower=max(lower,receipt['section']['lower'])
        for group in groups:
            witness(separate_group(graph,group),'section profile')
    if not is_null and kind=='expander_cycle':
        receipt['copies'],cut=copy_structure(names,knots)
        lower=max(lower,receipt['copies']['lower'])
        witness(cut,'two complete double joins')
    if lower<len(best):
        exact=small_checks(graph,all_pairs,binary,is_null)
        receipt['deletion_and_route_checks']=exact
        lower=max(lower,exact['single_search_lower'],exact['route_lower'])
        if exact['witness']:
            witness(exact['witness'],'exhaustive last deletion')
    if lower<len(best):
        seeds=[0,n//3,2*n//3,n-1,min(range(n),key=lambda i:len(graph[i]))]
        far=bfs_order(graph,0)[-1]
        seeds.extend([far,bfs_order(graph,far)[-1]])
        for seq in (list(range(n)),list(reversed(range(n)))):
            witness(separate_group(graph,prefix_group(graph,seq)),'physical name order')
        for seed in dict.fromkeys(seeds):
            order=bfs_order(graph,seed)
            for seq in (order,order[::-1],greedy_order(graph,seed)):
                witness(separate_group(graph,prefix_group(graph,seq)),'checked search group')
            if lower==len(best):
                break
    if lower<len(best) and n<=220:
        checks=[]
        tried=set()
        for j in range(4 if is_null else 8):
            high=len(best)-1
            candidates=[high,lower,(high+lower)//2] if j%3==0 else [lower,(high+lower)//2,high]
            candidates.extend(range(lower,high+1))
            budget=next((k for k in candidates if lower<=k<=high and k not in tried),None)
            if budget is None: break
            tried.add(budget)
            trace,cut=sat_probe(graph,all_pairs,budget,1500 if is_null else 8000)
            checks.append(trace)
            if cut is not None:
                witness(cut,'checked two-group assignment')
            elif trace['answer']=='verified_infeasible':
                lower=max(lower,budget+1)
        receipt['decisions']=checks
    assert lower<=len(best)
    return {'n':n,'co_knotted_pairs':len(all_pairs),'cap':cap,'lower':lower,'upper':len(best),
            'status':'exact' if lower==len(best) else 'certified_interval','deleted':list(best),
            'remaining_sizes':checked(graph,best),'witness_origin':route,'certificates':receipt}
