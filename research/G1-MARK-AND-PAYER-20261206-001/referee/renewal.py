"""Check the original-name-preserving meeting and the pulses on either side of it."""

from collections import Counter
from itertools import product
import json

from inherited import EARLIER, Language, Patch, reading, side, tri
from mark_replay import ABC, CORE, NINE, SUFFIX, FixedTarget, rev


def labelled(patch, pair):
    return tuple(sorted(patch.labels[v] for v in pair))


def action_row(patch, action):
    kind = action['kind']
    new = action['third_position']
    return {'payer':labelled(patch,action['payer']), 'third':(len(patch.labels) if kind=='fresh' else patch.labels[new]),
            'kind':kind,'physical_row':action['row']}


def positions(patch,pair):
    lookup = {i:v for v,i in patch.labels.items()}
    return side(*(lookup[v] for v in pair))


def pulse(fresh, later):
    if fresh['kind']!='fresh' or later['kind']!='old': return False
    return (fresh['third_position'] in later['row'] and
            len(set(fresh['row'])&set(later['row']))==2)


def children(stage,law):
    got = stage.menu(law)
    assert all(not p['collision'] for p in got)
    return got


def large(law):
    source = json.loads((EARLIER/'referee/strips_complete.json').read_bytes())['trials']
    base = Patch.reference(264)
    history = {}; moves = {}
    challenge = {arm:positions(base,p) for arm,p in [('top',(110,155)),('right',(154,155))]}
    known = tuple(base.labels)
    for raw in source:
        arm = raw['fork'],raw['reverse_second']
        stage = base
        states = {264:base}; paid = {}
        for rec in raw['transcript']:
            root = side(*map(tuple,rec['payer']))
            action = stage.offer(root,law)
            assert action and not action['collision'] and action['kind']==rec['kind']
            assert action['row']==tuple(map(tuple,rec['row']))
            stage = stage.add(action)
            total = len(stage.rows)
            reading(stage)
            paid[total]=action; states[total]=stage
        assert total==312
        nexts=children(stage,law)
        common, = [o for o in nexts if o['payer']==side((-5,-5),(-4,-5)) and o['third_position']==(-5,-6)]
        assert common['kind']=='fresh'
        states[313]=stage.add(common); paid[313]=common; reading(states[313])
        history[arm]=states; moves[arm]=paid
    overlaps=[]
    for first,second in product((False,True),repeat=2):
        a,b=history['top',first],history['right',second]
        equal=[n for n in range(265,314) if a[n].rows==b[n].rows]
        for n in equal:
            assert all(a[n].labels[q]==b[n].labels[q]==base.labels[q] for q in known)
        overlaps.append({'top_second_reversed':first,'right_second_reversed':second,
                         'equal_fixing_all_156_origins':equal})
    a,b=history['top',True][310],history['right',True][310]
    assert a.rows==b.rows and len(known)==156
    mapping=sorted((a.labels[p],b.labels[p]) for p in a.labels)
    assert all(mapping[i]==(i,i) for i in range(156))
    protected=[]; detailed=[]
    for arm,other in [('top','right'),('right','top')]:
        states=history[arm,True]; paid=moves[arm,True]
        for n in range(265,311):
            stage=states[n]
            count=len(stage.owners[challenge[other]])
            assert count==(1 if n<310 else 2)
            assert len(stage.owners[challenge[arm]])==2
            protected.append([arm,n,count])
        for n in range(306,311):
            before=states[n]; arriving=paid[n]; nextmove=paid[n+1]
            if n>=307:
                held=nextmove['payer']; prev=states[n-1]
                before_old=prev.offer(held,law)
            else:
                before_old=None
            alternatives=[]
            menu=children(before,law)
            for candidate in menu:
                new=before.add(candidate); reading(new)
                receiver=paid[n+2]['payer']
                at_next=new.offer(receiver,law)
                alternatives.append({'write':action_row(before,candidate), 'recorded_row':candidate['row']==nextmove['row'],
                                     'later_receiver_singly_held':receiver in new.boundary,
                                     'later_receiver_old_offer':None if at_next is None else at_next['kind']})
            detailed.append({'arm':arm,'stage':n,'incoming':action_row(states[n-1],arriving),
                             'incoming_finishes_pulse':pulse(paid[n-1],arriving),
                             'next_written':action_row(before,nextmove),
                             'next_receiver_pair':nextmove['payer'],
                             'next_receiver_enabled_one_step_prior':None if n==306 else bool(before_old),
                             'legal_offers':len(menu),'distinct_legal_rows':len({v['row'] for v in menu}),
                             'same_age_substitutions':alternatives})
    right=history['right',True]
    pop=right[309]
    chosen=moves['right',True][310]
    critical=positions(right[310],(155,156))
    twin=positions(right[310],(155,180))
    assert len(pop.owners[critical])==1 and pop.offer(critical,law) is None
    alternatives=[]
    for obj in children(pop,law):
        trial=pop.add(obj); reading(trial)
        direct=trial.offer(critical,law)
        alternatives.append({'action':action_row(pop,obj),'enters_anchored_meeting':trial.rows==a.rows,
                             'receiver_singly_held':critical in trial.boundary,'receiver_enabled':bool(direct)})
    assert len(alternatives)==7 and sum(x['enters_anchored_meeting'] for x in alternatives)==1
    assert all(x['receiver_singly_held'] and x['enters_anchored_meeting']==x['receiver_enabled'] for x in alternatives)
    assert pulse(moves['right',True][309],chosen)
    assert right[310].key(critical)==right[310].key(twin)
    assert all(right[310].offer(p,law)['kind']=='fresh' for p in (critical,twin))
    return {'actual_cross_route_equalities':overlaps,'meeting_permutation_top_to_right':mapping,
            'opposite_original_pair_multiplicity':protected, 'full_menus_306_to_310':detailed,
            'right_309_interventions':alternatives,'right_310_receiver_and_twin':[critical,twin],
            'right_310_legal_offers':len(children(right[310],law))}


def all_small_histories(target, destination):
    def visit(rows,path):
        if rows==destination:
            yield path
            return
        present = set(''.join(rows))
        for pay,third,face in target.menu(rows):
            if face not in destination-rows: continue
            name,=set(face)-set(pay)
            if name not in present and name in 'DE' and face!={'D':'ACD','E':'BCE'}[name]: continue
            if face in ('ACD','BCE') and (third!='+' or pay!={'ACD':'AC','BCE':'BC'}[face]): continue
            action={'payer':pay,'kind':'fresh' if third=='+' else 'old','third_position':name,'row':tuple(face)}
            yield from visit(rows|{face},path+[action])
    yield from visit(frozenset({ABC}),[])


def small(law):
    record=[]
    for nine,suffix in ((NINE,SUFFIX),(frozenset(map(rev,NINE)),tuple(map(rev,SUFFIX)))):
        final=nine|set(suffix)
        target=FixedTarget(final,law)
        all_paths=list(all_small_histories(target,final))
        through_nine = [path for path in all_paths if frozenset(''.join(row['row']) for row in path[:8])|{ABC}==nine]
        assert len(through_nine)==4
        gathered=[]
        for path in through_nine:
            cycles=[(i+2,j+2) for j in range(len(path)) for i in range(j)
                    if pulse(path[i],path[j])]
            consecutive=[(i,j) for i,j in cycles if j==i+1]
            assert consecutive==[(6,7),(11,12)]
            a=set(path[6-2]['row'])|set(path[7-2]['row'])
            b=set(path[11-2]['row'])|set(path[12-2]['row'])
            assert a&b in (set(),{'F'})
            gathered.append({'rows':[''.join(t['row']) for t in path], 'all_old_positions':[i+2 for i,r in enumerate(path) if r['kind']=='old'],
                             'consecutive_pulses':consecutive,'all_pulses_including_intervening':cycles,
                             'common_names_of_consecutive_pulses':sorted(a&b),
                             'earlier_closing_to_later_payer':sorted(set(path[7-2]['row']) & set(path[11-2]['payer']))})
        assert sum(bool(v['common_names_of_consecutive_pulses']) for v in gathered)==2
        record.append({'nine':sorted(nine),'through_nine':gathered,
                       'final_all_spelled_histories':len(all_paths)})
    return record


if __name__=='__main__':
    law=Language(full=True)
    print(json.dumps({'larger':large(law),'smaller':small(law)},indent=2))
