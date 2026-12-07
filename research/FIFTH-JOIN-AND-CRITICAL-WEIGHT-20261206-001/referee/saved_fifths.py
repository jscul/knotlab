"""Verify every fifth-level saved source occurrence and its two physical, directed bypasses."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
import gzip
import json
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

ROOT = Path(__file__).resolve().parents[3]
D = next((ROOT/'artifacts/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001D').glob('*E001*'))
EARLIER = ROOT/'research/ROUGH-CLOSING-WEIGHTS-20261206-001/referee/source_receipts'


def read(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix=='.gz' else data)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def bitset(values):
    return sum(1<<v for v in set(values))


def costs(base):
    colors={0:0,1:1,2:2}
    for row in base:
        new=set(row)-colors.keys()
        if new:
            assert len(new)==1
            colors[new.pop()]=3-sum(colors[v] for v in row if v in colors)
        assert {colors[v] for v in row}=={0,1,2}
    adj={(u,v):(colors[v]-colors[u])%3 for row in base for u in row for v in row if u!=v}
    a,b=zip(*adj)
    mat=csr_matrix((list(adj.values()),(a,b)),shape=(len(colors),len(colors)))
    return dijkstra(mat,return_predecessors=True),adj


def scan(top, earlier, failure_path):
    bank=ROOT/top['original_bank']['file']
    assert digest(bank)==top['original_bank']['sha256']
    source=read(bank)
    assert source['base_sha256']==top['base_sha256']==sha256(json.dumps(source['base'],separators=(',',':')).encode()).hexdigest()
    roles=source['roles']
    p_axes=[];p_cuts=[]
    for item in roles:
        p=item['proof']
        axes={v for v,_ in p['signed_original_pins']}
        cuts={r['lower_index'] for r in p['cut_originals_hex']}
        feeds={f['lower_index'] for branch in p['parents'] for j in branch['first_joins'] for f in j['feeds']}
        assert len(cuts)==8 and cuts==feeds
        p_axes.append(axes);p_cuts.append(cuts)
    assert len(roles)==top['old_eight_roles']==earlier['individual_roles']
    prior=Counter(earlier['census_by_exact_shortest_path_multiplicities'])
    typed=top['fourth_role_spellings']
    strong=prior['every_cheapest_both_ways']; total=strong+prior['some_cheapest_both_ways_only']
    assert len(typed)==total and not top['fourth_roles_outside_fixed_prefix']
    original=Counter(top['fourth_geometry'])
    assert (original['weak_forward'],original['weak_reverse'],original['strict_forward'],original['strict_reverse'])==tuple(prior[k] for k in ('some_L_to_R','some_R_to_L','every_L_to_R','every_R_to_L'))
    assert (original['one_measured_original'],original['one_original_and_disjoint_lower_causes'])==(earlier['exactly_one_shared'],earlier['sixteen_distinct'])
    measures=[];cuts=[];physical=[]
    known=None
    if typed:
        (d,pred),edges=costs(source['base'])
    for i,r in enumerate(typed):
        l,h=r['role_ids'];x=r['shared']
        assert l<h and p_axes[l]&p_axes[h]=={x} and not p_cuts[l]&p_cuts[h]
        public=p_axes[l]|p_axes[h]
        causes=p_cuts[l]|p_cuts[h]
        assert sorted(public)==r['axes'] and sorted(causes)==r['actual_cut_indices'] and len(causes)==16
        for s,t in ((l,h),(h,l)):
            a,b=np.ix_(sorted(p_axes[s]-{x}),sorted(p_axes[t]-{x}))
            assert np.all(d[a,b]==d[a,x]+d[x,b])
        physical.append((l,h))
        measures.append(bitset(public));cuts.append(bitset(causes))
        if [l,h]==top['known_fourth_role_ids']:
            assert known is None
            known=i
    assert physical==sorted(set(physical))
    assert sum(r['route_priority']==2 for r in typed)==strong
    assert all(r['route_priority'] in (2,3) for r in typed)
    data={'original_bank_sha256':digest(bank),'typed_eight_cause_roles':len(roles),
          'first_pair_counts':{'one_shared':earlier['exactly_one_shared'],'distinct_cuts':earlier['sixteen_distinct'],
                              'bilateral_weak':len(typed),'bilateral_strict':strong},
          'checked_with_distinct_physical_role_ids':len(physical)}
    # Direct quadratic comparison of the actual physical identities; independent of the group-by-shared census.
    singles=double=0
    known_single=known_double=0
    for i,left in enumerate(measures):
        for j in range(i+1,len(measures)):
            if (left & measures[j]).bit_count()==1:
                singles+=1
                includes=i==known or j==known
                known_single+=includes
                if not (cuts[i]&cuts[j]):
                    double+=1
                    known_double+=includes
    g=Counter(top['fifth_geometry'])
    assert (singles,double)==(g['one_measured_original'],g['one_original_and_disjoint_lower_causes'])
    data['second_pair_counts']={'one_shared':singles,'distinct_cuts':double,'one_shared_with_known_paid':known_single,
                               'distinct_cuts_with_known_paid':known_double}
    if not double:
        assert g['both_directions']==g['weak_forward']==g['weak_reverse']==0
        return data
    report=read(failure_path); assert digest(failure_path.parent/'w100-n320-topology.json.gz')==report['source_topology_sha256']
    assert (len(report['rows']),report['one_shared_before_cut_requirements'],report['with_paid_W_only_shared'],report['with_paid_W_and_32_distinct_causes'])==(double,singles,known_single,known_double)
    @lru_cache(None)
    def actual_cost_path(a,b):
        path=[b]
        while path[-1]!=a:
            path.append(int(pred[a,path[-1]]))
            assert len(path)<=len(d) and path[-1]>=0
        path=path[::-1]
        assert sum(edges[u,v] for u,v in zip(path,path[1:]))==d[a,b]
        return path
    pairs=set()
    gap=Counter()
    for x,i,j,named,fwd,rev in report['rows']:
        assert i<j and (i,j) not in pairs and measures[i]&measures[j]==1<<x and not cuts[i]&cuts[j]
        assert named==(i==known or j==known)
        pairs.add((i,j))
        delta=[]
        examples=[]
        for first,second,(u,v,h,via) in ((i,j,fwd),(j,i,rev)):
            assert u!=x and v!=x and 1<<u & measures[first] and 1<<v & measures[second]
            assert d[u,v]==h<via==d[u,x]+d[x,v]
            path=actual_cost_path(u,v)
            assert x not in path
            delta.append(via-h)
            examples.append({'from':u,'to':v,'physical_path':path,'cost':h,'via_shared_cost':via})
        gap[tuple(delta)]+=1
        if named:
            data['known_paid_fifth_pair']={'original':x,'prospective_fourth_pair_ids':[physical[i],physical[j]],'bypasses':examples}
    assert len(pairs)==double
    assert g['both_directions']==g['weak_forward']==g['weak_reverse']==0
    data['bidirectional_failures']={'physical_pairs':len(pairs),'signed_directed_costs_checked':2*len(pairs),
                    'distinct_reconstructed_path_endpoints':actual_cost_path.cache_info().currsize,
                    'cost_gaps_ab_ba':{str(k):v for k,v in sorted(gap.items())},
                    'physical_bypass_list_sha256':digest(failure_path)}
    return data


def main():
    saved=D/'saved_paid.json'
    head=read(saved)
    result={}
    for frame in head['frames']:
        path=ROOT/frame['path']
        assert digest(path)==frame['sha256']
        top=read(path)
        case=path.name[:-len('-topology.json.gz')]
        e,=read(EARLIER/(case+'.json'))
        q=scan(top,e,path.with_name('w100-n320-route-failures.json.gz'))
        assert top['fourth_geometry']==frame['fourth_geometry'] and top['fifth_geometry']==frame['fifth_geometry']
        result[case]={'source_sha256':digest(path),**q}
    assert len(result)==9 and not head['future_paid_cases'] and head['outside_paid_cap']==0
    return {'saved_index_sha256':digest(saved),'checked_banks':result}
if __name__=='__main__':
    print(json.dumps(main(),indent=2))
