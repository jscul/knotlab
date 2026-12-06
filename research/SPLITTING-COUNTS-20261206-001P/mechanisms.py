"""Complete finite controls for the two terminal conventions, balance, and proof width."""
from itertools import combinations,product
from pathlib import Path
import json

import networkx as nx

HERE=Path(__file__).resolve().parent


def graph(knots):
    g=nx.Graph()
    for row in knots:g.add_edges_from(combinations(row,2))
    return g


def separating_cuts(g,left,right,allowed):
    allowed=sorted(allowed)
    def separated(cut):
        reduced=g.subgraph(set(g)-set(cut))
        return not any(set(k)&set(left) and set(k)&set(right) for k in nx.connected_components(reduced))
    for size in range(len(allowed)+1):
        good=[cs for cs in combinations(allowed,size) if separated(cs)]
        if good:return size,good[0]
    return None,None


def count_hidden(knots,left,right):
    E=set(left)|set(right);shared=set(left)&set(right)
    A=set(left)-shared;B=set(right)-shared
    G=graph(knots);G.remove_nodes_from(shared)
    hidden=set(G)-E; H=G.subgraph(hidden).copy()
    x='L';y='R';H.add_nodes_from((x,y))
    H.add_edges_from((x,h) for h in hidden if set(G[h])&A)
    H.add_edges_from((h,y) for h in hidden if set(G[h])&B)
    k,cut=separating_cuts(H,{x},{y},hidden)
    literal,sc=separating_cuts(G,A,B,hidden)
    direct=any(set(G[a])&B for a in A)
    assert (literal is None)==direct and (direct or literal==k)
    return {'hidden_count':k,'cut':cut,'direct':direct,'literal':literal,'literal_cut':sc}


def balance(g):
    n=len(g); T=2*n//3
    for k in range((n+2)//3+1):
        for cs in combinations(sorted(g),k):
            sizes=sorted(map(len,nx.connected_components(g.subgraph(set(g)-set(cs)))),reverse=True)
            if max(sizes,default=0)<=T:
                return k,cs,sizes
    raise AssertionError('universal deletion ceiling failed')


def complete(m):
    A=range(m);B=range(m,2*m);C=range(2*m,3*m); rows=list(product(A,B,C)); G=graph(rows)
    allwords=range(1<<(3*m))
    def val(word,row):
        return {word>>x&1 for x in row}
    allowed=[w for w in allwords if all(len(val(w,r))==2 for r in rows)]
    assert allowed
    for tri in combinations(range(3*m),3):
        table={tuple(w>>v&1 for v in tri) for w in allowed}
        assert len(table)==(6 if tri in rows else 8)
    t,kext,cs=balance(G)
    bags=[set(A)|set(B)|{v} for v in C]
    assert all(any(u in k and v in k for k in bags) for u,v in G.edges)
    assert max(map(len,bags))-1==min(dict(G.degree).values())==2*m and t==m
    # Both ternary signs belong to the actual written NAE. An all-zero written knot asks for these negative units.
    lit=tuple(v+1 for v in rows[0]); current=lit
    proof=[lit]
    for v in lit:
        unit=(-v,);assert v in current
        result=tuple(x for x in current if x!=v)
        proof.extend((unit,result));current=result
    assert proof[-1]==() and max(map(len,proof))==3
    return dict(tripartite_size=m,physical_names=len(G),written_knots=len(rows),complete_faithful_states=len(allowed),
                whole_roster_balance=t,balanced_cut=kext,remaining_component_sizes=cs,
                explicit_primal_treewidth=2*m,three_unit_refutation=proof)


def copies(j):
    # Supplied two-name pieces plus a common center, one ternary knot per copy.
    rows=[(0,2*i+1,2*i+2) for i in range(j)]
    G=graph(rows); k,cut,sizes=balance(G)
    assert k==1 and not nx.is_connected(G.subgraph(set(G)-{0}))
    prop=count_hidden(rows,{0,1},{0,3});assert prop['hidden_count']==0 and prop['literal']==0
    return dict(number_of_supplied_pieces=j,roster_size=len(G),balanced=k,example=cut,sizes=sizes,
                further_hidden_cut_after_conditioning_common_name=prop['hidden_count'])


def run():
    d=count_hidden([(0,1,2)],{0,1},{0,2});assert (d['hidden_count'],d['literal'])==(0,None)
    no=[tuple((w>>i)&1 for i in (1,2)) for w in range(8) if not (w&1) and 0<w<7]
    assert set(no)=={(0,1),(1,0),(1,1)}
    two=count_hidden([(0,1,3),(0,2,3),(0,1,4),(0,2,4)],{0,1},{0,2})
    assert two['hidden_count']==two['literal']==2
    direct_and_two=count_hidden([(0,1,2),(0,1,3),(0,2,3),(0,1,4),(0,2,4)],{0,1},{0,2})
    assert direct_and_two['hidden_count']==2 and direct_and_two['literal'] is None
    # A directly measured physical pair can still project fully when its third original is free.
    state=[w for w in range(8) if 0<w<7]
    assert len({(w&1,(w>>1)&1) for w in state})==4
    return {'one_direct_knot':d,'at_shared_zero_allowed':sorted(no),'two_independent_hidden_routes':two,
            'same_two_plus_direct':direct_and_two,'single_hub':[copies(j) for j in (2,3,8,16)],
            'wide_primal_easy_refutations':[complete(j) for j in (1,2,3)]}


if __name__=='__main__':
    result=run();(HERE/'mechanisms.json').write_text(json.dumps(result,indent=2)+'\n')
    print([(r['physical_names'],r['whole_roster_balance'],r['explicit_primal_treewidth']) for r in result['wide_primal_easy_refutations']])
