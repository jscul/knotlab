"""Read the alternate seed spellings, literal four-name separator tables, and the separate 1,280 roster."""
from collections import defaultdict,Counter
from functools import lru_cache
from hashlib import sha256
from heapq import heappop,heappush
from itertools import combinations,product
import json

from chain import HERE,ROOT,C,Words,lower_history,digest,native_paid,clauses,pin
from paid_tree import D,read
from pysat.solvers import Cadical195


def seed_spelling():
    path=C/'seed_orientation.json';rr=read(path);out={}
    for k,v in rr.items():
        steps=v['lower_steps']; seq=tuple(map(tuple,v['lower']));n=v['copies'];ref=read(C/f'depth{3 if n==2 else 5}.json') if n>1 else None
        base=ref['lower'] if ref else native_paid.bind(native_paid.DEFAULT)[1]
        physical,counts,centers=lower_history(seq,steps);assert v['shared_incident']==physical.incident[v['x']]
        m=v['comparison']['map_from_original'];assert sorted(m)==list(range(len(physical.incident))); remap={tuple(sorted(m[i]for i in q))for q in base}; old=sorted(remap-set(seq));new=sorted(set(seq)-remap)
        assert (not old)==v['comparison']['maps_whole_roster']==(not new);assert list(map(list,old))==v['comparison']['old_only'] and list(map(list,new))==v['comparison']['new_only']
        if n>1:assert seq[0]==(0,1,2) and seq[1]==(0,2,3) and v['separators'][0]['separator']==2
        out[k]={'legal':True,'original_roster_under_published_bijection':not old,'old_only':old,'new_only':new}
    return {'raw_sha256':sha256(path.read_bytes()).hexdigest(),'cases':out}


def separators(k):
    family=D/f'depth{k}';doc=read(C/f'depth{k}.json');base=tuple(map(tuple,doc['lower'])); r=read(family/f"node{len(doc['tree'])-1:02d}.json.gz")['receipt']['winner'];table=read(family/'pinned_separators.json');arms=r['paid']['literal'];hits=0
    expected={''.join(bytes_)for bytes_ in product('01',repeat=4) if len(set(bytes_[:3]))>1 and len({bytes_[0],bytes_[2],bytes_[3]})>1}
    assert len(expected)==10 and sorted(expected)==table['bridge_alone_allows']
    for sample in table['stages']:
        case=sample['intervention']; stage=(base if case=='initial_lower' else arms['intact']['stage'][:-1] if case=='actual_before_final' else arms[case]['stage']);assert digest(stage)==sample['physical_stage_sha256']
        with Cadical195(bootstrap_with=clauses(stage))as b:
            for i,record in enumerate(sample['separators']):
                s=doc['separators'][i]; coords=[4,s['exit'],s['separator'],s['entry']]; assert record['originals']==coords
                found={''.join(w) for w in product('01',repeat=4) if b.solve(assumptions=[pin(v,s)for v,s in zip(coords,w)])}
                assert found==expected==set(record['allowed_patterns']) and not record['additional_missing'];hits+=1
    return {'registered_stage_count':len(table['stages']),'separators':len(doc['separators']),'physical_quartet_tables':hits,'actual_given_words':sorted(expected)}


def supplies():
    family=next((ROOT/'artifacts/FIFTH-JOIN-TAIL-20261206-001B').glob('*E001*'));plan=read(family/'paid_plan.json'); mergedpath=family/'sources/w100-s00-n1280-merged-bank.json.gz';d=read(mergedpath);matches=read(family/'all_failed_routes.json.gz')
    base=tuple(map(tuple,d['base']));n=d['n'];rows=d['roles'];assert len(base)==1665 and n==1280 and sha256(mergedpath.read_bytes()).hexdigest()==read(family/'sources/w100-s00-n1280-merged-topology.json.gz')['original_bank']['sha256'];assert digest(base)==d['base_sha256']==matches['base_sha256']
    source=d['source_receipt'];full=read(ROOT/source['same_seed']);physical_rows=full['checkpoints']['1280']['base'];assert len(physical_rows)>=len(base) and tuple(map(tuple,physical_rows[:len(base)]))==base
    frame_ids=set();framed=[]
    for f in source['source_frames']:
        path=ROOT/f['bank'];assert sha256(path.read_bytes()).hexdigest()==f['bank_sha256'];slab=read(path); aliases=f['new_alias_offsets'];assert len(aliases)==len(slab['roles'])==f['physical_roles'];
        for ix,s in zip(aliases,slab['roles'],strict=True):assert rows[ix]==s
        framed.append([f['frame'],len(aliases)]);frame_ids.update(aliases)
    assert frame_ids==set(range(len(rows)))
    old=next((ROOT/'artifacts/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001D').glob('*/sources/w100-s00-n1280-merged-bank.json.gz'));oldrows=read(old)['roles'];permutation=source['four_frame_index_to_five_frame_index']; assert len(set(permutation))==len(oldrows) and all(rows[ix]==s for ix,s in zip(permutation,oldrows,strict=True))
    scopes=[];cs=[];private=defaultdict(int);cuts=defaultdict(int)
    for i,q in enumerate(rows):
        go=q['proof'];axes=set(dict(go['signed_original_pins'])); cc={v['lower_index']for v in go['cut_originals_hex']};assert len(cc)==8
        scopes.append(axes);cs.append(cc)
        for x in axes:private[x]|=1<<i
        for c in cc:cuts[c]|=1<<i
    units=[];upper=(1<<len(rows))-1
    for i,axes in enumerate(scopes):
        upper^=1<<i
        paid=upper
        for c in cs[i]:paid&=~cuts[c]
        for x in axes:
            options=paid&private[x]
            for y in axes-{x}:options&=~private[y]
            while options:
                z=options&(-options);units.append((i,z.bit_length()-1,x));options-=z
    controls=Words()
    for i,q in enumerate(base):
        if i:assert controls.offered(q,True)
        controls.add(q)
    @lru_cache(None)
    def shortest(a):
        d=[10**9]*n;d[a]=0;queue=[(0,a)]
        while queue:
            du,u=heappop(queue)
            if d[u]!=du:continue
            for v in controls.neighbors[u]:
                t=du+(controls.colors[v]-controls.colors[u])%3
                if t<d[v]:d[v]=t;heappush(queue,(t,v))
        return d
    certificates=set();gaps=Counter()
    for i,j,x,forward,back in matches['rows']:
        assert scopes[i]&scopes[j]=={x} and not cs[i]&cs[j];certificates.add((i,j,x))
        for left,right,(a,b,ds,dt,df) in ((i,j,forward),(j,i,back)):
            assert a in scopes[left]-{x} and b in scopes[right]-{x};assert [ds,dt,df]==[shortest(a)[b],shortest(a)[x],shortest(x)[b]];assert ds<dt+df;gaps[dt+df-ds]+=1
    assert len(units)==len(certificates)==len(matches['rows']) and set(units)==certificates and not plan['future_paid_cases']
    return {'source_sha256':sha256(mergedpath.read_bytes()).hexdigest(),'exact_five_file_source_and_aliases':framed,'all_earlier_ids_recovered':len(oldrows),'unique_physical_eight_cause_roles':len(rows),'new_eight_cause_roles':len(rows)-len(oldrows),'all_one_original_and_disjoint_causes':len(units),'directional_counterexamples_checked':2*len(units),'positive_shortcut_gaps':gaps,'new_fifth_payment_offers':0}

def serial_bijections(k):
    enrolled=read(C/f'depth{k}.json');n=enrolled['lower_names'];tree=enrolled['tree'];checked=[]
    def get(j):return read(D/f'depth{k}'/f'node{j:02d}.json.gz')
    for node in tree:
        if 'children' not in node:continue
        record=get(node['node']);receipt=record['receipt']['winner'];ultimate=receipt['paid']['literal']['intact']['stage']
        glob={int(key):v for key,v in record['global_to_local_grown'].items()}
        for serial in receipt['literal_serial_orders']:
            convert={i:i for i in range(n)};offset=0
            for side in serial['serial_order']:
                child=get(node['children'][side]);ren={int(key):v for key,v in child['global_to_local_grown'].items()}
                for key,v in ren.items():convert[glob[key]]=v+offset
                offset+=len(ren)
            convert[glob[node['output']]]=n+offset
            assert sorted(convert)==sorted(convert.values())==list(range(n+offset+1))
            raw={tuple(sorted(convert[x] for x in row)) for row in ultimate}
            assert raw==set(map(tuple,serial['whole_lower_replay']['stage']))
            checked.append([node['node'],serial['serial_order']])
    return checked


def minimal_controls():
    j=next((ROOT/'artifacts/GROWN-RECURSION-20261205-001J').glob('*/donors/group-0.json'))
    native=read(j)['base'];ids=[i for i,t in enumerate(native) if {2,9}<=set(t)]
    assert [native[i]for i in ids]==[[2,9,20],[2,9,22],[2,9,23]]
    out=[]
    for n,final in ((5,(2,3,4)),(4,(2,3,0))):
        rows=[(0,1,2),(0,1,3),final];states=[b for b in product((0,1),repeat=n) if all(len({b[v]for v in t})>1 for t in rows)];unwritten=[]
        for t in combinations(range(n),3):
            words={tuple(b[v]for v in t) for b in states};written=set(t) in [set(row) for row in rows]
            if written:assert len(words)==6
            elif len(words)<8:unwritten.append([t,sorted(''.join(map(str,v)) for v in set(product((0,1),repeat=3))-words)])
        assert unwritten==([[(0,1,4),['001','110']]] if n==5 else [])
        out.append({'number_of_names':n,'true_rows':rows,'whole_states':len(states),'unwritten_failures':unwritten})
    return {'J_source_sha256':sha256(j.read_bytes()).hexdigest(),'three_distinct_holders_of_2_and_9':ids,'paired_donor_controls':out}

if __name__=='__main__':
    print(json.dumps({'seed_spelling':seed_spelling(),'four_name_seam_tables':{k:separators(k)for k in (3,5)},
                      'both_true_serialisations_fix_all_originals_and_map_complete_rosters':{k:serial_bijections(k)for k in (3,5)},
                      'historical_and_minimal_controls':minimal_controls(),'last_1280_source':supplies()},indent=2))
