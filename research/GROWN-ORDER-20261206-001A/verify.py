"""Audit each literal history and prove endpoint absence by incidence comparison."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
from itertools import combinations,product
import json
from pathlib import Path
from struct import iter_unpack
from time import perf_counter

import networkx as nx
from pysat.solvers import Glucose4


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
FRESH=-1
SEED=(0,1,2)
LANGUAGE=ROOT/'research/GROWN-ORDER-20261206-001/language/active_language.json.gz'
SOURCE=ROOT/'research/READ-PAIRS-20261206-001A/results/sources.json.gz'
PREVIOUS=ROOT/'research/WEAVE-MEMORY-20261206-001/referee/physical.py'


def read(path):
    with gzip.open(path,'rt',encoding='utf-8') as f:
        return json.load(f)


def hash_bytes(path):
    return sha256(path.read_bytes()).hexdigest()


def roster_hash(rows):
    return sha256(json.dumps(rows,separators=(',',':')).encode('ascii')).hexdigest()


def imported(path):
    spec=spec_from_file_location('grown_order_prior_physical',path)
    module=module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PHYSICAL=imported(PREVIOUS)


def local(rows,payer):
    names=set(payer)
    for _ in range(10):
        expanded={v for t in rows if names.intersection(t) for v in t}
        if expanded==names:
            break
        names=expanded
    return tuple(t for t in rows if names.issuperset(t))


def pairs(rows):
    linked=defaultdict(set)
    for t in rows:
        for p in combinations(t,2):
            linked[p].add(t)
    return linked


def third(row,p):
    v, = set(row)-set(p)
    return v


def mapped_local(a,p,b,q,old):
    """Compare actual rooted incidences while carrying a distinct old target."""
    left,right=pairs(a),pairs(b)
    first,=left[p]
    other,=right[q]
    u,v=p
    for orientation in (q,q[::-1]):
        x,y=orientation
        through={u:x,v:y,third(first,p):third(other,q)}
        pending=[(first,other)]
        checked=set()
        good=True
        while pending and good:
            f,g=pending.pop()
            if f in checked:
                continue
            checked.add(f)
            for link in combinations(f,2):
                projected=tuple(sorted(through[v] for v in link))
                aa=left[link]-{f}
                bb=right[projected]-{g}
                if len(aa)!=len(bb):
                    good=False
                    break
                if aa:
                    h,=aa; j,=bb
                    i=third(h,link)
                    k=third(j,projected)
                    if through.setdefault(i,k)!=k:
                        good=False
                        break
                    pending.append((h,j))
        if good and len(checked)==len(a)==len(b) and len(set(through.values()))==len(through):
            if {tuple(sorted(through[i] for i in t)) for t in a}==set(b):
                if old is None or through[old[0]]==old[1]:
                    return through
    # The finite views used as donors are pair-linked in the observed trace.
    # A separate complete exact path covers any disconnected rooted view.
    p_mark,q_mark=(None,None) if old is None else old
    dictionary=nx.algorithms.isomorphism.GraphMatcher(graph(a,p,p_mark),graph(b,q,q_mark),node_match=lambda x,y:x==y)
    if dictionary.is_isomorphic():
        return {i[1]:j[1] for i,j in dictionary.mapping.items() if i[0]=='name'}
    return None


def graph(rows,payer=(),letter=None):
    g=nx.Graph()
    for j,row in enumerate(rows):
        k=('knot',j)
        g.add_node(k,kind='knot')
        for v in row:
            m=('name',v)
            tag='third' if v==letter else 'payer' if v in payer else 'name'
            g.add_node(m,kind=tag)
            g.add_edge(k,m)
    return g


def exact_refinement(g):
    labels={v:g.nodes[v]['kind'] for v in g}
    words=[]
    for _ in range(8):
        sig={v:(labels[v],tuple(sorted(labels[w] for w in g[v]))) for v in g}
        count=tuple(sorted(Counter(sig.values()).items()))
        words.append(count)
        ids={k:i for i,(k,_) in enumerate(count)}
        labels={v:ids[key] for v,key in sig.items()}
    return tuple(words)


@cache
def source_rosters():
    all_frames={}
    rows=(SEED,)
    for stage in read(SOURCE)['frames']['uniform']:
        assert len(rows)==stage['written']
        all_frames[len(rows)]=(rows,stage['labelled_offers'])
        if stage['next_reference_write'] is not None:
            rows=tuple(sorted((*rows,tuple(stage['next_reference_write'][1]))))
    return all_frames


@cache
def bound_views():
    menu=read(LANGUAGE)['allowed_third_images']
    groups=defaultdict(list)
    for hex_,effect in menu.items():
        shapes=[v[0] for v in iter_unpack('>H',bytes.fromhex(hex_))]
        rows=tuple(zip(shapes[1::3],shapes[2::3],shapes[3::3],strict=True))
        assert len(set(v for t in rows for v in t))==shapes[0]
        g=graph(rows,(0,1))
        groups[exact_refinement(g)].append((g,hex_,effect[0]))
    return groups,len(menu)


def lookup_absence(rows,payers):
    groups,total=bound_views()
    tested=[]
    for p in payers:
        view=local(rows,p)
        shown=graph(view,p)
        nearby=groups.get(exact_refinement(shown),[])
        for control,key,_ in nearby:
            test=nx.algorithms.isomorphism.GraphMatcher(shown,control,node_match=lambda x,y:x==y)
            assert not test.is_isomorphic(), (p,key,'Found a live action at allegedly terminal roster')
        tested.append({'payer':p,'refinement_exclusions':total-len(nearby),'exact_isomorphism_exclusions':len(nearby),
                       'view_names':len({v for t in view for v in t}),'view_knots':len(view)})
    return tested


def structural(rows):
    result=PHYSICAL.structure(rows)
    assert result is not None
    border,closed,open_,degs=result
    assert len(degs)-len(border)+len(rows)==1
    assert all((degs[v]==6)==(v in closed) and degs[v]<=6 for v in degs)
    payers=sorted(p for p,at in border.items() if len(at)==1)
    graph_={v:set() for v in degs}
    for a,b in border:
        graph_[a].add(b);graph_[b].add(a)
    triangles={(a,b,c) for a,b in border for c in graph_[a]&graph_[b] if c>b}
    assert triangles==set(rows)
    return payers, len(closed)


def sat_checks(rows,terminal):
    amount=max(v for t in rows for v in t)+1
    laws=set(rows)
    selected=set(laws)
    if terminal:
        # Deterministically stress unwritten projections in addition to all
        # written ones. The constructive whole gate covers all other triples.
        selected.update(t for t in combinations(range(amount),3)
                        if (t[0]*2489+t[1]*739+t[2]*997)%1291==0)
    wanted=lambda t,w: t not in laws or len(set(w))>1
    def admits(triple,word,solver):
        return solver.solve(assumptions=[(v+1)*(2*p-1) for v,p in zip(triple,word,strict=True)])
    clauses=[[sign*(v+1) for v in t] for t in rows for sign in (-1,1)]
    with Glucose4(bootstrap_with=clauses) as solver:
        for t in sorted(selected):
            for word in product((0,1),repeat=3):
                assert admits(t,word,solver)==wanted(t,word)
    return {'written_exact':len(laws),'unwritten_sampled_exact':len(selected-laws),'signed_sat_calls':8*len(selected)}


def verify_action(rows,action):
    payer=tuple(action['payer']); write=tuple(action['written_knot']); value=action['third']
    assert list(payer)==sorted(payer)
    payers,_=structural(rows)
    assert payer in payers
    assert value==FRESH or value not in payer
    fresh=max(i for t in rows for i in t)+1
    assert set(write)==set(payer)|{fresh if value==FRESH else value}
    assert write not in rows
    source,key,source_pair,_=action['active_view_source']
    assert source=='archived_uniform'
    source_rows,menu=source_rosters()[key]
    source_payer=tuple(source_pair)
    target, = [j for p,j,_,_ in menu if tuple(p)==source_payer]
    assert (target==FRESH)==(value==FRESH)
    iso=mapped_local(local(rows,payer),payer,local(source_rows,source_payer),source_payer,
                     None if value==FRESH else (value,target))
    assert iso is not None
    result=tuple(sorted((*rows,write)))
    structural(result)
    if 'branch_roster_sha256' in action:
        assert roster_hash(result)==action['branch_roster_sha256']
    return result


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--science',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    started=perf_counter()
    data=read(args.science)
    assert data['complete_active_language'] and hash_bytes(LANGUAGE) in data['inputs'].values()
    all_results={}
    for fork in data['four_children']:
        base=tuple(map(tuple,fork['common_rows']))
        assert roster_hash(base)==fork['common_roster_sha256']
        assert source_rosters()[len(base)][0]==base
        labelled=[]
        for i,run in enumerate(fork['oldest_schedules']):
            ro=base
            for a in run['history']:
                ro=verify_action(ro,a)
            gate=run['whole_gate']
            assert gate['knots']==len(ro) and roster_hash(ro)==run['last_roster_sha256']
            payers,closed=structural(ro)
            assert run['stop']=='all_depth_terminal'
            assert not PHYSICAL.develop(ro)
            tested=lookup_absence(ro,payers)
            assert len(tested)==gate['singly_held']
            labelled.append({'side':i,'written':len(ro),'names':gate['names'],'closed_at_six':closed,
                             'literal_paid_writes':len(run['history']),'all_depth_payer_exclusions':tested,
                             'sat':sat_checks(ro,True),'development_injective':True})
            print(fork['case'],i,len(ro),len(payers),flush=True)
        all_results[fork['case']]=labelled
    out={'source_sha256':hash_bytes(SOURCE),'language_sha256':hash_bytes(LANGUAGE),
         'producer_sha256':hash_bytes(args.science),'all_depth_endpoints':all_results,'wall_seconds':perf_counter()-started}
    args.out.write_text(json.dumps(out,indent=2)+'\n')
    print(args.out,hash_bytes(args.out),out['wall_seconds'])


if __name__=='__main__':
    main()
