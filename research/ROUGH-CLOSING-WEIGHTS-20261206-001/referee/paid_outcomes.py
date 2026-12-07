"""Check the physical docket, completed source histories, and explicit refusals."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path

from pysat.solvers import Cadical195
from wide_paid import ROOT, admitted, check, cnf, laws, canonical, literals, read

OUT=next((ROOT/'artifacts/ROUGH-CLOSING-WEIGHTS-20261206-001E').glob('*E001*'))


def missing(stage,axes):
    with Cadical195(bootstrap_with=cnf(stage)) as board:
        return {''.join(w) for w in product('01',repeat=len(axes)) if not admitted(board,axes,w)}


def two_copy(n, before, early_pins, after, late_pins):
    """Share exactly the actual complete original input in the two copies."""
    shift=1+max(v for row in before+after for v in row)
    def second(lit):
        return lit if abs(lit)<=n else lit + (shift if lit>0 else -shift)
    branches=cnf(before)+[tuple(map(second,row)) for row in cnf(after)]
    with Cadical195(bootstrap_with=branches) as board:
        return board.solve(assumptions=(*early_pins,*map(second,late_pins)))


def drop_at(base, moves, label):
    kind,number=label.split('_')
    number=int(number)
    if kind=='birth':
        assert 0<number<=len(moves)
        return base+laws(moves[:number-1]+moves[number:]),laws((moves[number-1],))[0]
    assert kind=='lower'
    return base[:number]+base[number+1:]+laws(moves),base[number]


def top_refusal(n,base,proposal,detail):
    stage=detail['stage']
    axes=proposal['axes']
    moves=tuple(map(canonical,proposal['tape']))
    after=base+laws(moves)
    before=after[:-1]
    if stage=='top_signed_pair_absence_or_premature_loss':
        with Cadical195(bootstrap_with=cnf(before)) as early,Cadical195(bootstrap_with=cnf(after)) as late:
            live_before=[admitted(early,axes,w) for w in proposal['losses']]
            live_after=[admitted(late,axes,w) for w in proposal['losses']]
        assert len(set(live_before))==len(set(live_after))==1
        assert (live_before[0],live_after[0]) in ((False,False),(True,True))
        return 'both_words_survive_the_final_write' if live_after[0] else 'both_words_already_blocked_before_write'
    if stage!='top_ancestry_or_source_only_reimposition':
        return False
    label=detail['failed_cut']
    cut,gone=drop_at(base,moves,label)
    row=detail['partial'][-1]
    word=row['word']
    info=row['cuts'][label]
    side=info['nominal_parent']
    own=proposal['parents'][side]
    assert tuple(info['removed'])==gone
    sign=proposal['sign']^proposal['losses'].index(word)
    outputs=proposal['outputs']
    footprint=literals(axes,word)
    crossing=literals(outputs,[sign^int(i==side) for i in range(2)])
    pre_pins=footprint+literals((*outputs,proposal['third']),(sign,sign,sign))
    loose_pins=footprint+crossing
    if label.startswith('birth_'):
        loose=two_copy(n,before,pre_pins,cut,loose_pins)
    else:
        with Cadical195(bootstrap_with=cnf(cut)) as erased:
            loose=erased.solve(assumptions=loose_pins)
    reinstate=[tuple(-p for p in literals(own['axes'],loss)) for loss in own['losses']]
    with Cadical195(bootstrap_with=cnf(cut)+reinstate) as recovered,Cadical195(bootstrap_with=cnf(cut+(gone,))) as real:
        bypass=recovered.solve(assumptions=footprint)
        reinstated=real.solve(assumptions=footprint)
    assert (loose,bypass,reinstated)==tuple(info[k] is not None for k in ('flexible_third','parent_only_reimposition_bypass','actual_reinstalled_bypass'))
    assert not loose or bypass or reinstated
    return True


def payer_refusal(n,base,proposal,detail):
    f=detail['first_refusal']
    moves=tuple(map(canonical,proposal['tape']))
    age=f['birth']
    previous=moves[:age-1]
    r=detail['role']
    if r=='intact':
        stage=base+laws(previous)
    elif r.startswith('birth_') and int(r[6:])>=age:
        stage=base+laws(previous)
    else:
        stage,_=drop_at(base,previous,r)
    p,z,fresh=moves[age-1]
    assert (tuple(f['payer']),f['third'],f['fresh'])==(p,z,fresh)
    on=set(v for row in stage for v in row)
    if f['failure']=='pair_unavailable':
        assert all(not set(p)<=set(row) for row in stage)
    elif f['failure']=='changed_third_status':
        assert fresh==(z in on)
    else:
        return False
    return True


def outer_menu(n,base,parents):
    menu=set()
    for order in ((0,1),(1,0)):
        moves=[]
        outputs=[]
        offset=0
        marks=[None,None]
        for side in order:
            parent=parents[side]
            translate=lambda v:v if v<n else v+offset
            outputs.append(translate(parent['output']))
            for payer,z,fresh in parent['moves']:
                moves.append((tuple(sorted(map(translate,payer))),translate(z),fresh))
            marks[side]=len(moves)
            offset=sum(fresh for p,z,fresh in moves)
        formed=base+laws(tuple(moves))
        all_pairs={pair for row in formed for pair in combinations(row,2)}
        assert tuple(sorted(outputs)) not in all_pairs
        new=n+offset
        for i,x in enumerate(outputs):
            other=outputs[1-i]
            for payer in all_pairs:
                if x in payer:
                    spell=(*moves,(payer,new,True),(tuple(sorted((x,new))),other,False))
                    menu.add((spell,tuple(marks)))
    return menu


def checked_refusals(base,parent):
    tested=Counter()
    caps=Counter()
    for side in parent.get('parent_sides',()):
        tally=side['counts']
        if tally.get('raw_cap_before_menu_end',0):
            assert tally['opened_raw_spelling']==4096
            caps['raw_subparent_sides_at_4096']+=1
        if tally.get('raw_positive_after_paid_cap',0):
            assert tally['used_paid_budget']==16
            caps['paid_subparent_sides_at_16']+=1
        if tally.get('raw_cap_before_menu_end') or tally.get('raw_positive_after_paid_cap'):
            assert not side['menu_complete']
        for key,row in side['near'].items():
            candidate=row['candidate']
            moves=tuple(map(canonical,candidate['moves']))
            detail=row['detail']
            if key=='parent_output_sign':
                axes=detail['axes']
                after=base+laws(moves)
                with Cadical195(bootstrap_with=cnf(after[:-1])) as before,Cadical195(bootstrap_with=cnf(after)) as board:
                    assert any(not admitted(before,axes,w) or admitted(board,axes,w) for w in detail['words'])
            elif key in ('parent_projection','old_before_A_suffix') and detail['table']['stage']=='proper_projection':
                if key=='parent_projection':
                    axes=candidate['axes']
                    after=base+laws(moves)
                else:
                    age,axes,words,old=candidate['earlier_top']
                    after=base+laws(moves[:age])
                holes=missing(after,axes)
                assert any(w[:j]+str(1-int(w[j]))+w[j+1:] in holes for w in holes for j in range(len(w)))
            elif key=='old_before_A_suffix_lower_cut':
                age,axes,signs,old=candidate['earlier_top']
                idx=detail['lower_index']
                word=detail['word']
                value=int(candidate['losses'][0][-1])^signs.index(word)
                stage=base[:idx]+base[idx+1:]+laws(moves[:age])
                with Cadical195(bootstrap_with=cnf(stage)) as board:
                    assert not admitted(board,(*axes,old),(*word,str(value)))
            else:
                continue
            tested[key]+=1
    return tested,caps


def run(require_terminal):
    plan=json.loads((OUT/'paid_plan.json').read_bytes())
    assert sha256((OUT/'source_run/results.jsonl').read_bytes()).hexdigest()==plan['source_ledger_sha256']
    cells=[f'w{w:03d}-n{n}' for w in (100,374,800) for n in (160,320,640)]
    assert set(plan['available_dockets'])|{r['cell'] for r in plan['unavailable_source_cells']}==set(cells)
    strata=('every_cheapest_both_ways','some_cheapest_both_ways_only','neither_two_way_condition')
    ordered=[]
    rosters={}
    docket_files={}
    for cell in cells:
        info=plan['available_dockets'].get(cell)
        if not info:
            continue
        p=OUT/'sources'/f'{cell}-pairs.json.gz'
        doc=read(p)
        assert sha256(p.read_bytes()).hexdigest()==info['bound']['docket_sha256']
        source=OUT/'sources'/f'{cell}-bank.json.gz'
        assert sha256(source.read_bytes()).hexdigest()==info['bound']['bank_sha256']==doc['bank_artifact_sha256']
        rosters[cell]=(doc['n'],tuple(map(tuple,doc['base'])))
        docket_files[cell]=doc
        for position in doc['fixed_upper_search_positions']:
            r=doc['docket'][position-1]
            ordered.append((strata.index(r['stratum']),cells.index(cell),position,cell))
    expected=[(cell,position) for _,__,position,cell in sorted(ordered)]
    assert expected==[(r['cell'],r['position']) for r in plan['ordered_available_paid_rows']]
    correction_path=OUT/'paid_aligned_plan.json'
    if require_terminal:
        assert correction_path.exists()
    aligned=set()
    if correction_path.exists():
        correct=json.loads(correction_path.read_bytes())
        assert correct['original_plan_sha256']==sha256((OUT/'paid_plan.json').read_bytes()).hexdigest()
        aligned=set(correct['ordered_remaining_cases'])
        ids=[r['case'] for r in plan['ordered_available_paid_rows']]
        assert correct['ordered_remaining_cases']==ids[ids.index(correct['first_affected_case']):]
    called=Counter()
    output=[]
    proven_eight={}
    eligible_sides={}
    checked_negative=Counter()
    final_negative=Counter()
    signed_negative=Counter()
    caps=Counter()
    for cell,position in expected:
        case=f'{cell}-{position:04d}'
        if called['full_paid_fourth_level']:
            output.append({'cell':cell,'position':position,'not_opened_in_aligned_plan':'after_first_fully_verified_witness'})
            continue
        path=OUT/('paid_aligned' if case in aligned else 'paid')/cell/f'{position:04d}.json.gz'
        if not path.exists():
            if require_terminal:
                ledgers=[p for p in OUT.glob('*/results.jsonl')
                         if p.parent.name.startswith('paid') and ('aligned' in p.parent.name if case in aligned else p.parent.name=='paid_run_corrected')]
                outcomes={r['case']:r for p in ledgers for line in p.read_text().splitlines() if (r:=json.loads(line))}
                j=outcomes.get(case)
                output.append({'cell':cell,'position':position,'published_no_completed_physical_receipt':j['status'] if j else 'service_limit'})
            continue
        item=read(path)
        n,base=rosters[cell]
        source=docket_files[cell]['docket'][position-1]
        assert item['conditional_route_row']==source
        assert item['bindings']==plan['available_dockets'][cell]['bound']
        status=item['status']
        called[status]+=1
        before=len(proven_eight)
        parts=[]
        for k,ancestor in enumerate(item['parent_checks']):
            a=ancestor['results'][0]
            assert len(ancestor['results'])==1 and ancestor['paid_top']==(a['outcome']=='paid_top')
            parts.append(a['outcome'])
            near,cc=checked_refusals(base,a)
            checked_negative.update(near)
            caps.update(cc)
            for kind,sample in a.get('top',{}).get('near',{}).items():
                if top_refusal(n,base,sample['proposal'],sample['detail']):
                    checked_negative[kind]+=1
            if ancestor['paid_top']:
                w=a['top']['winner']
                key=(cell,tuple(map(canonical,w['proposal']['tape'])),tuple(w['proposal']['axes']),tuple(sorted(w['raw']['interventions'])))
                if key not in proven_eight:
                    proven_eight[key]={'cell':cell,'position':position,'parent_index':k,
                                       **check(base,n,w,8)}
            role=tuple(source['left_physical'] if k==0 else source['right_physical'])
            key=cell,role
            assert eligible_sides.setdefault(key,parts[-1])==parts[-1]
        if status=='earlier_depth_three_tape_unavailable_in_bound':
            assert len(parts) in (1,2)
        if status=='full_paid_fourth_level':
            assert len(parts)==2 and all(x=='paid_top' for x in parts)
        attempts=item.get('raw_attempts',())
        keys=set()
        reviewed=Counter()
        for attempt in attempts:
            proposal=attempt['proposal']
            key=tuple(map(canonical,proposal['tape'])),tuple(p['mark'] for p in proposal['parents'])
            assert key not in keys
            keys.add(key)
            if 'first_refusal' in attempt and payer_refusal(n,base,proposal,attempt['first_refusal']):
                reviewed['failed_unchanged_payer_or_fresh_gate']+=1
            elif 'raw' in attempt and not attempt['raw']['passes']:
                explanation=top_refusal(n,base,proposal,attempt['raw'])
                if explanation:
                    reviewed[attempt['raw']['stage']]+=1
                if isinstance(explanation,str):
                    signed_negative[explanation]+=1
        if status in ('fixed_upper_menu_finished','full_paid_fourth_level'):
            elected=item['elected_parent_tapes']
            for i,p in enumerate(elected):
                winning=item['parent_checks'][i]['results'][0]['top']['winner']['proposal']
                assert p['moves']==winning['tape'] and p['axes']==winning['axes'] and p['output']==winning['third']
            menu=outer_menu(n,base,elected)
            assert len(menu)==item['outer_spellings_in_named_menu'] and keys<=menu
            if status=='fixed_upper_menu_finished':
                assert keys==menu and len(keys)==item['tested_distinct_top_spellings']
            else:
                w=item['verified']['proposal']
                winning_key=tuple(map(canonical,w['tape'])),tuple(p['mark'] for p in w['parents'])
                assert winning_key in menu and len(keys)+1==item['tested_distinct_top_spellings']
                marker=json.loads((OUT/'paid_aligned/first_verified.json').read_bytes())
                assert marker['case']==case and marker['sha256']==sha256(path.read_bytes()).hexdigest()
        for stage,v in reviewed.items():
            assert item['counts'][stage]>=v
        final_negative.update(reviewed)
        output.append({'cell':cell,'position':position,'sha256':sha256(path.read_bytes()).hexdigest(),
                       'result':status,'parent_cases_in_order':parts,'new_distinct_eight_histories_checked':len(proven_eight)-before,
                       'final_refusals_rechecked':dict(reviewed),'fixed_final_spelling_total':item.get('outer_spellings_in_named_menu')})
    return {'ordered_nine_source_coverage':{'complete':list(plan['available_dockets']),'unavailable':plan['unavailable_source_cells']},
            'paid_docket':output,'completed_status_counts':dict(called),'distinct_eight_role_outcomes':dict(Counter(eligible_sides.values())),
            'actual_eight_cause_winners_by_full_tape_axes_and_omissions':list(proven_eight.values()),
            'literal_refusals_checked_among_retained_nearest_examples':dict(checked_negative),'observed_ancestor_search_caps':dict(caps),
            'final_literal_refusals_independently_checked':dict(final_negative),
            'which_final_signed_conditions_failed':dict(signed_negative)}


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--require-terminal',action='store_true')
    args=parser.parse_args()
    print(json.dumps(run(args.require_terminal),indent=2))
