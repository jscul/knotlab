"""Exhaust the two registered, counterfactual next writes at the fixed stage 129."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import ExitStack
from fractions import Fraction
import gzip
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from subprocess import check_output
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
PRIOR = 'GROWN-RECURSION-20261205-001C'
PRIOR_FAMILY = Path(PRIOR) / (PRIOR + '-E001_allholders')
RELEASE = 'd18b33d693108e15ca4c3eb80ff57fdabecdbb76'
DESIGN = '79972580295c4e7a92f12466d043362bf2f87214'
PREDICTED = (26, 46)
CLOCK, FRESH, HOLDER = 129, 70, 68
KNOWN = (44, 46)
N = (4, 68, 70)
BEFORE_SHA = '7196c10a8dbeb9120721dbdcaf5aca762229d38dc1c1bf5b871bd843df350a70'
CALIBRATION = ROOT / 'research' / TICKET / 'calibration'


def git_bytes(seal, path):
    return check_output(['git', 'show', f'{seal}:{path.as_posix()}'], cwd=ROOT)


def prior_job():
    folder = Path('experiments') / PRIOR_FAMILY
    for filename in ('census.py', 'job.py'):
        path = folder / filename
        if (ROOT/path).read_bytes() != git_bytes(RELEASE, path):
            raise ValueError(f'The sealed dependency changed: {path}')
    sys.path.insert(0,str(ROOT/folder))
    path = ROOT/folder/'job.py'
    spec = spec_from_file_location('closed_census_job_for_130',path)
    lib = module_from_spec(spec)
    spec.loader.exec_module(lib)
    return lib


cjob = prior_job()
census = cjob.census
sat = census.sat
need = census.need


def material():
    scope = cjob.inputs()
    anchors, actual, refs = cjob.history(scope, 0, [CLOCK+1, CLOCK+2])
    context = anchors[CLOCK+1]
    stage = context['physical']
    need(len(stage) == 34 + CLOCK and sat.stamp(stage) == BEFORE_SHA and context['width'] == FRESH
         and not context['prior_stops'], 'Incorrect or unpaid departure stage')
    original = tuple(map(tuple,actual['births']))[CLOCK-99]
    need(original == (*KNOWN,FRESH), 'Supplied historical introduction changed')
    prior = json.loads(gzip.decompress(git_bytes(RELEASE,Path('artifacts')/PRIOR_FAMILY/'census.json.gz')))
    rows = {r['before_birth']:r for r in prior['rows'] if r['stream']==0 and r['before_birth'] in (CLOCK+1,CLOCK+2)}
    row = rows[CLOCK+1]
    need(row['stage_sha256']==BEFORE_SHA and row['held_pairs']==306 and row['counts']['paid_primary_options']==0
         and row['counts']['paid_core_options']==0 and not row['prior_paid_stops'],'Old-only exclusion cannot be used')
    arms = cjob.reconstructed_arms(scope,context)
    sat.verify_maps(stage,scope['cuts'],arms,FRESH)
    return scope,arms,stage,refs,rows


def incidence(stage):
    out = defaultdict(dict)
    for i,law in enumerate(stage):
        for left,right in combinations(law,2):
            other = next(n for n in law if n not in (left,right))
            out[left,right][other]=i
    common = defaultdict(list)
    for funding,thirds in out.items():
        for x,z in combinations(sorted(thirds),2):
            common[x,z].append({'common_pair':funding,'supporting_indices':(thirds[x],thirds[z])})
    return out, common


def intro(pair, arms, indexes, order, *, native=None):
    law = (*pair,FRESH)
    evidence = {}
    for role in order:
        arm = arms[role]
        mapped_pair, mapped = arm.names(pair), arm.names(law)
        held, common = indexes[role]
        available = tuple(sorted(held.get(mapped_pair,{}).values()))
        enemies = common.get(mapped_pair,[])
        fresh_index = max(map(max,arm.stage))+1
        need(mapped[-1]==fresh_index and tuple(sorted(mapped))==mapped and len(set(mapped))==3
             and arm.first_failure is None,'Paid introduction does not append the next fresh identity')
        result = {'mapped_pair':mapped_pair,'new_name':fresh_index,'paying_indices':available,
                  'common_pair_obstructions':enemies,'before_sha256':sat.stamp(arm.stage),
                  'after_sha256':sat.stamp(arm.stage+(mapped,)), 'paid':bool(available),
                  'whole_gate_passes_by_fresh_criterion':not enemies,'passes':bool(available) and not enemies}
        if native is not None:
            check = native.check(arm.stage + (mapped,))
            need(check['passes']==(not enemies), 'Fresh-literal proof and full native gate disagree')
            result['native_gate']=check
        evidence[role]=result
    return {'donor':pair,'first_law':law,'all_seventeen':all(v['passes'] for v in evidence.values()),
            'failing_roles':{r:('payer_missing' if not v['paid'] else 'whole_stage_gate_failed')
                             for r,v in evidence.items() if not v['passes']},'arms':evidence}


def extended(arms, law, first, *, permit_historical_failure=False):
    need(first['all_seventeen'] or permit_historical_failure,'Refused introduction cannot be extended')
    result={}
    for role, arm in arms.items():
        nxt=arm.fork(role)
        if first['arms'][role]['passes']:
            nxt.stage=arm.stage+(arm.names(law),)
        else:
            nxt.first_failure={'birth':130,'reason':first['failing_roles'][role]}
        result[role]=nxt
    return result


def coalesce(rows):
    """A law and payer are a raw event, even if multiple holders or signs validate it."""
    unique={}
    for row in rows:
        key=tuple(row['knot']),tuple(row['payer'])
        need(key not in unique,'A raw spelling was counted twice')
        unique[key]=row
    return unique


def checked_pay(law, held, arms, order, thirteen, book):
    """Refuse an already written mapped law before invoking the whole-stage gate."""
    repeated={}
    for role in order:
        arm=arms[role]
        mapped=arm.names(law)
        if arm.first_failure is None and mapped in arm.stage:
            repeated[role]=tuple(i for i,k in enumerate(arm.stage) if k==mapped)
    if not repeated:
        return census.pay(law,held,arms,order,thirteen,book)

    pairs=[p for p in combinations(law,2) if p in held]
    by_pair={p:{} for p in pairs}
    for role in order:
        arm=arms[role]
        if role not in repeated:
            # The inherited implementation pays each independent roster on its real map.
            single=census.pay(law,held,{'physical':arm},('physical',),('physical',),book)
            for row in single:
                by_pair[row['payer']][role]=row['arms']['physical']
            continue
        for pair in pairs:
            mapped_pair=arm.names(pair)
            donors=tuple(i for i,k in enumerate(arm.stage) if set(mapped_pair)<set(k))
            by_pair[pair][role]={'mapped_pair':mapped_pair,'mapped_knot':arm.names(law),'donors':donors,
                                 'passes':False,'reason':'repeat_written_law','prior_roster_indices':repeated[role]}
    return [{'payer':pair,'third':next(v for v in law if v not in pair),'physical':rows['physical']['passes'],
             'all_seventeen':all(rows[r]['passes'] for r in order),
             'governing_thirteen':all(rows[r]['passes'] for r in thirteen),'arms':rows,'unreached_arms':()}
            for pair,rows in by_pair.items()]


def options(stage, arms, scope, book, *, named_only=False):
    order, thirteen, cuts = (scope[k] for k in ('order','thirteen','cuts'))
    need(len(stage)==34+CLOCK+1 and max(map(max,stage))==FRESH,'Wrong candidate menu clock')
    born = census.holder_clock(stage)
    need(set(born)==set(range(60,71)) and born[FRESH]==130 and born[HOLDER]==123,'Postmark holder omitted')
    raw={n:tuple(k for i,k in enumerate(stage) if i not in cuts[n]) for n in census.SOURCES}
    held={p for k in stage for p in combinations(k,2)}
    need(len(held)==308,'A paid fresh introduction must add two real pairs')
    alive={r:a for r,a in arms.items() if a.first_failure is None}
    sat.verify_maps(stage,cuts,alive,FRESH+1)
    counts, misses, support = Counter(),Counter(),{}
    choices={}
    if not named_only:
        with ExitStack() as stack:
            choices=census.scan_options(stack,stage,born,raw,held,counts,misses)
    needy={k:set(panels) for k,panels in choices.items() if FRESH in k}
    dropped=sum(len(panels) for k,panels in choices.items() if FRESH not in k)
    # Irrespective of pruning, explicitly inspect the old source's named closing.
    # The two old-holder sectors were complete at 129 and every old state lifts.
    with ExitStack() as stack:
        before=sat.solver(stack,stage)
        need(sat.whole_mask(before,(46,HOLDER,44,58))==65535,'Named before table changed')
    needy.setdefault(N,set()).add((HOLDER,'0100'))
    if not named_only:
        needy[N].add((HOLDER,'0000'))
    exact, issued, tagged = [],[],None
    for law, watchers in sorted(needy.items()):
        physical_repeat=law in stage
        panels=[] if physical_repeat else census.read_option(stage,raw,law,watchers,counts,misses,support)
        original=[p for p in panels if p['raw_core']]
        if law==N or original:
            payers = held & {(4,68)} if named_only else held
            spells=checked_pay(law,payers,arms,order,thirteen,book)
        else:
            spells=[]
        if law==N:
            with ExitStack() as stack:
                post=sat.solver(stack,stage if physical_repeat else stage+(law,))
                after_mask=sat.whole_mask(post,(46,HOLDER,44,58))
                retained={w:hex(census.witness(post,sat.pins((46,HOLDER,44,58),w)))
                          for w in ('0100','1011') if after_mask & (1<<int(w,2))}
            tagged={'physical_repeat':physical_repeat,'post_mask':after_mask,'surviving_named_word_states':retained,
                    'scored_panels':panels,'spellings':spells,
                    'qualifying_named_payers':[s['payer'] for s in spells if s['all_seventeen'] and
                       any(p['holder']==HOLDER and p['raw_primary'] and set(p['words'])=={'0100','1011'} for p in panels)]}
        if panels:
            exact.append({'knot':law,'panels':panels,'spells':spells})
        winning=[{'holder':p['holder'],'words':p['words'],'strongest':p['raw_strongest']}
                 for p in panels if p['raw_primary']]
        if winning:
            issued.extend({'knot':law,'payer':s['payer'],'third':s['third'],'panels':winning}
                          for s in spells if s['all_seventeen'])
    need(tagged is not None,'The distinguished candidate was lost from the menu')
    unique=coalesce(issued)
    return {'before_birth':131,'named_only':named_only,'born':born,'eligible_holder_count':len(born),'held_distinct_pairs':len(held),
            'structural_old_only_panels_discharged_by_source129':dropped,
            'structural_candidates_with_70':{','.join(map(str,k)):sorted(v) for k,v in choices.items() if FRESH in k},
            'distinct_laws_examined_including_named':len(needy),'counts':dict(counts),'failure_counts':dict(misses),
            'named':tagged,'exact':exact,'qualified':sorted(unique.values(),key=lambda s:(min(p['holder'] for p in s['panels']),s['knot'],s['payer'])),
            'ordered_ties':sorted(({'holder':p['holder'],'words':p['words'],'knot':s['knot'],'payer':s['payer']} for s in unique.values() for p in s['panels']),
                                  key=lambda r:(r['holder'],r['knot'],r['payer'],r['words'])),
            'any_holder_count':len(unique),'holder68_count':sum(any(p['holder']==HOLDER for p in s['panels']) for s in unique.values())}


def pilot():
    began=perf_counter()
    scope,arms,stage,refs,prior=material()
    paid=scope['order']
    indexes={r:incidence(a.stage) for r,a in arms.items()}
    book=census.sat.gate_book()
    seconds={'source':perf_counter()-began}
    now=perf_counter()
    known=intro(KNOWN,arms,indexes,paid,native=book)
    need(set(known['failing_roles'])=={'omit_65','fresh_null_65'} and all(v=='payer_missing' for v in known['failing_roles'].values()),
         'Historical payment failure changed')
    seconds['historical_intro_native_17']=perf_counter()-now
    # This is the already issued C row. No closing on an alternate donor is read in the pilot.
    now=perf_counter()
    checked=options(stage+(known['first_law'],),extended(arms,known['first_law'],known,permit_historical_failure=True),scope,book)
    earlier=next(v for v in prior[131]['exact_comparisons'] if tuple(v['knot'])==N)
    old=earlier['panels'][0]
    got=next(p for p in checked['named']['scored_panels'] if p['holder']==HOLDER)
    need(old['raw_strongest']==got['raw_strongest'] and set(old['words'])==set(got['words'])=={'0100','1011'}
         and all(got['signed'][w]['pre_originals']==old['signed'][w]['sibling_originals']==49 for w in got['words'])
         and any(s['physical'] and not s['all_seventeen'] for s in checked['named']['spellings'])
         and not checked['qualified'],'Known unoffered C closing does not reproduce')
    seconds['historical_second_all_holders']=perf_counter()-now
    first=None
    tried=[]
    now=perf_counter()
    for pair in sorted(indexes['physical'][0]):
        choice=intro(pair,arms,indexes,paid)
        tried.append(pair)
        if choice['all_seventeen']:
            first=intro(pair,arms,indexes,paid,native=book)
            break
    need(first is not None and first['donor']!=KNOWN,'No lawful calibration introduction')
    seconds['first_syntax_legal_native_17']=perf_counter()-now
    return {'scope':'source129, the released 44,46 historical branch, and only the first fully legal introduction',
            'C_seal':RELEASE,'source_sha256':sat.stamp(stage),'physical_held_pairs':len(indexes['physical'][0]),
            'source_prior':{'after_129_zero_paid_primary':prior[130]['counts']['paid_primary_options'],
                            'archived_prefix':refs},'known_intro':known,'known_131':checked,
            'calibration_intro_attempts':tried,'calibration_intro':first,'alternate_endpoint_queries':0,
            'timing':seconds,'new_proposal_draws':0}


def repeat_pilot():
    from types import SimpleNamespace
    scope,arms,stage,_,prior=material()
    order=scope['order']
    book=census.sat.gate_book()
    index={r:incidence(a.stage) for r,a in arms.items()}
    pair=(4,68)
    rank=1+sorted(index['physical'][0]).index(pair)
    root=intro(pair,arms,index,order,native=book)
    need(rank==57 and root['all_seventeen'] and root['first_law']==N,'Incorrect repeat fixture')
    grown=extended(arms,N,root)
    sat.verify_maps(stage+(N,),scope['cuts'],grown,71)
    class CountingBook:
        calls=0
        def check(self, roster):
            self.calls+=1
            return book.check(roster)
    repeat_gate=CountingBook()
    blocked=checked_pay(N,set(combinations(N,2)),grown,order,scope['thirteen'],repeat_gate)
    repeated_gate_count=repeat_gate.calls
    need(len(blocked)==3 and repeated_gate_count==0 and all(
        p['arms'][r]['reason']=='repeat_written_law' and p['arms'][r]['prior_roster_indices']==(len(grown[r].stage)-1,)
        and p['arms'][r]['mapped_knot']==grown[r].names(N) and p['arms'][r]['donors'] for p in blocked for r in order),
        'The physical repeat was not rejected on every mapped spelling')
    archived=intro(KNOWN,arms,index,order)
    original=extended(arms,archived['first_law'],archived,permit_historical_failure=True)
    charged=checked_pay(N,{(4,68)},original,order,scope['thirteen'],book)[0]
    sealed=next(z for z in prior[131]['exact_comparisons'] if tuple(z['knot'])==N)['spellings'][0]
    for r in order:
        left,right=charged['arms'][r],sealed['arms'][r]
        need(left['passes']==right['passes'] and left['reason']==right['reason'] and
             tuple(left['donors'])==tuple(right['donors']) and left.get('gate')==right.get('gate'),
             'Historical ordinary funding/gate certificate changed')
    # A deliberately divergent toy exercises refusal on one shifted roster while a different roster accepts.
    ordinary=((0,1,2),(3,4,5))
    law=(0,1,3)
    identity=tuple
    shift=lambda values:tuple(x+(x>=2) for x in values)
    toy={'physical':SimpleNamespace(stage=ordinary,names=identity,first_failure=None),
         'shifted_repeat':SimpleNamespace(stage=tuple(shift(k) for k in ordinary+(law,)),names=shift,first_failure=None),
         'missing_payer':SimpleNamespace(stage=((0,2,4),(1,3,5)),names=identity,first_failure=None)}
    row,=checked_pay(law,{(0,1)},toy,tuple(toy),tuple(toy),book)
    statuses={r:('accepted' if d['passes'] else d['reason']) for r,d in row['arms'].items()}
    need(statuses=={'physical':'accepted','shifted_repeat':'repeat_written_law','missing_payer':'actual_payer_unavailable'}
         and row['arms']['shifted_repeat']['mapped_knot']==(0,1,4) and not row['all_seventeen'],
         'Divergent repeat, lawful alias and absent payer were not distinguished')
    return {'scope':'only actual reached error, known prior control and independent toy; no other altered closing or run',
            'former_code_seal':'8f5608ee70a6d3b3086a05e03ca484b86ab01c61','source_stage_sha256':sat.stamp(stage),
            'rank':rank,'introduction':root,'aliases':[r['payer'] for r in blocked],'refused':blocked,
            'native_calls_on_repeated_law':repeated_gate_count,'historical_positive_physical_receipt':charged,
            'synthetic_statuses':statuses,'divergent_toy_input':{'ordinary':ordinary,'law':law},'divergent_toy':row,
            'native_gate_certificates':book.proofs,'new_random_draws':0}


def authorized(seal):
    need(len(seal)==40 and set(seal)<=set('0123456789abcdef'),'Use the full approved code hash')
    for path in (HERE/'repair.py',HERE/'contract.json',ROOT/'research'/TICKET/'preregistration.md'):
        relative=path.relative_to(ROOT)
        need(path.read_bytes()==git_bytes(seal,relative),f'File differs from authorized seal: {path.name}')
        if path.name!='repair.py':
            need(path.read_bytes()==git_bytes(DESIGN,relative),'Registration changed after design freeze')


def prediction_from(entry):
    ready=entry['introduction']['all_seventeen']
    named=entry['closure']['named'] if ready else None
    return {'predicted_donor':PREDICTED, 'named_knot':N, 'named_payer':(4,68),
            'introduction':entry.get('native_introduction_replay',entry['introduction']),
            'closing_record':named,'passes':bool(named and (4,68) in map(tuple,named['qualifying_named_payers'])),
            'complete_examples': [e for e in entry.get('complete_examples',[]) if e['knot']==N and e['holder']==HOLDER and e['words']==('0100','1011')]}


def examples(stage, arms, scope, qualified):
    """Keep actual states, the two original-pinned comparisons and constructive paid lifts on positive cells."""
    out=[]
    panels={ (tuple(s['knot']),p['holder'],tuple(sorted(p['words']))) for s in qualified for p in s['panels']}
    for knot,h,words in sorted(panels):
        axes=(46,h,44,58)
        post=stage+(knot,)
        cuts={r:tuple(k for i,k in enumerate(post) if i not in scope['cuts'][r]) for r in census.SOURCES}
        signs={}
        def lifted(state, role, with_last):
            arm=arms[role]
            laws=arm.stage+((arm.names(knot),) if with_last else ())
            result=arm.lift(state)
            need(all(0 < sum(result>>x & 1 for x in k) < 3 for k in laws),'A paid full-state lift failed')
            return hex(result)
        with ExitStack() as stack:
            pre=sat.solver(stack,stage)
            end=sat.solver(stack,post)
            boards={r:sat.solver(stack,v) for r,v in cuts.items()}
            for w in words:
                y=sat.pins(axes,w)
                flipped=sat.pins(axes,census.moved(axes,w,h))
                need(not end.solve(assumptions=y),'A qualified word survives')
                siblings={}
                for u in sat.projected(stage,y):
                    q=sat.original_pins(u)
                    before=census.witness(pre,y+q)
                    after=census.witness(end,flipped+q)
                    need(before is not None and after is not None,'A supporting original lost its opposite holder')
                    siblings[hex(u)]=[lifted(before,'physical',False),lifted(after,'physical',True)]
                returns={}
                for role,board in boards.items():
                    restoring={}
                    for u in sat.projected(cuts[role],y):
                        state=census.witness(board,y+sat.original_pins(u))
                        companion=next((n for n,t in census.NEUTRALS.items() if t==role),None)
                        record={'literal':hex(state),'paid_omission':lifted(state,role,True)}
                        if companion:
                            record['matched_neutral']=lifted(state,companion,True)
                        if role in census.MATES:
                            mate=sat.pins(axes,census.moved(axes,w,census.MATES[role]))
                            arm_state=census.witness(end,mate+sat.original_pins(u))
                            if arm_state is not None:
                                record['matched_intact']=lifted(arm_state,'physical',True)
                                true_name={'omit_99':'fresh_true_99','omit_65':'fresh_true_65','bare_K':'fresh_true'}[role]
                                record['matched_true']=lifted(arm_state,true_name,True)
                        restoring[hex(u)]=record
                    need(restoring,'A required omission failed to restore')
                    returns[role]=restoring
                signs[w]={'all_supporting_originals_and_siblings':siblings,'five_restoring_original_sets':returns}
        out.append({'knot':knot,'holder':h,'words':words,'signed':signs})
    return out


def full(seal):
    authorized(seal)
    started=perf_counter()
    scope,arms,stage,refs,prior=material()
    indexes={r:incidence(a.stage) for r,a in arms.items()}
    order=scope['order']
    root_pairs=sorted(indexes['physical'][0])
    need(len(root_pairs)==306,'The donor universe differs')
    book=census.sat.gate_book()
    stats=Counter()
    cases=[]
    first_positive=None
    prepared_prediction=None
    for pair in root_pairs:
        receipt=intro(pair,arms,indexes,order)
        entry={'introduction':receipt}
        stats['visited_donors']+=1
        stats['all_seventeen_introductions']+=receipt['all_seventeen']
        if receipt['all_seventeen']:
            law=receipt['first_law']
            next_arms=extended(arms,law,receipt)
            next_stage=stage+(law,)
            result=options(next_stage,next_arms,scope,book)
            entry['closure']=result
            stats['named_spelling_histories']+=len(result['named']['qualifying_named_payers'])
            stats['distinct_spelling_histories_holder68']+=result['holder68_count']
            stats['distinct_spelling_histories_any_holder']+=result['any_holder_count']
            if result['any_holder_count']:
                entry['native_introduction_replay']=intro(pair,arms,indexes,order,native=book)
                first_positive={'donor':pair,'donor_rank_1based':len(cases)+1,'first':result['ordered_ties'][0],
                                'ordered_ties':result['ordered_ties']}
                entry['complete_examples']=examples(next_stage,next_arms,scope,result['qualified'])
                print(json.dumps({'positive':first_positive}),flush=True)
        cases.append(entry)
        if pair==PREDICTED:
            prepared_prediction=prediction_from(entry)
        if first_positive is not None:
            break
    if prepared_prediction is None:
        # Only the nominated holder, signs, physical knot and payer may be read past the general stop.
        receipt=intro(PREDICTED,arms,indexes,order,native=book)
        requested={'introduction':receipt}
        if receipt['all_seventeen']:
            law=receipt['first_law']
            next_arms=extended(arms,law,receipt)
            requested['closure']=options(stage+(law,),next_arms,scope,book,named_only=True)
            if requested['closure']['qualified']:
                requested['complete_examples']=examples(stage+(law,),next_arms,scope,requested['closure']['qualified'])
        prepared_prediction=prediction_from(requested)
    return_all=len(cases)==len(root_pairs)
    unit=Fraction(1,10*306)*Fraction(9,10*308*71)
    count_keys=('named_spelling_histories','distinct_spelling_histories_holder68','distinct_spelling_histories_any_holder')
    mass={k:[(unit*stats[k]).numerator,(unit*stats[k]).denominator] for k in count_keys}
    return {'scope':'all paid fresh introductions at 130 and complete following opportunities at 131, closed site fixed retrospectively',
            'C_release':RELEASE,'design_seal':DESIGN,'code_seal':seal,'complete':True,'terminal':'first_primary_donor' if first_positive else 'exhausted_306_donors',
            'source_donors':len(root_pairs),'general_donors_covered':len(cases),'first':first_positive,'distinguished_prediction':prepared_prediction,
            'new_random_draws':0,'observed_new_repairs':0,
            'from_stage_sha256':sat.stamp(stage),'source_receipts':refs,'governing_order':order,
            'old_only_exclusion_source_counts':prior[130]['counts'],'donors':cases,'totals':dict(stats),
            'eligible_holders':list(range(60,71)),'two_unrejected_raw_spelling_mass':[unit.numerator,unit.denominator],
            'two_raw_draw_masses_in_covered_general_prefix':mass,'masses_exhaust_entire_donor_domain':return_all,'all_syntactically_payable_second_spellings_using_70_per_donor':441,
            'whole_stage_certificates':book.proofs,'elapsed_seconds':perf_counter()-started}


def main():
    p=ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--pilot',action='store_true')
    group.add_argument('--repeat-pilot',action='store_true')
    group.add_argument('--full',action='store_true')
    p.add_argument('--code-seal')
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    if args.repeat_pilot:
        destination=args.output or CALIBRATION/'repeat_control.json.gz'
        value=repeat_pilot()
        print(json.dumps({'corrected_rank':value['rank'],'three_aliases':value['aliases'],'synthetic':value['synthetic_statuses']}))
    elif args.pilot:
        destination=args.output or CALIBRATION/'pilot.json.gz'
        value=pilot()
        print(json.dumps({'timing':value['timing'],'calibration_donor':value['calibration_intro']['donor']}))
    else:
        if not args.code_seal or not args.output:
            p.error('--full requires --code-seal HASH --output PATH')
        destination=args.output
        need(not destination.exists(),'Full census output already exists')
        value=full(args.code_seal)
        print(json.dumps({'totals':value['totals'],'elapsed_seconds':value['elapsed_seconds']}))
    raw=(json.dumps(value,separators=(',',':'))+'\n').encode()
    destination.parent.mkdir(parents=True,exist_ok=True)
    with destination.open('xb') as f:
        f.write(gzip.compress(raw,mtime=0) if destination.suffix=='.gz' else raw)


if __name__=='__main__':
    main()
