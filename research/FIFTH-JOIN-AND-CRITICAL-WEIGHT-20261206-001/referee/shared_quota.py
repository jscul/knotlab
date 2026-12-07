"""Rebuild the first parent choices, the complete first top menu, raw admissions, and missing words."""
from collections import Counter
from dataclasses import asdict
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import sys
from unittest.mock import patch

from paid import canonical, outer_menu, top_refusal
from paid_outcomes import two_copy
from requalified import strengthened
from saved_fifths import D, ROOT, digest, read
from literal_cover import cover
import wide_paid as g


def physical_stages(base,tape,cuts):
    rosters={'intact':base+g.laws(tape)}
    for label,(lo,up) in cuts.items():
        rosters[label]=(base if lo is None else base[:lo]+base[lo+1:])+g.laws(tape if up is None else tape[:up-1]+tape[up:])
    return rosters


def actual_payers(base,tape,cuts):
    for lo,up in [(None,None),*cuts.values()]:
        here=list(base if lo is None else base[:lo]+base[lo+1:])
        names=set().union(*map(set,here))
        for age,(pay,z,f) in enumerate(tape,1):
            if age==up:continue
            if not any(set(pay)<=set(row) for row in here):return 'physical payer absent'
            if f!=(z not in names):return 'physical third changed status'
            row=tuple(sorted((*pay,z)))
            if len(set(row))!=3 or row in here:return 'duplicate or degenerate write'
            here.append(row);names.add(z)
    return None


def has(stage,names,word):
    with g.Cadical195(bootstrap_with=g.cnf(stage)) as solve:return g.admitted(solve,names,word)


def full_table(before,after,axes,losses):
    out=[]
    for rows in (before,after):
        with g.Cadical195(bootstrap_with=g.cnf(rows))as board:
            out.append({''.join(seq) for seq in product('01',repeat=len(axes)) if not g.admitted(board,axes,seq)})
    assert all(s not in out[0] and s in out[1] for s in losses)
    assert len(out[1])<1<<len(axes)
    assert all(w[:j]+('1' if w[j]=='0' else '0')+w[j+1:] not in out[1] for w in out[1] for j in range(len(w)))
    return [len(x) for x in out]


def required(b,n,base):
    tape=b.moves;wanted=b.losses[0];cuts={f'lower_{i}':(i,None) for i in b.cuts}|{f'birth_{j}':(None,j) for j in b.ancestors}
    if (failure:=actual_payers(base,tape,cuts)):return failure
    laws=g.laws(tape);post=base+laws;before=post[:-1]
    if not has(before,b.axes,wanted) or has(post,b.axes,wanted):return 'literal original output sign'
    stop,axes,past,replaced=b.earlier_top
    for k in b.cuts:
        st=base[:k]+base[k+1:]+laws[:stop]
        if not has(st,(*axes,replaced),(*past[0],wanted[-1])):return 'earlier A lower-cut release'
    pre_pins=g.literals(b.axes,wanted)
    for key,(lo,up) in cuts.items():
        rows=base[:lo]+base[lo+1:]+laws if lo is not None else base+laws[:up-1]+laws[up:]
        if not has(rows,b.axes,wanted):return 'literal measured return'
        if up is not None and not two_copy(n,before,pre_pins,rows,pre_pins):return 'upper return on same complete original'
    return None


def earlier(n,base,branch,record):
    p=branch;eq=record['signed'];tape=tuple(map(canonical,record['tape']));assert tape==p.moves and tuple(record['axes'])==p.axes
    cuts={k:tuple(v) for k,v in record['interventions'].items()}
    assert {c for c,j in cuts.values() if c is not None}==set(p.cuts)
    assert {j for c,j in cuts.values() if j is not None}==set(p.ancestors)
    rosters=physical_stages(base,tape,cuts);end=rosters['intact'];real=g.laws(tape)
    def validate(base,n,tape,pr,raw,stages,count):
        assert stages==rosters
        full=full_table(end[:-1],end,p.axes,p.losses)
        for start,stop,axes,holes,own in p.leaf_checks:
            front=base+real[start:stop];full_table(front[:-1],front,axes,holes)
            for cut in own:
                assert all(has(base[:cut]+base[cut+1:]+real[start:stop],axes,w) for w in holes)
        stop,axes,holes,replaced=p.earlier_top
        front=base+real[:stop];full_table(front[:-1],front,axes,holes)
        for i,sign in enumerate(eq):
            w=sign['word'];assert w==p.losses[i]
            mask=(1<<n)-1
            pre=g.honest_state(end[:-1],p.axes,w,sign['before'])
            twin=g.honest_state(end,p.axes,sign['sibling_word'],sign['after_sibling'])
            assert pre&mask==twin&mask==int(sign['original'],16)
            assert [v for v,a,b in zip(p.axes,w,sign['sibling_word'],strict=True) if a!=b]==[p.output]
            for label,(low,up) in cuts.items():
                detail=sign['cuts'][label]
                restored=g.honest_state(stages[label],p.axes,w,detail['crossed'])
                removed=base[low] if low is not None else real[up-1]
                assert not g.valid(restored,(removed,))
                if low is not None:
                    assert has(base[:low]+base[low+1:]+real[:stop],(*axes,replaced),(*holes[i],w[-1]))
                else:
                    fixed=g.literals(range(n),[(restored>>k)&1 for k in range(n)])
                    with g.Cadical195(bootstrap_with=g.cnf(end[:-1])) as board:assert board.solve(assumptions=(*fixed,*g.literals(p.axes,w)))
        return {'positive_four_cause_parent_width':len(p.axes),'two_pre_and_post_hole_counts':full}
    winner={'proposal':{'tape':tape,'axes':p.axes},'paid':record['paid'],'raw':{'signs':eq,'interventions':cuts}}
    with patch.object(g,'audit_words',validate):
        return g.check(base,n,winner,4)


def first_sources(base,n,sources,candidates,parents,menu):
    answers=[];first=[]
    with strengthened() as accounts:
        for side,(s,row) in enumerate(zip(sources,parents,strict=True)):
            seen=set();defeated=Counter()
            for position,k in enumerate(menu.parent_menu(base,s,n),1):
                if k in seen:continue
                seen.add(k)
                if json.loads(json.dumps(asdict(k)))==candidates[side][0]:
                    assert required(k,n,base) is None
                    result=earlier(n,base,k,row);first.append(k)
                    answers.append({'side':side,'earliest_complete_raw_position':position,'distinct_spelling_count_through_first':len(seen),
                                    'strict_prior_refusals':dict(defeated),'complete_first_paid_four_cause_history':result})
                    break
                refusal=required(k,n,base)
                assert refusal,(side,position,'all implemented necessary tests passed before first published one')
                defeated[refusal]+=1
            else:raise AssertionError('earliest paid history absent from public source order')
    return first,answers,accounts


def main():
    hub=Path(__file__).resolve().parent.parent/'paid_cost';caps=read(hub/'right_eight.json');e=read(hub/'right_eight_full.json.gz')
    assert digest(hub/'right_eight_full.json.gz')==caps['full_receipt_sha256']
    plan=D/'w100-s00-n640-C-topology_paid.json';jobs=read(plan)['future_paid_cases']
    source=ROOT/jobs[0]['source']['file'];bp=ROOT/jobs[0]['bank']['file']
    assert all(q['source']['sha256']==digest(source) and q['bank']['sha256']==digest(bp) for q in jobs)
    top=read(source);b=read(bp);base=tuple(map(tuple,b['base']));n=b['n']
    assert n==640 and e['physical_lower_sha256']==g.digest(base)==b['base_sha256']
    signed=[r for r in top['fifth_signed'] if not r['failed']]
    assert len(signed)==270 and len(top['fifth_signed'])==4096 and top['fifth_routes_outside_signed_cap']==652
    assert {(r['fourth_indices'][1],tuple(r['shared']),r['relative_parent_complement']) for r in signed}=={(22603,(16,1),0)}
    common=top['fourth_signed_reads']['22603'];assert common['ordered_role_ids']==[3537,4064]
    pins21=dict(common['signed']['nominated_original_pins'])
    assert len(pins21)==21 and all(all(dict(r['original_pins'])[v]==b for v,b in pins21.items())for r in signed)
    role=b['roles'][4064]['proof'];assert g.digest(role)==e['role_sha256']
    contract=next((ROOT/'experiments/GROWN-LOWER-SUPPLY-20261206-001C').glob('*E001*'))/'role_menu.py'
    spec=spec_from_file_location('referee_frozen_paid_order',contract);menu=module_from_spec(spec)
    sys.modules[spec.name]=menu;spec.loader.exec_module(menu)
    sources,pins,_=menu.load_case(role,n,base)
    assert len(pins)==11 and all(s.replaced==108 for s in sources)
    # Earned source scopes use only their own signed axes and original cuts.
    for axs in [list(pins),*[list(dict(s.pins)) for s in sources]]:
        with g.Cadical195(bootstrap_with=g.cnf(base)) as board:
            assert all(g.admitted(board,axs,('0',*w))for w in product('01',repeat=len(axs)-1))
    for s in sources:
        for leaf in s.leaves:
            for feed in leaf.feeds:
                for k in sources[0].cuts+sources[1].cuts:
                    assert any(set(feed.pair)<=set(t) for j,t in enumerate(base) if j!=k)
    first,anc,accounts=first_sources(base,n,sources,read(hub/'right_menu.json')['possible_physical_parent_tapes'],e['physical_parent_winners'],menu)
    pres=[{'moves':p.moves,'output':p.output} for p in first]
    # Membership generated on physical held pairs, ordered with both serial orientations and their last two writes.
    alternatives=sorted(outer_menu(n,base,pres),key=lambda item:((0,1) if item[1][0]<item[1][1] else (1,0),item[0][-2:]))
    records=e['ordered_raw_top_receipts']
    assert len(alternatives)==len(records)==14 and len(set(alternatives))==14
    paid=e['ordered_eight_paid_receipts'];cnt=Counter();rows=[]
    for index,(r,(tape,marks)) in enumerate(zip(records,alternatives,strict=True),1):
        p=r['proposal'];raw=r['signed_result'];assert tuple(map(canonical,p['tape']))==tape
        assert tuple(x['mark'] for x in p['parents'])==marks
        assert tuple(p['axes'])==(*sorted(pins),654) and p['losses'][0]==''.join(str(pins[v])for v in sorted(pins))+str(sources[0].held_sign)
        assert set(p['outputs'])=={646,653}
        k=p['third'];u,v=p['outputs'];st=base+g.laws(tape)
        obstacle=[tuple(sorted(s)) for s in ((77,92,u),(77,92,v),(u,v,k))];ghost=(77,92,k)
        assert set(obstacle)<=set(st) and ghost not in st
        with g.Cadical195(bootstrap_with=g.cnf(st[:-1])) as pre,g.Cadical195(bootstrap_with=g.cnf(st)) as post:
            oldwords={''.join(s)for s in product('01',repeat=3) if g.admitted(pre,ghost,s)}
            newwords={''.join(s)for s in product('01',repeat=3) if g.admitted(post,ghost,s)}
            assert len(oldwords)==8 and oldwords-newwords=={'001','110'} and len(newwords)==6
        remaining={}
        if raw['passes']:
            assert len(p['axes'])>max(len(s['axes'])for s in p['parents'])
            cut=raw['interventions'];stages=physical_stages(base,tape,cut)
            check=g.audit_words(base,n,tape,p,raw,stages,8)
            a=paid[cnt['raw_pass']]
            assert a['raw_rank']==index and a['slot']==cnt['raw_pass']+1 and a['paid_result']['failed_role']=='intact'
            tr=a['paid_result']['literal']['intact']['trace'];assert tr[-1]['birth']==24
            with strengthened() as physical:
                accu=Counter();assert g.trace(base,tape,tr,accu)==st
            actual=cover(st[:-1])
            remaining={'physical_matched_prefix_checks_before_first_intact_refusal':physical,'all_ternaries_before_the_last_write':actual,
                       'receiving_raw_complete_signed_table':check}
            cnt['raw_pass']+=1
        else:
            assert top_refusal(n,base,p,raw)
            cnt['raw_intervention_refusal']+=1
        rows.append({'raw_position':index,'serial_order':p['serial_order'],'coordinates':ghost,
                     'minimal_three_law_indices':[st.index(t) for t in obstacle],'raw_qualifies_for_payment':raw['passes'],
                     'preceding_raw_refusal':r['failed_cut'],'actual_unwritten_lost_words':sorted(oldwords-newwords),**remaining})
    assert cnt==Counter({'raw_pass':8,'raw_intervention_refusal':6}) and e['registered_paid_top_cap']==8 and e['registered_raw_top_cap']==4096
    return {'whole_native_input_sha256':digest(bp),'signed_pair_table_sha256':digest(source),'four_scheduled_positions':[j['signed_position']for j in jobs],
            'full_saved_quota_proof_sha256':digest(hub/'right_eight_full.json.gz'),'one_right_fourth_across_all_positive_scored':len(signed),
            'right_fourth_index':22603,'same_inherited_eight_cause_roles':[3537,4064],'same_21_signed_right_originals':sorted(pins21.items()),
            'distinct_original_restrictions_across_passing_inputs_on_right_role':1,'common_eight_cause_role':4064,'available_original_complements_for_entry':True,
            'eight_cause_enclosing_signed_width':len(pins)+1,'first_paid_earlier_histories':anc,'prebirths_for_both_earlier_histories':accounts,
            'all_fourteen_ordered_top_offers':rows,'paid_rank_positions':[r['raw_position']for r in rows if r['raw_qualifies_for_payment']],
            'actually_preselected_for_fifth':len(jobs),'structurally_excluded_signed_others':len(signed)-len(jobs),'outside_signed_cap':top['fifth_routes_outside_signed_cap']}

if __name__=='__main__':print(json.dumps(main(),indent=2))
