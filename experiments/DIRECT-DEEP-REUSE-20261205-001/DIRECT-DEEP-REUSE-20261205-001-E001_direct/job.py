"""Source-blind enrollment and ordered continuation of the direct deeper-use test."""
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / 'artifacts' / FAMILY.parent.name / FAMILY.name
RECORD = ROOT / 'research' / FAMILY.parent.name
PARENT_ID = 'PAID-AND-DEEP-REUSE-20261205-001'
PARENT = ROOT / 'experiments' / PARENT_ID / (PARENT_ID+'-E001_two_arms')
DESIGN = '480ae3c608120f307caa37cc31348b387b278c50'
PARAMS = {}


def module(name, where):
    spec=spec_from_file_location('_direct_study_'+name,where/(name+'.py'))
    value=module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


growth=module('growth',FAMILY)
previous=module('job',PARENT)
actual=module('actual',FAMILY)
original=growth.registered()
write=previous.write


def path(stem, group, compressed=False):
    suffix='json.gz' if compressed else 'json'
    return OUT/stem/f'group-{group}.{suffix}'


def setup(params):
    PARAMS.update(params)


def cases():
    phase=PARAMS['phase']
    groups=(int(PARAMS['group']),) if 'group' in PARAMS else growth.GROUPS
    if phase=='later' and len(groups)!=1:
        raise ValueError('Open exactly one continuation at a time')
    for i in groups:
        yield f'{phase}-{i}',i


def select_paid(base,births,row,events,founders,attempt):
    paid=previous.Paid(base,births,row,events)
    baseline=paid.prepare(False)
    attempt.update(baseline_status=baseline['status'],status=baseline['status'])
    if not baseline['passes']:
        return None
    for f,item in zip(founders,attempt['founders'],strict=True):
        if not f['raw_passes']:
            continue
        ctrl=actual.Actual(base,births,row,events,f)
        locked=ctrl.lock()
        item.update(status=locked['status'],selection=locked.get('selection'))
        if locked.get('first_failure'):
            item['first_failure']=locked['first_failure']
        if locked['passes']:
            return f,paid,ctrl
    attempt['status']='no_lawful_actual_payer_J_comparison'
    return None


def enroll(group,donor):
    base=tuple(map(tuple,donor['base']))
    events,attempts,chosen=[],[],{}
    with previous.Reader(base) as reader:
        def observe(birth,knot,stage,*,offer):
            events.append(offer)
            rows=reader.source_candidates(birth,knot,stage,offer=offer)
            births=tuple(map(tuple,stage[len(base):]))
            for row in rows:
                desc=previous.source_id(row)
                founders=sorted(actual.formation(base,births,row,events),key=lambda f:f['g'])
                trial=dict(desc,founders=[dict(previous.founder_id(f),raw_passes=f['raw_passes']) for f in founders])
                attempts.append(trial)
                if not any(f['raw_passes'] for f in founders):
                    trial['status']='J_not_essential' if founders else 'no_earlier_grown_operand'
                    continue
                result=select_paid(base,births,row,events,founders,trial)
                if not result:
                    continue
                f,paid,control=result
                trial['status']='selected'
                reader.select_source(row)
                decision={'source':desc,'founder':previous.founder_id(f),'baseline':paid.prepare(False)['baseline']['selection'],
                          'J_choice':control.lock()['selection']}
                chosen.update(source=row,source_decision=decision,paid=paid.receipts(),J=control.receipts())
                return decision
            return None

        ledger=path('enrollment',group)
        physical=growth.enroll(group,donor=donor,observer=observe,path=ledger)
        census={'group':group,'prefixes':reader.prefixes,'summary':reader.summary(),
                'canonical_sources':[{k:row[k] for k in ('source_birth','quartet','old_excluded','starting_restorations')}
                                     for row in reader.source_rows],'attempts':attempts}
    form=path('formation-readings',group,True)
    write(form,census)
    write(path('source-control',group,True),dict(enrollment=original.reference(ledger),formation_readings=original.reference(form),
                                                 stage_sha256=physical['stage_sha256'],**chosen))
    return {'group':group,'births':physical['terminal_birth'],'raw_draws':len(physical['raw']),'selected':physical['decision'],
            'trials':dict(Counter(t['status'] for t in attempts)),'coverage':census['summary']['counts']}


def replay_source(reader,base,physical):
    chosen=physical['decision']
    stage=list(base)
    events=physical['accepted_events']
    for i,(law,event) in enumerate(zip(physical['births'],events,strict=True),1):
        stage.append(tuple(law))
        options=reader.source_candidates(i,law,tuple(stage),offer=event)
    source,=(row for row in options if previous.source_id(row)==chosen['source'])
    reader.select_source(source)
    births=physical['births']
    f,=(u for u in actual.formation(base,births,source,events) if previous.founder_id(u)==chosen['founder'])
    paid=previous.Paid(base,births,source,events)
    baseline=paid.prepare(False)
    ctrl=actual.Actual(base,births,source,events,f)
    lock=ctrl.lock()
    original.require(lock['passes'] and baseline['passes'] and original.encode(lock['selection'])==original.encode(chosen['J_choice'])
                     and original.encode(baseline['baseline']['selection'])==original.encode(chosen['baseline']),
                     'The formation choices fail exact replay')
    return paid,ctrl


def classify(loss,j,baseline,md_step,j_step):
    signed=[(r['after_sibling_on_same_original'],r['before_lost']) for r in loss['original_supports']]
    cuts=['M' if k=='omit_source' else 'D' for k in loss['restoring_cuts']]
    exclusive=['M' if k=='omit_source' else 'D' for k in loss['old_quartet_only_cuts']]
    if j['J_restores_both']:
        cuts.append('J')
    if j['J_Q_exclusive']:
        exclusive.append('J')
    direct=loss['holder'] in loss['knot']
    assert direct==loss['offer_contains_holder']
    all_originals=all(a==b and b>0 for a,b in signed)
    assert all_originals==loss['every_supporting_original_survives']
    same_inputs=all(a>0 for a,b in signed)
    full_raw=direct and loss['exact_16_to_14'] and all_originals and len(exclusive)==3
    passes=j['passes'] and direct and all_originals and loss['exact_16_to_14']
    assert j['raw_passes']==(len(exclusive)==3 and same_inputs)
    drawn=tuple(loss['offer']['held_pair'])
    return {'birth':loss['birth'],'knot':loss['knot'],'axes':loss['axes'],'holder':loss['holder'],
            'slot':loss['replaced_slot'],'signs':[loss['word'],loss['complement']],
            'before':loss['before_mask'].bit_count(),'after':loss['after_mask'].bit_count(),
            'direct':direct,'exact_16_to_14':loss['exact_16_to_14'],'survivors_and_supports':signed,
            'same_input':same_inputs,'all_survive':all_originals,'restore':cuts,'exclusive':exclusive,
            'raw_three':j['raw_passes'],'full_raw_direct':full_raw,'baseline_paid':baseline and baseline['passes'],
            'J_status':j['status'],'J_raw_status':j['raw_status'],'paid_three':j['passes'],
            'drawn_pair':drawn,'drawn_held_in_baseline_at_N':drawn in md_step['common_public_pairs'],
            'baseline_chronology':md_step['lawful_through_birth'],
            'J_chronology':bool(j_step['paid'] and j_step['paid']['passes']),
            'drawn_held_in_J_at_N':j_step['drawn_pair_held_in_J'],'primary':passes}


def later(group,donor):
    base=tuple(map(tuple,donor['base']))
    formation=original.read(path('enrollment',group))
    losses=[]
    counts=Counter()
    with previous.Reader(base) as reader:
        paid,ctrl=replay_source(reader,base,formation)
        def observe(birth,knot,stage,*,offer):
            md=paid.advance(knot,offer)['baseline']
            j_step=ctrl.advance(knot,offer)
            seen=reader.read_later(birth,knot,stage,offer=offer)
            counts['direct_panels']+=sum(p['offer_contains_holder'] for p in seen['panels'])
            winner=None
            for loss in sorted(seen['losses'],key=lambda v:(v['holder'],v['replaced_slot'],v['word'])):
                checked=None
                j=ctrl.test(loss)
                if loss['outcome'] in ('fixed_input_reuse','exact_match'):
                    drawn=tuple(offer['held_pair'])
                    chosen=drawn if drawn in paid.common_pairs('baseline') else None
                    checked=paid.test(loss,common_payer=chosen)
                    j=ctrl.test(loss,checked)
                item=classify(loss,j,checked,md,j_step)
                losses.append(item)
                if item['primary'] and winner is None:
                    winner=item
            return winner
        real=growth.later(group,donor=donor,enrollment=formation,observer=observe,path=path('later',group))
        census=dict(reader.summary()['counts'],**counts)
        summary={'group':group,'source':formation['decision'],'starting_age':formation['terminal_birth'],
                 'terminal_birth':real['terminal_birth'],'later_births':len(real['new_accepted_events']),
                 'later_draws':len(real['raw'])-len(formation['raw']),'decision':real['decision'],
                 'coverage':census,'losses':losses,'paid_endpoint':paid.finish(),'J_first_failure':ctrl.first_paid_failure}
        write(path('later-readings',group,True),{'prefixes':reader.prefixes,'readings':reader.later_rows,
                                                 'paid':paid.receipts(),'J':ctrl.receipts(),'summary':summary})
        write(path('summary',group),summary)
    return {k:summary[k] for k in ('group','later_births','terminal_birth','decision','coverage')}


def run(case_id,group):
    phase=PARAMS['phase']
    original.check_seal(DESIGN,(RECORD/'preregistration.md',FAMILY/'contract.json'))
    original.check_seal(PARAMS['code'],tuple(FAMILY/(name+'.py') for name in ('actual','growth')))
    original.check_seal(PARAMS.get('driver',PARAMS['code']),(FAMILY/'job.py',))
    if phase=='donors':
        d=growth.select_donor(group,path=path('donors',group))
        return {k:d[k] for k in ('group','outcome','seed_count','seed','base_sha256')}
    donorfile=path('donors',group)
    original.check_seal(PARAMS['donors'],(donorfile,OUT/'donor-summary.json'))
    donor=original.read(donorfile)
    if donor['outcome']!='selected':
        return {'group':group,'status':'no eligible donor'}
    if phase=='enroll':
        return enroll(group,donor)
    if phase!='later':
        raise ValueError(phase)
    sourcefile=OUT/'enrollment-summary.json'
    original.check_seal(PARAMS['sources'],(sourcefile,path('enrollment',group),
                         path('source-control',group,True),path('formation-readings',group,True)))
    records=original.read(sourcefile)['groups']
    for row in records:
        if row['group']<group and row['selected']:
            previous_group=original.read(path('summary',row['group']))
            original.require(not previous_group['decision'],'A previous history already satisfied the registered stop')
    if not records[group]['selected']:
        return {'group':group,'status':'no enrolled source'}
    return later(group,donor)
