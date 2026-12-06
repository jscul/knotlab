"""Verify issued cuts using explicit knot vertices and an independent flow implementation."""

from argparse import ArgumentParser
from collections import deque
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import maximum_flow

from calibrate import flood
from fit_archives import census_path
from score_archive import FRAMES, HERE, OUT, inputs, prior, require, publish


def literal_table(source, left, right, *, measured_endpoints):
    fixed, = left&right
    left,right = left-{fixed},right-{fixed}
    hidden = set(range(source.n))-left-right-{fixed}
    allowed = (hidden|left|right) if measured_endpoints else hidden
    cap = len(hidden)+1
    high = 2*source.n+len(source.base)
    S,T = high,high+1
    starts = set(left) if measured_endpoints else set()
    ends = set(right) if measured_endpoints else set()
    arcs = []
    for u in allowed:
        arcs.append((2*u,2*u+1,1 if u in hidden else cap))
    for i,law in enumerate(source.base):
        held = set(law)
        knot = 2*source.n+i
        for u in held&allowed:
            arcs.append((2*u+1,knot,cap))
            arcs.append((knot,2*u,cap))
        if not measured_endpoints and held&left:
            starts |= held&allowed
        if not measured_endpoints and held&right:
            ends |= held&allowed
    arcs.extend((S,2*u,cap) for u in starts)
    arcs.extend((2*u+1,T,cap) for u in ends)
    a,b,c = zip(*arcs,strict=True)
    table = coo_matrix((c,(a,b)),shape=(high+2,high+2),dtype='int64').tocsr()
    return maximum_flow(table,S,T,method='dinic'),S,T,cap,starts,ends,allowed


def routes(solution,start,end):
    paths = []
    flow = solution.flow.tocoo()
    positive = {}
    for a,b,n in zip(flow.row,flow.col,flow.data,strict=True):
        if n>0:
            positive.setdefault(int(a),{})[int(b)] = int(n)
    for _ in range(solution.flow_value):
        q = deque((start,))
        prev = {start:None}
        while q and end not in prev:
            a = q.popleft()
            for b,count in positive.get(a,{}).items():
                if count>0 and b not in prev:
                    prev[b] = a
                    q.append(b)
        require(end in prev,'independent flow does not decompose into enough literal routes')
        route = [end]
        while route[-1]!=start:
            b = route[-1]
            a = prev[b]
            positive[a][b] -= 1
            route.append(a)
        paths.append(tuple(reversed(route)))
    return paths


def original(archive,cell):
    if cell=='d3-1-34':
        raw = archive.read(prior.RES_D/'referee/complete_34.json.gz')['source']
        return prior.Source(raw['roster'],raw['physical_name_for_original_index'])
    if cell=='d3-2-39':
        raw = archive.read(prior.ART_D/'group_distance_2_39.json.gz')
        return prior.Source(raw['base'],raw['source_receipt']['physical_name_for_original_index'])
    _,history,target,*_ = cell.split('-')
    source,_,_ = prior.old_draws(archive,int(history),target)
    return source


def retain_indices(shapes):
    amount = min(32,len(shapes))
    selected = {(2*j+1)*len(shapes)//(2*amount) for j in range(amount)}
    special = {}
    for i,row in enumerate(shapes):
        h,p = row['minimum_hidden'],row['protected_endpoints']
        if h<3 or not row['direct_measured_pairs_physical']:
            special.setdefault((h if h<3 else '3+',p if (p=='infinite' or p<3) else '3+'),i)
    return sorted(selected|set(special.values()))


def audit_one(source,row):
    recode = {v:i for i,v in enumerate(source.physical)}
    left,right = (set(map(recode.__getitem__,side)) for side in row['measured_physical'])
    removed = set(map(recode.__getitem__,row['minimum_separator_physical']))
    plain,S,T,_cap,starts,ends,keep = literal_table(source,left,right,measured_endpoints=False)
    require(int(plain.flow_value)==row['minimum_hidden']==len(removed) and removed<=keep and not (flood(source.base,keep-removed,starts)&ends),
            'independent knot-vertex count or named minimum hidden deletion failed')
    named_routes = routes(plain,S,T)
    using = set()
    for route in named_routes:
        internal = {u//2 for u in route[1:-1] if u<2*source.n}
        require(not using&internal,'the independent lower bound repeated a hidden original across routes')
        using.update(internal)
    protected,S,T,cap,starts,ends,keep = literal_table(source,left,right,measured_endpoints=True)
    direct = []
    r, = left&right
    for i,knot in enumerate(source.base):
        old = set(knot)-{r}
        if old&left and old&right:
            direct.append(i)
    score = int(protected.flow_value) if protected.flow_value<cap else 'infinite'
    require(score==row['protected_endpoints'] and direct==row['direct_measured_knot_rows0'],
            'independent protected-endpoint count or direct original knot failed')
    if score!='infinite':
        require(not (flood(source.base,keep-removed,starts)&ends),'the same named deletion does not separate protected endpoints')
    return {'hidden_minimum':row['minimum_hidden'],'protected_endpoints':score,'direct_rows':direct,
            'hidden_disjoint_route_certificates':[
                [['original',source.physical[u//2]] if u<2*source.n else ['knot_row0',u-2*source.n]
                 for u in route[1:-1] if u>=2*source.n or u%2==0] for route in named_routes]}


def main(seal):
    began = perf_counter()
    design,archive = inputs(seal)
    monitored = {}
    for cell in FRAMES:
        data,receipt = census_path(cell)
        source = original(archive,cell)
        values = data['results']['signature_inventory']
        indices = retain_indices(values)
        rows = [audit_one(source,values[i])|{'signature_index0':i} for i in indices]
        monitored[cell] = {'scope':'midpoint 32-or-fewer signatures, first for each occupied tiny or direct-free category',
                           'audit_count':len(rows),'sealed_count_file':receipt,'rows':rows}
    result = {'design_seal':design.seal,'archive_seal':archive.seal,'new_growth_proposals':0,'cases':monitored,
              'literal_knot_vertices':True,'independent_solver':'SciPy exact integer max flow',
              'source_sha256':archive.reads,'code_sha256':sha256((HERE/'check_cuts.py').read_bytes()).hexdigest(),
              'elapsed_s':perf_counter()-began}
    output = OUT/'audit.json.gz'
    print(json.dumps({'sha256':publish(output,result),'audited_signatures':sum(v['audit_count'] for v in monitored.values()),
                      'seconds':result['elapsed_s']},sort_keys=True),flush=True)


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--seal',required=True)
    main(parser.parse_args().seal)
