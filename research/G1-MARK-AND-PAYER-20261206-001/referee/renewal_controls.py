"""Independent physical verification of the registered delay receipts and their provenance."""

from collections import Counter
from gzip import open as gzopen
from hashlib import sha256
import json

from inherited import EARLIER, HERE, Language, Patch, decoded, reading
from physical import signatures
from renewal import labelled, positions, pulse


def frozen_dictionary():
    with gzopen(EARLIER/'language/active_language.json.gz','rt') as stream:
        keys=json.load(stream)['allowed_third_images']
    result={}
    for index,code in enumerate(sorted(keys)):
        n,rows=decoded(code); key=signatures(rows,(0,1),n)[0]
        assert key not in result
        result[key]=index
    return result


def actual(stage,row,law,donors):
    left,right,third,fresh,donor=row
    p=positions(stage,(left,right))
    action=stage.offer(p,law)
    assert action and not action['collision'] and donors[stage.key(p)]==donor
    assert (action['kind']=='fresh')==bool(fresh)
    assert (len(stage.labels) if fresh else stage.labels[action['third_position']])==third
    return action


def following(stage,stored,law,donors):
    action=actual(stage,stored,law,donors)
    out=stage.add(action); reading(out)
    return out,action


def verify_menu(stage,rows,law,donors):
    offered=stage.menu(law)
    matched=[actual(stage,r,law,donors) for r in rows]
    assert {s['payer'] for s in matched}=={s['payer'] for s in offered}
    assert len(matched)==len(offered)
    return matched


def inspect(data):
    law=Language(full=True); donors=frozen_dictionary(); initial=Patch.reference(264)
    proof={}; history={}; actions={}
    for name,raw in data['routes'].items():
        now=initial; route={264:now}; moves={}
        for record in raw['all_paid_through_313']:
            now,action=following(now,record,law,donors)
            i=len(now.rows); route[i]=now; moves[i]=action
        assert len(now.rows)==313
        history[name]=route; actions[name]=moves
    roles=tuple(positions(initial,p) for p in ((110,155),(154,155)))
    all_interventions=[]; active_after=Counter()
    for arm,records in data['interventions'].items():
        opposite='top_second_reverse' if arm=='right_second_reverse' else 'right_second_reverse'
        other=roles[0] if arm.startswith('right') else roles[1]
        route=history[arm]
        expected={(age,kind,op['payer']) for age in (308,309)
                  for kind in ('replacement','one_extra_then_intended')
                  for op in route[age].menu(law) if op['row']!=actions[arm][age+1]['row']}
        for rec in records:
            age,kind=rec['start'],rec['mode']
            now=route[age]; paid=[]
            for raw in rec['paid_suffix']:
                now,op=following(now,raw,law,donors);paid.append(op)
            pair=paid[0]['payer']; expected.remove((age,kind,pair))
            final=now; verify_menu(final,rec['state']['full_menu'],law,donors)
            slots=[len(final.owners[p]) for p in roles]
            assert slots==rec['state']['original_holders'] and len(final.rows)==rec['state']['stage']
            missed=rec['missing_intended_write_at_old_stage']
            if missed is not None:
                intended=actions[arm][missed+1]['row']
                assert all(a['row']!=intended for a in final.menu(law))
            decision=rec['origin_order']['classification']
            if len(final.owners[other])==1:
                assert decision=='opposite_first_payer_still_singly_held'
                result='opposite original still singly held'
            else:
                assert decision=='opposite_paid_extra_interleaving' and kind=='one_extra_then_intended'
                ins=rec['origin_order']['insertion']
                assert 46 in ins['eligible_gaps']
                prefix=history[opposite][310]
                assert len(final.rows-prefix.rows)==1 and prefix.rows<final.rows
                last,=final.rows-prefix.rows
                new,=[a for a in prefix.menu(law) if a['row']==last]
                other_state=prefix.add(new); reading(other_state)
                assert final.rows==other_state.rows
                for original in initial.labels:
                    assert final.labels[original]==other_state.labels[original]==initial.labels[original]
                assert tuple(sorted((final.labels[p] for p in other_state.labels),key=int))==tuple(range(len(final.labels)))
                # The supplied named opposite path itself must also pay, regardless of the chosen insertion gap.
                opposite_path=initial
                assert tuple(ins['first_selected_paid_path'][0][:2])==tuple(sorted(initial.labels[p] for p in other))
                for raw in ins['first_selected_paid_path']:
                    opposite_path,_=following(opposite_path,raw,law,donors)
                assert opposite_path.rows==final.rows
                ids={i:p for p,i in opposite_path.labels.items()}
                assert [final.labels[ids[i]] for i in range(156,len(ids))]==ins['fresh_image_onto_target']
                result='opposite route plus a paid write after its 310th knot'
            for site,reported in zip((positions(history['right_second_reverse'][310],p) for p in ((155,156),(155,180))),rec['late_receivers']):
                observed=final.offer(site,law)
                assert bool(observed)==reported['legal']
                if observed:
                    active_after[result]+=1
                    out,used=following(final,reported['continued_read']['write'],law,donors)
                    assert used['payer']==site
                    verify_menu(out,reported['continued_read']['result_menu'],law,donors)
            all_interventions.append({'arm':arm, 'start':age,'mode':kind,'initial_payer':labelled(route[age],pair),
                                      'reached':len(final.rows),'original_multiplicities':slots,
                                      'unavailable_intended_source_stage':missed,'proof':result})
        assert not expected
    proof['interventions']=all_interventions
    proof['continued_receiver_reads_by_origin_grade']=dict(active_after)
    shared=[]; previous={}
    a='right_second_reverse'; b='top_second_reverse'
    pairset={( (7,-5),(8,-5) ),( (8,-5),(8,-4) )}
    for n in range(264,311):
        one,two=history[a][n],history[b][n]
        exist=one.boundary&two.boundary
        for p in sorted(pairset):
            current=(len(one.owners.get(p,())),bool(one.offer(p,law)),len(two.owners.get(p,())),bool(two.offer(p,law)))
            if current!=previous.get(p):
                birth=actions[a].get(n)
                shared.append({'pair':p,'changed_at':n,'right_held_active_and_top_held_active':current,
                               'arriving_row':birth['row'] if birth else None,
                               'arriving_kind':birth['kind'] if birth else None,
                               'right_finishes_immediate_pulse':n>=266 and pulse(actions[a][n-1],birth)})
            previous[p]=current
    proof['two_shared_payers_entire_observed_approach']=shared
    checks=[]
    for n in range(306,311):
        for arm,other in ((a,b),(b,a)):
            one,two=history[arm][n],history[other][n]
            offers1={z['payer']:z for z in one.menu(law)}; offers2={z['payer']:z for z in two.menu(law)}
            repo=data['paid_stages'][arm][n-306]['all_shared_physical_opportunities']
            both=one.boundary&two.boundary
            assert len(both)==repo['both_held']
            single=set(offers1)-set(offers2)
            true=sorted(single&both)
            assert true==[tuple(map(tuple,p)) for p in repo['only_here_offers']]
            for payer in true:
                used=one.add(offers1[payer]); reading(used)
                opposite=roles[0] if arm.startswith('right') else roles[1]
                pre=history[arm][n-1]
                incident=one.view(payer)[1]
                checks.append({'arm':arm,'at':n,'payer':labelled(one,payer),
                               'already_offered':bool(pre.offer(payer,law)),
                               'earlier_latest_two_knots_in_view':[actions[arm][k]['row'] in incident for k in (n-1,n)],
                               'opposite_original_still_singly_held_after_exercise':len(used.owners[opposite])==1,
                               'remaining_active_sibling_shared_payers':len((set(true)-{payer})&{z['payer'] for z in used.menu(law)})})
    proof['matched_held_payer_grade_before_merger']=checks
    return proof


if __name__=='__main__':
    source=HERE.parents[1]/'G1-MARK-AND-PAYER-20261206-001C/large_renewal.json.gz'
    with gzopen(source,'rt') as f:
        data=json.load(f)
    print(json.dumps({'source_sha256':sha256(source.read_bytes()).hexdigest(),**inspect(data)},indent=2))
