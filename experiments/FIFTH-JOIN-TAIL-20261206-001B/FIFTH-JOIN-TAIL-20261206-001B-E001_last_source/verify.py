"""Replay rank weighting, literal witnesses and each failed route independently."""

from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from heapq import heappop, heappush
from itertools import permutations
from random import Random
from time import perf_counter
import json
import sys

from source import KNOWN_BASE, OUT, ROOT, TARGET, file_sha, read, save
from merge import COMBINED, COMBINED_TOPOLOGY, MERGED, NEW_BANK, PAID_PLAN
import numpy as np


def rank_replay(bank, roles):
    key = 'FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001D|large-bank|' + TARGET
    def random_for(suffix):
        return Random(int.from_bytes(sha256((key+'|'+suffix).encode('ascii')).digest(),'big'))
    bins = bank['signed_public_group_sizes']
    assert bins == sorted(bins)
    total = sum(size for _, _, size in bins)
    assert total == bank['exact_structural_supply']['raw_eight_distinct']
    trace = sha256()
    seen, expected = set(), {r['first_structural_rank']:r for r in roles}
    assert len(expected) == len(roles)
    copies, first = defaultdict(Counter), {}
    phase_totals = Counter()
    def record(rank, phase):
        trace.update(rank.to_bytes(8,'little'))
        phase_totals[phase] += 1
        if rank in expected:
            first.setdefault(rank,sum(phase_totals.values()))
            copies[rank][phase] += 1
        seen.add(rank)
    nominal = random_for('nominal')
    for _ in range(250000):
        record(nominal.randrange(total),'nominal')
    offset=0
    for x,sign,size in bins:
        rng=random_for(f'public|{x},{sign}')
        for j in range(min(256,size)):
            record(offset+(j if size<=256 else rng.randrange(size)),'public')
        offset+=size
    for rank,role in expected.items():
        assert dict(copies[rank])==role['slot_multiplicity']
        assert first[rank]==role['proof']['rank']
    assert trace.hexdigest()==bank['rank_digest_little_endian_uint64_each_draw']
    assert len(seen)==bank['unweighted_distinct_nominal_ranks_read']
    assert all(bank['counters'][phase]['slots']==count for phase,count in phase_totals.items())
    return {'structural_ranks':total,'draws':phase_totals,'unique_addresses':len(seen),
            'all_draws_sha256':trace.hexdigest(),'positive_addresses_with_identical_first_and_weight':len(expected)}


def witness_replay(base, n, roles):
    full=(1<<n)-1
    expected, references = {}, Counter()
    def add_pair(words, cut, zero, one):
        state, other = (int(v,16) for v in words)
        assert state^other == full and not zero & state and one & state == one
        # If a state is used after two different omissions, it satisfies every knot.
        if state in expected and expected[state]!=cut:
            expected[state]=None
        else:
            expected[state]=cut
        references['intact' if cut is None else 'one_omitted']+=2
    for row in roles:
        p=row['proof']
        signed=p['signed_original_pins']
        zero,one=(sum(1<<v for v,b in signed if b==sign) for sign in (0,1))
        word=''.join(str(b) for _,b in signed)
        assert p['signed_original_words']==[word,word.translate(str.maketrans('01','10'))]
        assert p['original_projection']['status']=='full' and p['original_projection']['axes']==[v for v,_ in signed]
        add_pair(p['complete_originals_hex'],None,zero,one)
        assert len(p['cut_originals_hex'])==len({s['lower_index'] for s in p['cut_originals_hex']})==8
        for i,note in enumerate(p['cut_originals_hex']):
            parent=p['parents'][i//4]
            leaf=parent['first_joins'][(i//2)%2]
            k=i%2
            assert note['lower_index']==leaf['feeds'][k]['lower_index']
            z,o=zero,one
            if parent['family']=='C':
                z |= 1<<leaf['feeds'][k]['hidden']
                o |= 1<<leaf['feeds'][1-k]['hidden']
            add_pair(note['states_hex'],note['lower_index'],z,o)
        extra=p['older_A_closing_intact_sensitivity']
        if extra['compatible']:
            z,o=zero,one
            for v,bit in extra['required_replaced_original_values']:
                if bit: o |= 1<<v
                else: z |= 1<<v
            add_pair(extra['originals_hex'],None,z,o)
    # Exhaustively check every physical knot in every unique certificate state.
    writes=np.asarray(base)
    states=list(expected)
    width=(n+7)//8
    for i in range(0,len(states),128):
        group=states[i:i+128]
        data=b''.join(state.to_bytes(width,'little') for state in group)
        b=np.unpackbits(np.frombuffer(data,dtype=np.uint8).reshape(len(group),width),axis=1,bitorder='little')
        pairs=b[:,writes[:,0]]==b[:,writes[:,1]]
        equal=pairs & (b[:,writes[:,0]]==b[:,writes[:,2]])
        for j in range(len(group)):
            violations=np.flatnonzero(equal[j]).tolist()
            assert not violations or violations==[expected[group[j]]]
    return {'physical_roles':len(roles),'knots_per_state':len(base),'all_recorded_signs':references,
            'distinct_canonical_states_checked':len(expected)}


def physical_identity(proof):
    fields=('family','replaced_original','original_pins','old_original_pins','first_joins')
    items=[proof['shared_public'],proof['relative_sign'],proof['signed_original_pins'],
           [[p[k] for k in fields] for p in proof['parents']]]
    return sha256(json.dumps(items,separators=(',',':')).encode('ascii')).hexdigest()


def independent_costs(base):
    colors={v:k for k,v in enumerate(base[0])}
    neighbours=defaultdict(dict)
    for k in base:
        fresh=[v for v in k if v not in colors]
        if fresh:
            v,=fresh
            color,={0,1,2}-{colors[u] for u in k if u!=v}
            colors[v]=color
        assert {colors[v] for v in k}=={0,1,2}
        for u,v in permutations(k,2):
            neighbours[u][v]=(colors[v]-colors[u])%3
    @lru_cache(None)
    def costs(start):
        queue=[(0,start)]
        result={start:0}
        while queue:
            cost,u=heappop(queue)
            if result[u]!=cost:
                continue
            for v,step in neighbours[u].items():
                new=cost+step
                if new<result.get(v,10**9):
                    result[v]=new
                    heappush(queue,(new,v))
        assert len(result)==len(colors)
        return result
    return costs


def failed_routes(base, panels, fresh, expected, cap=None):
    members=defaultdict(int)
    cuts=defaultdict(int)
    for i,(names,original) in enumerate(panels):
        for v in names: members[v] |= 1<<i
        for k in original: cuts[k] |= 1<<i
    distances=independent_costs(base)
    def failed_direction(first,second,x):
        for u in first:
            if u==x: continue
            for v in second:
                if v==x: continue
                direct=distances(u)[v]
                before,after=distances(u)[x],distances(x)[v]
                assert direct<=before+after
                if direct<before+after: return [u,v,direct,before,after]
        return None
    counts=Counter()
    records=[]
    limit=range(len(panels)) if cap is None else sorted(fresh)[::max(1,len(fresh)//cap)][:cap]
    group_index={}
    for i in limit:
        names,causes=panels[i]
        prior=(1<<(i+1))-1
        all_names=tuple(names)
        if all_names not in group_index:
            rows={}
            for x in all_names:
                beyond_shared=0
                for v in all_names:
                    if v!=x: beyond_shared |= members[v]
                rows[x]=members[x] & ~beyond_shared
            group_index[all_names]=rows
        forbidden=prior
        for cut in causes: forbidden|=cuts[cut]
        for x,sole in group_index[all_names].items():
            counts['one_measured_original']+=(sole & ~prior).bit_count()
            eligible=sole & ~forbidden
            while eligible:
                item=eligible & -eligible
                j=item.bit_length()-1
                eligible^=item
                other,its_cuts=panels[j]
                assert set(names)&set(other)=={x} and not set(causes)&set(its_cuts)
                kind=('both_new' if j in fresh else 'mixed') if i in fresh else ('mixed' if j in fresh else 'both_old')
                counts[kind]+=1
                fw=failed_direction(names,other,x)
                bw=failed_direction(other,names,x)
                assert fw is not None and bw is not None
                records.append([i,j,x,fw,bw])
    if cap is None:
        assert counts['one_measured_original']==expected['one_measured_original']
        assert len(records)==expected['one_original_and_disjoint_lower_causes']
        assert expected['weak_forward']==expected['weak_reverse']==0
        save(OUT/'all_failed_routes.json.gz',{'base_sha256':KNOWN_BASE,
            'fields':['left_merged_id','right_merged_id','shared','forward_failure','reverse_failure'],
            'failure_fields':['from','to','direct_cost','cost_to_shared','cost_from_shared'],'rows':records})
    return dict(counts),len(records)


def main(pilot):
    t=perf_counter()
    fresh=read(NEW_BANK)
    base,n=fresh['base'],fresh['n']
    role_rows=fresh['roles']
    out={'bindings':{str(p.relative_to(ROOT)):file_sha(p) for p in (NEW_BANK,COMBINED,COMBINED_TOPOLOGY,PAID_PLAN,MERGED)}}
    if not pilot:
        out['rank_replay']=rank_replay(fresh['bank'],role_rows)
    out['witness_replay']=witness_replay(base,n,role_rows[:64] if pilot else role_rows)
    fresh_keys={physical_identity(row['proof']) for row in role_rows}
    del role_rows,fresh
    merged=read(COMBINED)
    refs=merged['source_receipt']
    keys=[physical_identity(row['proof']) for row in merged['roles']]
    assert len(set(keys))==len(keys)
    panels=[(tuple(v for v,_ in r['proof']['signed_original_pins']),
             tuple(c['lower_index'] for c in r['proof']['cut_originals_hex'])) for r in merged['roles']]
    fresh_ids={i for i,k in enumerate(keys) if k in fresh_keys}
    assert len(fresh_ids)==len(fresh_keys)
    del merged
    if not pilot:
        old=read(MERGED)
        assert len(old['roles'])==len(refs['four_frame_index_to_five_frame_index'])
        for i,r in enumerate(old['roles']):
            assert keys[refs['four_frame_index_to_five_frame_index'][i]]==physical_identity(r['proof'])
        del old
        for f in refs['source_frames']:
            p=ROOT/f['bank']
            assert file_sha(p)==f['bank_sha256']
            frame=read(p)
            assert len(frame['roles'])==len(f['new_alias_offsets'])
            for r,j in zip(frame['roles'],f['new_alias_offsets'],strict=True):
                assert keys[j]==physical_identity(r['proof'])
            del frame
        out['five_frame_aliases_and_old_crosswalk_valid']=True
    plan=read(PAID_PLAN)
    counts,eligible=failed_routes(base,panels,fresh_ids,plan['combined']['fourth'],cap=64 if pilot else None)
    out['failed_routes']={'classification':counts,'both_directional_obstructions_with_numeric_costs':eligible}
    out['seconds']=perf_counter()-t
    if not pilot:
        assert not plan['future_paid_cases'] and not plan['outside_paid_cap']
        out['all_failed_routes_sha256']=file_sha(OUT/'all_failed_routes.json.gz')
        save(OUT/'independent_checks.json',out)
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    main('--pilot' in sys.argv)
