"""Check the original and amended menus by a second root ordering, and reconstruct target histories backwards."""
from collections import Counter, defaultdict, deque
from fractions import Fraction
from functools import cache
from itertools import combinations
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'RANDOM-ORDER-WEAVE-20261206-001/referee'))
import physical_menu as independent
import receiver

TABLE=independent.Table()
# This is why removing the new offers from the second reader recovers the complete old menu.
assert all(endpoint_counts!=(3,3) for _,_,endpoint_counts in TABLE.shapes)


@cache
def full_view_bounds(rows):
    neighbors=defaultdict(set)
    pairs={p for t in rows for p in combinations(t,2)}
    for x,y in pairs:
        neighbors[x].add(y)
        neighbors[y].add(x)
    furthest=0
    for x,y in pairs:
        distances={x:0,y:0}
        work=deque(distances)
        while work:
            now=work.popleft()
            for other in neighbors[now]-distances.keys():
                distances[other]=1+distances[now]
                work.append(other)
        assert len(distances)==len(neighbors)
        furthest=max(furthest,max(distances.values()))
    assert furthest<=10
    return furthest


@cache
def authentic(rows,kind):
    names=tuple(sorted(set(''.join(rows))))
    n={x:i for i,x in enumerate(names)}
    source=independent.Physical([tuple(n[x] for x in t) for t in rows])
    offers,scans=source.offers(TABLE,audit=True)
    reasons={p:why for p,_,why in scans}
    allowed=[]
    for p,z,_ in offers:
        why=reasons[p]
        if kind=='original' and why=='new fresh': continue
        allowed.append((''.join(names[i] for i in p),'+' if z==-1 else names[z],
                        'three_three' if why=='new fresh' else '461'))
    assert source.faithful()
    return tuple(sorted(allowed)),tuple((''.join(names[i] for i in p),d,why) for p,d,why in scans)


@cache
def connected(rows):
    if len(rows)==1: return True
    groups={t:set() for t in rows};at=defaultdict(set)
    for t in rows:
        for p in combinations(t,2):
            for u in at[p]:
                groups[t].add(u);groups[u].add(t)
            at[p].add(t)
    seen={'ABC'};todo=deque(seen)
    while todo:
        u=todo.popleft()
        for w in groups[u]-seen:
            seen.add(w);todo.append(w)
    return len(seen)==len(rows)


@cache
def backward(rows,kind,strict):
    if rows==('ABC',): return {'':1}
    if not connected(rows): return {}
    counts=Counter()
    for t in rows:
        if t=='ABC': continue
        old=tuple(x for x in rows if x!=t)
        old_names=set(''.join(old));new_names=set(t)-old_names
        if len(new_names)>1: continue
        ways=backward(old,kind,strict)
        if not ways: continue
        for p,z,_ in authentic(old,kind)[0]:
            if not set(p)<set(t): continue
            v,=set(t)-set(p)
            if ('+' if v not in old_names else v)!=z: continue
            if strict and v in 'DE' and v not in old_names and p!={'D':'AC','E':'BC'}[v]:continue
            for first,k in ways.items():
                tag=first or (t if t in ('ACD','BCE') else '')
                counts[tag]+=k
    return dict(counts)


def menu_path(path,kind):
    rows=('ABC',);weight=Fraction(1);steps=[]
    for p,t in path:
        m, _=authentic(rows,kind)
        v,=set(t)-set(p)
        z='+' if v not in ''.join(rows) else v
        assert any((a,b)==(p,z) for a,b,_ in m)
        steps.append({'payer':p,'third':z,'write':t,'all_paid_offers':m})
        weight/=len(m)
        rows=tuple(sorted((*rows,t)))
    return rows,steps,weight


def removal_controls(kind):
    retained=[]
    for suffix in ((),('BEK',),('ADK',),('BEK','CEL'),('ADK','CDL'),('BEK','ABL'),('ADK','ABL')):
        rows=tuple(sorted((*receiver.BASE,*suffix)))
        actual=authentic(rows,kind)[0]
        assert actual==receiver.menu(rows,kind)
        counts=backward(rows,kind,True)
        assert set(counts)=={'ACD','BCE'}
        retained.append({'roster':rows, 'both_core_orders':counts, 'paid':actual,
                         'pair_multiplicities':{p:receiver.spent_pair_table(rows)[p] for p in ('CE','CD','AD','BE')}})
    old=json.loads((HERE.parent/'G1-MARK-AND-PAYER-20261206-001B'/'checks.json').read_text())
    sample=old['previous_nine_class_control']['equal_size_unprotected_example']
    rows=tuple(sorted(sample['nine_knots']))
    before=backward(rows,kind,True)
    offers=authentic(rows,kind)[0]
    p=sample['first_payer']
    assert (p,'+','461') in offers and len(before)==2
    after=tuple(sorted((*rows,''.join(sorted(p+'K')))))
    after_offers=authentic(after,kind)[0]
    assert (sample['second_payer'],'+','461') in after_offers
    return {'mark_erased_with_retained_paid_outputs':retained,
            'equally_large_unprotected_lawful_source':{'rows':rows,'source_histories':before,
               'nine_menu':offers,'ten_after_first_payment':after,'ten_menu':after_offers,
               'ten_source_histories':backward(after,kind,True)},
            'original_22_roster_source_control':old['previous_nine_class_control']['checks']}


def main():
    data=json.loads((HERE/'result.json').read_text());out={}
    for side in data['laws']:
        kind=side['law'];seen=set();checks=0;timing={};max_root_radius=0
        branch_probability={():Fraction(1)}
        stop=Counter();by_depth={}
        for level in side['levels']:
            for c in level['cases']:
                rows=tuple(c['current_rows']); path=tuple(c['path']); seen.add(rows)
                max_root_radius=max(max_root_radius,full_view_bounds(rows))
                m,aud=authentic(rows,kind)
                assert list(m)==[(x['payer'],x['third'],x['permission']) for x in c['current_menu']]
                mr,_=authentic(receiver.reuse.mirror_rows(rows),kind)
                assert set(mr)=={(receiver.reuse.mirror(p),receiver.reuse.mirror(z),why) for p,z,why in m}
                n,c2=backward(rows,kind,True),backward(rows,kind,False)
                assert set(n)==set(c['core_orders']) and c2==c['only_knot_order_scored']
                for key,v in c['core_orders'].items():
                    assert v=='reachable' or n[key]==v
                checks+=2
                if path:
                    branch_probability[path]=branch_probability[path[:-1]]/timing[path[:-1]]
                timing[path]=len(m)
                if not m: stop[len(path)]+=branch_probability[path]
                if len(path)==level['added'] and len(path)<4 and path not in by_depth:
                    by_depth[path]=(n,c2)
        out[kind]={'paid_menu_checks_including_mirrors':checks,'distinct_named_forward_rosters':len(seen),
                   'complete_history_count_checked_from_last_knot':True,'paid_histories_per_spelling_by_depth':[x['paid_histories_per_spelling'] for x in side['levels']],
                   'five_anchored_classes_per_spelling_by_depth':[x['classes_fixing_only_core_five'] for x in side['levels']],
                   'shared_five_anchored_classes_across_the_two_supplied_starts':[x['shared_five_anchored_classes_between_supplied_nine_starts'] for x in side['levels']],
                   'first_finite_stop_probability_by_additional_writes':{d:str(q) for d,q in stop.items()},
                   'probability_stopped_through_fifteen_given_either_nine':str(sum(stop.values(),Fraction(0))),
                   'maximum_name_steps_from_any_rooted_pair_to_any_name':max_root_radius,
                   'independent_deletion_and_same_size_controls':removal_controls(kind),
                   'first_states_strict_and_literal_order_counts':{' / '.join(h) or 'at nine':c for h,c in by_depth.items()}}
        if kind=='changed':
            probes=[]
            for suffix in [(('BE','BEK'),('AB','ABL')),(('BE','BEK'),('CE','CEL'),('AB','ABM'))]:
                hists=receiver.all_start_histories(receiver.FORWARD,kind)
                for approach in hists:
                    end,steps,weight=menu_path((*approach,*suffix),kind)
                    paid,scans=authentic(end,kind)
                    assert not paid and all(reason=='no old donor' for _,_,reason in scans)
                    probes.append({'terminal_rows':end,'approach':receiver.trail_card(approach),'suffix':receiver.trail_card(suffix),
                                   'denominators':[len(x['all_paid_offers']) for x in steps],'one_paid_history_probability':str(weight),
                                   'all_final_singly_held_pairs':scans})
            out[kind]['verified_early_finite_stops']=probes
    (HERE/'verification.json').write_text(json.dumps(out,indent=1)+'\n')
    print({k:(v['paid_menu_checks_including_mirrors'],v['first_finite_stop_probability_by_additional_writes']) for k,v in out.items()})


if __name__=='__main__': main()
