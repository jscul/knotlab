"""Seal each completed phase and summarize degrees of direct and indirect reuse."""
from collections import Counter
from itertools import combinations
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec
import sys

p=Path(__file__).with_name('job.py')
spec=spec_from_file_location('_direct_growth_summary',p)
job=module_from_spec(spec)
spec.loader.exec_module(job)


def donors():
    rows=[job.original.read(job.path('donors',i)) for i in job.growth.GROUPS]
    return {'groups':[{k:r[k] for k in ('group','outcome','seed_count','seed','base_sha256')} for r in rows],
            'comparisons':job.growth.equivalences(rows)}


def sources():
    rows=[]
    for donor in job.original.read(job.OUT/'donor-summary.json')['groups']:
        i=donor['group']
        row=dict(donor,selected=None)
        if donor['outcome']=='selected':
            paths=[job.path('enrollment',i),job.path('source-control',i,True),job.path('formation-readings',i,True)]
            raw,paid,census=map(job.original.read,paths)
            assert raw['decision']==paid.get('source_decision') and (raw['decision'] is not None)==(raw['stop']=='observer')
            row.update(selected=raw['decision'],formation_births=raw['terminal_birth'],formation_draws=len(raw['raw']),
                       counts=census['summary']['counts'],trials=dict(Counter(v['status'] for v in census['attempts'])),
                       receipts=[job.original.reference(f) for f in paths])
        rows.append(row)
    return {'groups':rows}


def census(items):
    return {'readings':len(items),'births':len({(u['group'],u['birth']) for u in items}),
            'histories':sorted({u['group'] for u in items})}


def outcomes():
    sources=job.original.read(job.OUT/'enrollment-summary.json')['groups']
    opened,unopened=[],[]
    halt=False
    for d in sources:
        i=d['group']
        if not d['selected'] or halt:
            assert not job.path('later',i).exists()
            if d['selected']:
                unopened.append(i)
            continue
        group=job.original.read(job.path('summary',i))
        opened.append(group)
        halt=group['decision'] is not None
        assert group['later_births']<=job.growth.USE_CAP and (halt or group['later_births']==job.growth.USE_CAP)
    cells=[dict(group=group['group'],**u) for group in opened for u in group['losses']]
    comparison={}
    for sub,rows in [('direct',[v for v in cells if v['direct']]),('indirect',[v for v in cells if not v['direct']])]:
        full=[v for v in rows if v['exact_16_to_14'] and v['all_survive']]
        comparison[sub]={'all_losses':census(rows),'full_shape_and_survival':census(full),
                         'two_cut_paid_M_D':census([v for v in rows if v['baseline_paid']]),
                         'three_exclusive_same_input':census([v for v in rows if v['raw_three']]),
                         'paid_three':census([v for v in rows if v['paid_three']]),
                         'full_raw_three':census([v for v in full if v['raw_three']]),
                         'full_paid_three':census([v for v in full if v['paid_three']])}
        for n in (1,2,3):
            for name in combinations('MDJ',n):
                comparison[sub]['exclusive_' + ''.join(name)]=census([v for v in rows if set(name)<=set(v['exclusive'])])
    return {'selected_donors':sum(r['outcome']=='selected' for r in sources),'enrolled':sum(r['selected'] is not None for r in sources),
            'formation_births':sum(v.get('formation_births',0) for v in sources),'formation_draws':sum(v.get('formation_draws',0) for v in sources),
            'formation_trials':dict(sum((Counter(v.get('trials',{})) for v in sources),Counter())),
            'opened_groups':[r['group'] for r in opened],'unopened_enrolled_groups':unopened,
            'later_births':sum(v['later_births'] for v in opened),'later_draws':sum(v['later_draws'] for v in opened),
            'readings':sum(v['coverage']['use_panels'] for v in opened),'direct_readings':sum(v['coverage']['direct_panels'] for v in opened),
            'losses':census(cells),'comparison':comparison,'decision':next((dict(group=v['group'],**v['decision']) for v in opened if v['decision']),None),
            'sources':[{'group':v['group'],'selected':v['selected']} for v in sources],
            'open_history_checks':[job.original.reference(job.path('summary',r['group'])) for r in opened]}


if __name__=='__main__':
    operation,=sys.argv[1:]
    action,name={'donors':(donors,'donor-summary'),'enroll':(sources,'enrollment-summary'),'later':(outcomes,'result')}[operation]
    job.write(job.OUT/(name+'.json'),action())
