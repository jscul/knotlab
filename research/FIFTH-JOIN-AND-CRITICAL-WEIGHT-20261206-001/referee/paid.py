"""Rebuild both earned parents, both signs and each chronological matched intervention."""
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
import sys

from matched import C, ROOT, digest, read
from wide_paid import Cadical195, canonical, check, cnf, laws, literals
from paid_outcomes import checked_refusals, outer_menu, payer_refusal, top_refusal


def polarity(base,article):
    pins=dict(article['conditional_route_row']['signed']['nominated_original_pins'])
    original=sorted(pins)
    p=article['parent_polarity']
    masks=[literals(original,[pins[v]^b for v in original]) for b in (0,1)]
    summary=[]
    def options(board,qs,pin):
        opts=[''.join(map(str,z)) for z in product((0,1),repeat=len(qs)) if board.solve(assumptions=pin+literals(qs,z))]
        return opts
    for side,elected in enumerate(article['elected_parent_tapes']):
        tape=tuple(map(canonical,elected['moves']));stage=base+laws(tape);out=elected['output']
        own=[v for v in elected['axes'] if v in pins]
        with Cadical195(bootstrap_with=cnf(stage)) as board:
            both=[options(board,(out,),pin) for pin in masks]
            one=[options(board,(out,),literals(own,[pins[v]^b for v in own])) for b in (0,1)]
            # Additional premises from the other parent are not needed to recover its own output.
            assert one==both and all(len(q)==1 for q in both) and both[0]!=both[1]
        summary.append([q[0] for q in both])
    assert (summary[0]==summary[1])==p['agreed']
    if p['agreed']:
        assert [summary[0][i]*2 for i in (0,1)]==p['expected_output_words']
        assert int(summary[0][0])==p['top_output_sign']
    if article.get('verified'):
        prop=article['verified']['proposal']
        tape=tuple(map(canonical,prop['tape']))
        axes=prop['axes'];out=prop['outputs'];fresh=prop['third']
        assert set(axes)==set(original)|{fresh}
        assert prop['sign']==int(summary[0][0]) and prop['losses'][0][axes.index(fresh)]==summary[0][0]
        for length in (len(tape)-2,len(tape)-1):
            with Cadical195(bootstrap_with=cnf(base+laws(tape[:length]))) as joint:
                assert [options(joint,out,pin) for pin in masks]==[[z] for z in p['expected_output_words']]
        all_rows=base+laws(tape)
        occurrences=[t for t in all_rows if fresh in t]
        mate,=(set(occurrences[0])&set(occurrences[1]))-{fresh}
        proof=article['verified']['surviving_output_and_recurrence']
        assert occurrences==list(laws(tape[-2:])) and list(sorted((fresh,mate)))==proof['held_pair_for_a_further_fresh_birth']
    return summary


def analyse(path):
    cell=path.parent.name;counter=Counter();limits=Counter()
    p=C/'sources'/(cell+'-pairs.json.gz');b=p.with_name(cell+'-bank.json.gz')
    article=read(path);bank=read(b);docket=read(p);n=bank['n'];base=tuple(map(tuple,bank['base']))
    pos=int(path.name.split('.')[0]); offer=docket['docket'][pos-1]
    assert pos in docket['fixed_upper_search_positions'] and offer==article['conditional_route_row']
    assert article['bindings']=={'bank_sha256':digest(b),'docket_sha256':digest(p)}
    histories=[]
    for j,part in enumerate(article['parent_checks']):
        row,=part['results'];status=row['outcome']
        assert (status=='paid_top')==bool(part['paid_top'])
        claims,caps=checked_refusals(base,row);counter.update(claims);limits.update(caps)
        if status=='paid_top':
            w=row['top']['winner']
            role=bank['roles'][offer['ordered_role_ids'][j]]['proof']
            expected={a['lower_index'] for a in role['cut_originals_hex']}
            assert {i for i,k in w['raw']['interventions'].values() if i is not None}==expected
            histories.append({'side':j,'outcome':status,'paid_eight_replay':check(base,n,w,8)})
        else:
            histories.append({'side':j,'outcome':status})
    verdict=article['status']
    out={'cell':cell,'position':pos,'receipt_sha256':digest(path),'source_rows':len(base),'originals':n,
         'conditional_status':verdict,'parents':histories,'explicit_ancestor_refusal_checks':dict(counter),'observed_local_caps':dict(limits)}
    if 'parent_polarity' in article:
        out['separate_physical_parent_outputs_on_F_and_complement']=polarity(base,article)
    if verdict in ('fixed_upper_menu_finished','full_paid_fourth_level'):
        menu=outer_menu(n,base,article['elected_parent_tapes']);keys=set()
        real_refusals=Counter()
        for attempt in article['raw_attempts']:
            prop=attempt['proposal'];key=tuple(map(canonical,prop['tape'])),tuple(p['mark'] for p in prop['parents'])
            assert key in menu and key not in keys;keys.add(key)
            if 'first_refusal' in attempt:
                result=payer_refusal(n,base,prop,attempt['first_refusal'])
                if result:real_refusals['missing_payer_or_changed_status']+=1
            elif 'raw' in attempt and not attempt['raw']['passes']:
                result=top_refusal(n,base,prop,attempt['raw'])
                if result:real_refusals[attempt['raw']['stage']]+=1
        out['actual_outer_menu']=len(menu);out['verified_explicit_earlier_refusals']=dict(real_refusals)
        assert len(menu)==article['outer_spellings_in_named_menu']
        if verdict=='fixed_upper_menu_finished':
            assert len(keys)==len(menu)==article['tested_distinct_top_spellings']
        else:
            w=article['verified'];prop=w['proposal']
            key=tuple(map(canonical,prop['tape'])),tuple(p['mark'] for p in prop['parents'])
            assert key in menu and key not in keys and len(keys)+1==article['tested_distinct_top_spellings']
            actual={i for i,k in w['raw']['interventions'].values() if i is not None}
            assert actual=={r['index'] for r in offer['signed']['literal_cut_states_hex']}
            assert len(histories)==2 and all(h['outcome']=='paid_top' for h in histories)
            out['paid_fourth_replay']=check(base,n,w,16)
            out['all_actual_original_cut_indices']=sorted(actual)
            out['enclosing_prep_and_close']=prop['tape'][-2:]
    return out
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('receipt',type=Path);a=ap.parse_args()
    print(json.dumps(analyse(a.receipt),indent=2))
