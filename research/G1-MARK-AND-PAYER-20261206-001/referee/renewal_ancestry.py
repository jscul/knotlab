"""Trace the two previously identified corner payers back through their actual 285/286 holding."""

from gzip import open as gzopen
import json

from inherited import HERE, Language, Patch, reading
from renewal import action_row, positions, pulse
from renewal_controls import following, frozen_dictionary


def status(stage,pair,law):
    pre=stage.offer(pair,law)
    return [len(stage.owners.get(pair,())), None if not pre else pre['kind']]


def main():
    path=HERE.parents[1]/'G1-MARK-AND-PAYER-20261206-001C/large_renewal.json.gz'
    with gzopen(path,'rt') as stream:
        data=json.load(stream)
    law=Language(full=True);donors=frozen_dictionary()
    routes={};moves={}
    for side in ('right','top'):
        route={264:Patch.reference(264)}; inputs={}
        for i,raw in enumerate(data['routes'][side+'_second_reverse']['all_paid_through_313'],265):
            route[i],inputs[i]=following(route[i-1],raw,law,donors)
        routes[side],moves[side]=route,inputs
    true=routes['right'];nominal=moves['right']
    born=nominal[286]
    origin=born['payer']
    corners=tuple(positions(true[306],p) for p in ((145,167),(166,167)))
    assert pulse(nominal[284],nominal[285]) and set(origin)<=set(nominal[285]['row'])
    assert len(set(nominal[285]['row']) & set(born['row']))==2
    issued=[]
    for possible in true[284].menu(law):
        after=true[284].add(possible);reading(after)
        future=after.menu(law)
        same=[w for w in future if w['row']==born['row']]
        # One permitted actual next action can supply an actual held monitored pair if its written knot includes it.
        live=[]
        for alternative in future:
            candidate=after.add(alternative);reading(candidate)
            destinations=[status(candidate,p,law) for p in corners]
            if any(x[0] for x in destinations):
                live.append({'physical_286_action':action_row(after,alternative),'receivers':destinations})
        issued.append({'actual_285':action_row(true[284],possible),
                       'old_pulse_with_284':pulse(nominal[284],possible),
                       'reproduces_actual_285_knot':possible['row']==nominal[285]['row'],
                       'intended_286_payer':status(after,origin,law),
                       'intended_286_row_feasible':len(same),
                       'actual_corner_receivers_at_285':[status(after,p,law) for p in corners],
                       'any_286_payments_producing_held_monitored_receivers':live})
    retained=[]
    for n in (306,307):
        for i,p in enumerate(corners):
            stage=true[n]; selected=stage.offer(p,law)
            assert selected and not routes['top'][n].offer(p,law) and p in routes['top'][n].boundary
            current=stage.add(selected);reading(current)
            second=corners[1-i]
            assert not current.offer(second,law) and second in current.boundary
            pathrows=[]
            for original_stage in range(n,310):
                actual_stage=len(current.rows)
                other=routes['top'][actual_stage]
                pathrows.append({'knots':actual_stage,'original_prefix_stage':original_stage,
                                 'other_twin':status(current,second,law),
                                 'other_twin_in_opposite_equal_age':status(other,second,law),
                                 'opposite_original_still_singly_held':len(current.owners[positions(true[264],(110,155))])==1})
                same=[o for o in current.menu(law) if o['row']==nominal[original_stage+1]['row']]
                if not same: break
                assert len(same)==1
                current=current.add(same[0]);reading(current)
            opposite_post=routes['top'][310]
            other_after=[a for a in opposite_post.menu(law) if a['row']==selected['row']]
            assert len(current.rows)==311 and len(other_after)==1
            newer=opposite_post.add(other_after[0]);reading(newer)
            assert newer.rows==current.rows
            for v in true[264].labels:
                assert newer.labels[v]==current.labels[v]==true[264].labels[v]
            retained.append({'stage':n,'read':action_row(stage,selected),'remaining_twin':second,
                             'paid_merge_approach_after_one_insertion':pathrows,
                             'after_both_originals_are_spent':{'knots':len(current.rows),
                                 'opposite_route_then_same_corner_write_matches':True,
                                 'remaining_twin':status(current,second,law)}})
    print(json.dumps({'actual_284_285_286':[action_row(true[n-1],nominal[n]) for n in (284,285,286)],
                      'intended_286_payer_before_285':status(true[284],origin,law),
                      'opposite_285_intended_286_payer':status(routes['top'][285],origin,law),
                      'actual_286_receivers':[status(true[286],p,law) for p in corners],
                      'controls_including_true_285':issued, 'both_distinct_reads_on_the_existing_approach':retained},indent=2))


if __name__=='__main__':
    main()
