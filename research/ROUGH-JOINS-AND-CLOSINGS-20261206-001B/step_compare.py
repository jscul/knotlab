"""Compare the prescribed root groups, retaining both mass and distance-to-selvage eligibility."""

from collections import Counter
from statistics import median
import json

from doubled import HERE, METRICS
from panel import SIZES, read_gz


def group_summary(tapes,group):
    populations=[p['populations'][group] for p in tapes]
    readings=[[p['roots'][str(v)] for v in p['root_ids'][group]] for p in tapes]
    def tape_medians(f):
        return [median(f(v) for v in t) for t in readings if t]
    counts={}
    for mode in ('mass','inside'):
        count=Counter()
        for t in readings:
            for root in t:
                fit=root['fits'][mode]
                count['no_window' if fit is None else fit['read']]+=1
        counts[mode]=dict(count)
    growth={}
    for radius in (2,4,8,16):
        stats={}
        for mode in ('mass','inside'):
            per_tape=[[v['doublings'][str(radius)]['alpha'] for v in t if v['doublings'][str(radius)][mode]] for t in readings]
            med=[median(t) for t in per_tape if t]
            stats[mode]={'tapes':len(med),'roots':sum(map(len,per_tape)),'median_of_tape_medians':median(med) if med else None}
        growth[radius]=stats
    return {'number_tapes':len(tapes),'roots':sum(map(len,readings)),'median_population':median(populations),
            'median_tape_median_boundary_steps':median(tape_medians(lambda v:v['boundary_steps'])),
            'median_tape_median_eccentricity':median(tape_medians(lambda v:v['eccentricity'])),
            'median_balls_per_tape':{r:tape_medians(lambda v:v['balls'][r]) for r in (4,8,16)},
            'fit_votes':counts,'eligible_doublings':growth}


def main():
    groups={s:{'equal':[],'doubled':[]} for s in SIZES}
    for seed in range(16):
        left=read_gz(METRICS/'receipts'/f'tape_{seed:02d}.json.gz')
        right=read_gz(HERE/'receipts'/f'step_{seed:02d}.json.gz')
        for label,step in right.items():
            m=int(label)
            groups[m]['doubled'].append(step)
            groups[m]['equal'].append(left['sizes'][label]['steps'])
    data={}
    for s,arms in groups.items():
        row={}
        for arm,tapes in arms.items():
            depths=[max(map(int,record['depth_to_selvage_hist'])) for record in tapes]
            row[arm]={'maximum_depth_to_selvage_by_tape':depths,
                      'root_groups':{g:group_summary(tapes,g) for g in ('seed','grown','interior','boundary')}}
        data[s]=row
    (HERE/'steps.json').write_text(json.dumps(data,indent=1)+'\n')


if __name__=='__main__':main()
