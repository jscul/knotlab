"""Match the two repeated raw laws to the actual parents, takes and fresh distinctions."""
import argparse
import json
from time import perf_counter

from panel import HERE, ROOT, initial, pm


def trace(pilot):
    started=perf_counter()
    all_maps=json.loads((HERE/'pattern_counts.json').read_text())['stages']
    maps={row['start']:row['pattern'] for row in all_maps if row['round']==12}
    census=json.loads((ROOT/'research/FORBID-EDITS-20261126-001/starts.json').read_text())
    law=pm.Law(take='MET',choice='NEWEST',treatment='CANCEL-OFFSHOOT',ration='FLOOR0')
    report=[]
    for entry, (a,b,c,levels) in sorted(maps.items())[:1 if pilot else None]:
        state=initial(census[entry])
        u,v=levels[0]
        template=[frozenset((a,b,c)),frozenset((b,u,v))]
        founders=[]
        for k in template:
            found=[j for j,p in enumerate(state.places) if frozenset(p)==k]
            assert len(found)==1
            founders.extend(found)
        holders=list(state.holders[a])
        assert founders[0] in holders and any(j not in founders for j in holders)
        parent_ids=[founders[1]]*2
        births=[]
        for t in range(1,13):
            step=pm.round_step(state,law)
            level=[]
            for col in range(2):
                loose=levels[t-1][col]
                take=a if t==1 else levels[t-2][1-col]
                fresh=levels[t][col]
                matching=[k for k in step['births'] if k['fresh']==[fresh]]
                assert len(matching)==1
                record=matching[0]
                assert record['kind']=='offshoot' and record['parents']==[parent_ids[col]]
                assert record['loose']==[loose] and record['rule_takes']==[take]
                assert record['shared_at_start']==[take] and not record['given_shared']
                assert sorted(state.places[record['id']])==sorted([loose,take,fresh])
                parent_ids[col]=record['id']
                level.append(record['id'])
            births.append(level)
        alone=pm.from_stars([sorted(s) for s in template])
        source_names=sorted(set.union(*(set(s) for s in template)))
        only=pm.round_step(alone,law)
        copied_takes=[source_names[d] for r in only['births'] for d in r['rule_takes']]
        assert a not in copied_takes
        report.append(dict(census_entry=entry, start_laws=founders, first_take=a,
                           starting_holders_of_first_take=holders, two_births_by_round=births,
                           isolated_two_start_laws_first_round_births=len(only['births']),
                           isolated_two_start_laws_takes=copied_takes))
    return dict(reused_growth_engine='pm.py', histories=report,
                matched_one_parent_births=sum(len(r['two_births_by_round'])*2 for r in report),
                isolated_starts_making_specified_first_takes=0,seconds=round(perf_counter()-started,3))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot',action='store_true')
    opt=p.parse_args()
    ans=trace(opt.pilot)
    (HERE/('births_pilot.json' if opt.pilot else 'births.json')).write_text(json.dumps(ans,indent=2)+'\n')
    print(ans['matched_one_parent_births'],ans['seconds'])
