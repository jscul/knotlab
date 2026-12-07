"""Independently grade the registered larger fifth menus and literal signed originals."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import islice
import json
from pathlib import Path

from matched import Lower, Routes, flags, physical, side
from saved_fifths import ROOT, digest, read


def exact_geometry(axes,cuts,route,limit,anchor=None):
    hits=defaultdict(list)
    for k,part in enumerate(axes):
        for x in part:hits[x].append(k)
    counts=Counter(); ordered=[[] for _ in range(4)]
    d=route.dist.astype(int);ways=route.path_counts()
    for x,group in sorted(hits.items()):
        if len(group)<2:continue
        n=len(group);avail=(1<<n)-1
        pubs=[tuple(sorted(axes[k]-{x})) for k in group];actual=[tuple(sorted(cuts[k])) for k in group]
        pubinc=defaultdict(int); cutinc=defaultdict(int)
        for j,(pubs_,causes_) in enumerate(zip(pubs,actual,strict=True)):
            for v in pubs_:pubinc[v]|=1<<j
            for c in causes_:cutinc[c]|=1<<j
        names=list(pubinc);blocked={}
        for v in names:
            via1=d[v,x]+d[x,names]; via2=d[names,x]+d[x,v]
            equal1=via1==d[v,names];equal2=via2==d[names,v]
            masks=[0]*4
            for u,a,b in zip(names,equal1,equal2,strict=True):
                viable=(a,b,a and ways[v][u]==ways[v][x]*ways[x][u],b and ways[u][v]==ways[u][x]*ways[x][v])
                for i,yes in enumerate(viable):
                    if not yes:masks[i]|=pubinc[u]
            blocked[v]=tuple(masks)
        @lru_cache(None)
        def forbidden(p):
            out=[0]*5
            for v in p:
                out[0]|=pubinc[v]
                for j,k in enumerate(blocked[v],1):out[j]|=k
            return tuple(out)
        @lru_cache(None)
        def causes_forbidden(causes):
            out=0
            for c in causes:out|=cutinc[c]
            return out
        named=group.index(anchor) if anchor in group else None
        for j,(scope,these) in enumerate(zip(pubs,actual,strict=True)):
            avail^=1<<j
            same,fl,bl,fs,bs=forbidden(scope)
            ok=avail&~same
            counts['one_measured_original']+=ok.bit_count()
            ok&=~causes_forbidden(these)
            if not ok:continue
            counts['one_original_and_disjoint_lower_causes']+=ok.bit_count()
            for key,refused in zip(('weak_forward','weak_reverse','strict_forward','strict_reverse'),(fl,bl,fs,bs),strict=True):
                counts[key]+=(ok&~refused).bit_count()
            weak=ok&~(fl|bl);strong=ok&~(fs|bs)
            assert not strong&~weak
            weak^=strong
            contains=avail if j==named else (0 if named is None else 1<<named)
            for i,mask in enumerate((strong&contains,weak&contains,strong&~contains,weak&~contains)):
                kind=('known_parent_strict','known_parent_weak_only','strict','weak_only')[i]
                counts[kind]+=mask.bit_count()
                ordered[i].extend((i,x,group[j],group[t]) for t in islice(flags(mask),max(0,limit-len(ordered[i]))))
    counts['both_directions']=sum(counts[k] for k in ('known_parent_strict','known_parent_weak_only','strict','weak_only'))
    return counts,[r for a in ordered for r in a][:limit]


def signed_originals(top,bank,board,roles,axes4,cuts4,chosen):
    typed={}
    for key,one in top['fourth_signed_reads'].items():
        i=int(key);row=top['fourth_role_spellings'][i]
        x=row['shared'];l,r=row['role_ids'];a,b=roles[l],roles[r]
        out=one['signed'];board.joint(x,a,b,out)
        failures=[k for k in ('part_outputs_aligned','signed_original_intact','earlier_A_intact_context') if not out[k]]
        if out['signed_lower_returns']!=16:failures.append('own_sixteen_signed_returns')
        if out['unpaid_original_payers']:failures.append('own_retained_original_payers')
        assert failures==one['failed_pre_top_criteria'] and set(one['physical_lower_cuts'])==cuts4[i]
        assert dict(out['nominated_original_pins']).keys()==axes4[i] and one['ordered_role_ids']==row['role_ids']
        assert bank['roles'][l]['proof']['signed_output_values'][0]==[0,0] and one['predicted_fourth_output_value']==0
        typed[i]=(out,dict(out['nominated_original_pins']),failures)
    assert sum(not f for out,pins,f in typed.values())==top['fourth_individual_signed_count']
    @lru_cache(None)
    def sat(pins,cut=None):return board.feasible(pins,cut)
    model_rows=[sum(1<<v for v in t) for t in board.rows]
    @lru_cache(None)
    def assert_complement(a,b,cut=None):
        first,second=int(a,16),int(b,16)
        assert first^second==(1<<board.n)-1
        assert [j for j,row in enumerate(model_rows) if first&row in (0,row)]==([] if cut is None else [cut])
    def check_fixed(raw,pins,cut=None):
        a,b=raw
        assert_complement(a,b,cut)
        u=int(a,16)
        assert all(u>>v&1==b for v,b in pins)
    summary=Counter();positions=[];signed_states=0
    for pos,(row,target) in enumerate(zip(top['fifth_signed'],chosen,strict=True),1):
        group,x,i,j=target
        assert (pos,group,x,[i,j])==(row['position'],row['pairing_order_group'],row['shared'][0],row['fourth_indices'])
        l,lp,lf=typed[i];r,rp,rf=typed[j]
        flip=lp[x]^rp[x];pins=tuple(sorted((lp|{v:b^flip for v,b in rp.items()}).items()))
        assert tuple(map(tuple,row['original_pins']))==pins and flip==row['relative_parent_complement']
        assert row['predicted_outputs']==[0,flip]
        causes=tuple(sorted(cuts4[i]|cuts4[j]))
        assert len(causes)==32 and list(causes)==row['literal_cuts']
        failures=[]
        if lf or rf:failures.append('one_proposed_fourth_fails_its_own_signed_or_funding_test')
        if flip:failures.append('nominated_fourth_outputs_opposite')
        donors={tuple(v['pair']) for rr in (l,r) for v in rr['specific_original_payers']}
        missing=[(a,board.holds[a][0]) for a in sorted(donors) if len(board.holds[a])==1 and board.holds[a][0] in causes]
        assert missing==[(tuple(v),k) for v,k in row['retained_payers_missing']]
        if missing:failures.append('real_original_payer_lost_in_crossed_cut')
        left,right=l['A_context_pins'],r['A_context_pins']
        if left is None or right is None:
            failures.append('earlier_A_context_inconsistent')
            earlier=None
        else:
            earlier=tuple(sorted(set((*pins,*(tuple(b) for b in left),*((v,b^flip) for v,b in right)))))
        if not sat(pins):failures.append('nominated_signed_original_absent')
        if earlier is not None and not sat(earlier):failures.append('combined_earlier_A_context_absent')
        failed=[k for k in causes if not sat(pins,k)]
        if failed:failures.append('lower_omission_lacks_same_measured_word_violating_only_this_knot')
        assert failed==row['failed_cuts'] and failures==row['failed']
        summary.update(failures);summary['scored']+=1
        if not failures:
            positions.append(pos);summary['signed_and_original_payers']+=1
            check_fixed(row['complete_originals_hex'],pins);check_fixed(row['A_context_originals_hex'],earlier)
            assert [s['index'] for s in row['lower_cut_full_originals_hex']]==list(causes)
            for s in row['lower_cut_full_originals_hex']:check_fixed(s['words'],pins,s['index'])
            signed_states+=68
    assert summary==Counter(top['fifth_signed_counts'])
    return {'coded_individual_fourths':len(typed),'individually_eligible_fourths':top['fourth_individual_signed_count'],
            'fifth_grades_on_ordered_signed_docket':dict(summary),'physical_original_signed_models_on_passes':signed_states,
            'distinct_whole_lower_existence_checks':sat.cache_info().currsize,'first_four_physical_ranks':positions[:4]}


def main(path):
    top=read(path);binding=top['original_bank'];bp=ROOT/binding['file'];assert digest(bp)==binding['sha256']
    bank=read(bp);base=tuple(map(tuple,bank['base']));colors,_=physical(base);route=Routes(base,colors)
    r=bank['roles']; roles=[side(p['proof']) for p in r];eight_axes=[set(a[0]) for a in roles];eight_cuts=[set(a[1]) for a in roles]
    f,expected=exact_geometry(eight_axes,eight_cuts,route,30000)
    assert f==Counter(top['fourth_geometry'])
    prior=sorted(expected,key=lambda q:(q[2],q[3]))
    axes=[];cuts=[]
    known=None
    for i,(physical_row,(group,x,a,b)) in enumerate(zip(top['fourth_role_spellings'],prior,strict=True)):
        assert (group,x,[a,b])==(physical_row['route_priority'],physical_row['shared'],physical_row['role_ids'])
        ax=eight_axes[a]|eight_axes[b];cx=eight_cuts[a]|eight_cuts[b]
        assert sorted(ax)==physical_row['axes'] and sorted(cx)==physical_row['actual_cut_indices']
        axes.append(ax);cuts.append(cx)
        if [a,b]==top['known_fourth_role_ids']:known=i
    fifth,fixed=exact_geometry(axes,cuts,route,4096,anchor=known)
    assert fifth==Counter(top['fifth_geometry']) and top['fifth_routes_outside_signed_cap']==fifth['both_directions']-len(fixed)
    with_board=Lower(base)
    try:
        grade=signed_originals(top,bank,with_board,roles,axes,cuts,fixed)
    finally:with_board.close()
    return {'case':path.name,'topology_sha256':digest(path),'original_bank_sha256':binding['sha256'],'original_names':len(colors),
            'entire_first_route_counts':dict(f),'fourth_spelling_count':len(axes),
            'entire_second_route_counts':dict(fifth),'outside_signed_cap':top['fifth_routes_outside_signed_cap'],**grade}
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('receipt',type=Path);a=ap.parse_args()
    print(json.dumps(main(a.receipt),indent=2))
