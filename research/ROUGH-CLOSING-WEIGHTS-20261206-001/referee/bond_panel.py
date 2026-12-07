"""Read all finite bond-ball receipts and reconstruct the full binary relations on their 12-name inputs."""

import argparse
from collections import Counter, defaultdict
from functools import cache
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

import numpy as np
from pysat.solvers import Minisat22
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import shortest_path

ROOT=Path(__file__).resolve().parents[3]
A=next((ROOT/'artifacts/ROUGH-CLOSING-WEIGHTS-20261206-001A').glob('*E001*'))/'prefixes'
B=next((ROOT/'artifacts/ROUGH-CLOSING-WEIGHTS-20261206-001B').glob('*E001*'))


@cache
def read_prefix(name):
    return json.loads(gzip.decompress((A/name).read_bytes()))['knots']


def whole_binary_bonds(rows,n):
    assignments=1<<n
    all_states=(1<<assignments)-1
    one=[]
    for v in range(n):
        width=1<<v
        zero=all_states//((1<<width)+1)
        one.append(all_states^zero)
    allowed=all_states
    for a,b,c in rows:
        allowed &= (one[a]|one[b]|one[c]) & (all_states^(one[a]&one[b]&one[c]))
    projections=[None]*(1<<n)
    full=len(projections)-1
    projections[full]=allowed
    for m in range(full-1,-1,-1):
        bit=(~m)&(m+1)
        v=bit.bit_length()-1
        prior=projections[m|bit]
        projections[m]=prior | ((prior&(all_states^one[v]))<<bit) | ((prior&one[v])>>bit)
    answer=set()
    for m,g in enumerate(projections):
        if g != all_states and all(projections[m^(1<<v)]==all_states for v in range(n) if m&(1<<v)):
            answer.add(tuple(v for v in range(n) if m&(1<<v)))
    return allowed.bit_count(),answer


def literal_support(rows, names):
    clauses=[[s*(v+1) for v in t] for s in (1,-1) for t in rows]
    with Minisat22(bootstrap_with=clauses) as sat:
        words=[q for q in product((0,1),repeat=len(names)) if sat.solve(assumptions=[(v+1)*(1 if b else -1) for v,b in zip(names,q)])]
    assert 0<len(words)<1<<len(names)
    for i in range(len(names)):
        assert len({w[:i]+w[i+1:] for w in words}) == 1<<(len(names)-1)
    return len(words)


def run(first_only=False):
    index=json.loads((B/'index.json').read_bytes())['cases']
    counts=Counter(); unbonded=Counter(); shortcuts=[]; ages=defaultdict(Counter)
    small_states=small_sets=0
    for c in index[:1] if first_only else index:
        f=B/'cases'/c['file']; raw=f.read_bytes()
        assert sha256(raw).hexdigest()==c['sha256']
        j=json.loads(gzip.decompress(raw));n=j['names']; weight=j['weight_hundredths'];maxr=j['exact_through_bond_radius']
        tape=read_prefix(j['source']['file'])
        at=next(i+1 for i,t in enumerate(tape) if n-1 in t)
        rows=tape[:at]
        assert len(rows)==j['knots'] and sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest()==j['prefix_sha256']
        arities=defaultdict(list)
        for support in j['supports']:
            arities[len(support)].append(support)
        assert {tuple(s) for s in arities[3]}==set(map(tuple,rows))
        assert {str(k):len(v) for k,v in arities.items()}==j['support_counts']
        assert (n in (12,20)) == j['all_supports_exhausted'] and not j['top_radius_timed_out']
        if n==12:
            states,exact=whole_binary_bonds(rows,n)
            assert exact==set(map(tuple,j['supports'])) and states==j['checks']['whole_allowed_states']
            small_states+=1<<n;small_sets+=len(exact)
        held=Counter(p for t in rows for p in combinations(t,2))
        boundary=sorted({v for p,cnt in held.items() if cnt==1 for v in p})
        assert boundary==j['selvage_names']
        bonds=np.full((n,n),255,dtype=np.uint8)
        np.fill_diagonal(bonds,0)
        for k in sorted(arities,reverse=True):
            arr=np.asarray(arities[k])
            for i,h in combinations(range(k),2):
                bonds[arr[:,i],arr[:,h]]=k-1
                bonds[arr[:,h],arr[:,i]]=k-1
        ix=np.triu_indices(n,k=1)
        assert bonds[ix].tobytes()==bytes.fromhex(j['pair_table_hex'])
        first, second=zip(*held)
        g=csr_matrix((np.ones(len(held),dtype=np.uint8),(first,second)),shape=(n,n))
        steps=shortest_path(g,method='D',directed=False,unweighted=True).astype(np.int16)
        depth=steps[:,boundary].min(axis=1)
        profiles=j['root_profiles']
        assert all(d==r['distance_to_selvage'] for d,r in zip(depth,profiles))
        for r in range(maxr+1):
            bb,ss=bonds<=r,steps<=r
            for key,truth in [('bond',bb),('step',ss),('bond_outside_step',bb & ~ss),('step_outside_bond',ss & ~bb)]:
                assert np.array_equal(truth.sum(axis=1),[p[key][r] for p in profiles])
        assert np.array_equal(bonds<=2,steps<=1)
        if n in (12,20):
            unbonded[n]+=int((bonds[ix]==255).sum())
        if n==64:
            for x,y in zip(*np.where(np.triu((bonds<=5)&(steps>5),k=1))):
                s=next(v for v in arities[6] if x in v and y in v)
                shortcuts.append({'weight':weight,'tape':j['tape'],'x':int(x),'y':int(y),'steps':int(steps[x,y]),
                                  'bond':int(bonds[x,y]),'six_measured_names':s,'extendible_six_words':literal_support(rows,s)})
        counts[n]+=1
        for key,value in [('root_observations',n),('pair_observations',len(ix[0])),('emitted_minimal_supports',len(j['supports']))]:
            ages[n][key]+=value
    return {'recomputed_cases_by_names':counts,'coverage_counts':ages,'whole_state_inputs_at_12':small_states,
            'minimal_supports_from_whole_state_tables_at_12':small_sets,'unbonded_pair_occurrences':unbonded,
            'six_name_pairs_with_bond_five_and_more_than_five_steps':shortcuts}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--first-only',action='store_true')
    print(json.dumps(run(p.parse_args().first_only),indent=2))
