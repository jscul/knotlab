"""Follow the fixed native deletion schedules to their first full joint original reading."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
from random import Random
from resource import RUSAGE_SELF, getrusage
from time import perf_counter
import json

from frames import digest, prior_frame, require
from project import Projection
from qualify import ART, CODE, TICKET, activation, file_sha, load, write_once
from source_checks import assess, protection
from thinner import Gate, input_upper, thinning


TARGET_CAP = 1414
PRICED_SECONDS_PER_TARGET = 1.5
TARGET_TIME_BUDGET_SECONDS = 2700
WALL_LIMIT_SECONDS = 3000


def seed_for(block, identity):
    suffix = {'ordinary':'native-order','common_target':'common-protected','own_target':'own-protected'}[block]
    text=f'{TICKET}|{suffix}|{identity}'
    return text,sha256(text.encode('ascii')).hexdigest()


def schedules(frame, survivors):
    groups=defaultdict(list)
    common=[]
    measured_seen=set()
    for case in survivors:
        grouped=(case.physical_axes,case.required_raw_positions)
        groups[grouped].append(case)
        if len(common)<8 and case.physical_axes not in measured_seen:
            common.append(case)
            measured_seen.add(case.physical_axes)
    common_groups={(c.physical_axes,c.required_raw_positions) for c in common}
    own=[(cases[0],tuple(cases)) for group,cases in groups.items() if group not in common_groups]
    max_target=min(TARGET_CAP,int(TARGET_TIME_BUDGET_SECONDS//PRICED_SECONDS_PER_TARGET))
    menu=[(f'ordinary-{i:02d}','ordinary',*seed_for('ordinary',i),(),survivors,None) for i in range(16)] if survivors else []
    menu.extend((f'common-{i:02d}','common_target',*seed_for('common_target',case.structural_rank),
                 protection(frame.raw,case),survivors,case.structural_rank) for i,case in enumerate(common))
    menu.extend((f'own-{i:04d}','own_target',*seed_for('own_target',case.structural_rank),
                 protection(frame.raw,case),aliases,case.structural_rank) for i,(case,aliases) in enumerate(own[:max_target]))
    return menu,{'ordinary_paths':16,'common_paths':len(common),'possible_dedicated_groups':len(own),
                 'dedicated_groups_enrolled':min(max_target,len(own)),'dedicated_groups_unopened_at_count_ceiling':max(0,len(own)-max_target),
                 'numeric_dedicated_cap':max_target,'native_target_conservative_seconds':PRICED_SECONDS_PER_TARGET,
                 'dedicated_group_budget_seconds':TARGET_TIME_BUDGET_SECONDS,'wall_limit_seconds':WALL_LIMIT_SECONDS,
                 'same_axes_and_same_sixteen_group_aliases':sum(len(v)-1 for v in groups.values())}


class PrefixWatch:
    """Reuse a certified exclusion only while every physical knot proving it remains present."""
    def __init__(self,frame,gate,cases,previous):
        self.frame=frame
        self.gate=gate
        self.cases={c.structural_rank:c for c in cases}
        self.live=set(self.cases)
        self.names=Counter(n for t in frame.raw for n in t)
        self.cause_users=defaultdict(set)
        self.name_users=defaultdict(set)
        self.proof_users=defaultdict(set)
        self.active_proofs={}
        self.initial=list(self.cases)
        self.engine=Projection(frame.raw)
        self.age=0
        self.explicit_checks=0
        self.candidate=None
        self.changes=[]
        self.coverage=[len(self.live)]
        self.initial_proofs=[]
        for case in cases:
            rank=case.structural_rank
            for p in case.required_raw_positions:
                self.cause_users[p].add(rank)
            for n in case.physical_axes:
                self.name_users[n].add(rank)
            self.add_proof(rank,previous[rank]['support_positions'])
            self.initial_proofs.append((rank,previous[rank]['support_positions'],previous[rank]['forbidden_original_pins']))

    def add_proof(self,rank,positions):
        self.active_proofs[rank]=tuple(positions)
        for p in positions:
            self.proof_users[p].add(rank)

    def forget_proof(self,rank):
        for p in self.active_proofs.pop(rank,()):
            self.proof_users[p].discard(rank)

    def stage(self,active):
        return tuple(self.frame.raw[p-1] for p in active)

    def update_live(self,dropped):
        lost_causes=self.cause_users.get(dropped,set())&self.live
        lost_names=set()
        gone=[]
        for n in self.frame.raw[dropped-1]:
            self.names[n]-=1
            if self.names[n]==0:
                gone.append(n)
                lost_names.update(self.name_users.get(n,set())&self.live)
        expired=lost_causes|lost_names
        for rank in expired:
            self.forget_proof(rank)
        self.live.difference_update(expired)
        self.coverage.append(len(self.live))
        return sorted(lost_causes),sorted(lost_names),gone

    def at_removal(self,active,removal):
        self.age+=1
        dropped=removal.physical_position
        lost_causes,lost_names,gone=self.update_live(dropped)
        updates=[]
        checked={}
        for rank in sorted(self.proof_users[dropped]):
            case=self.cases[rank]
            self.forget_proof(rank)
            axes=case.physical_axes
            result=checked.get(axes)
            if result is None:
                result=self.engine.diagnose(active,axes)
                checked[axes]=result
                self.explicit_checks+=1
            if result['status']=='missing_original_word':
                self.add_proof(rank,result['support_positions'])
                updates.append((rank,result))
                continue
            stage=self.stage(active)
            require(self.gate.bound(active) and self.gate.full_gate(active),'Candidate stage fails an independent gate')
            self.candidate={'at_deletion':self.age,'raw_position_just_removed':dropped,'original_target_residual_rank':rank,
                            'physical_pair_compare_rank':case.pair_rank,'ordered_physical_spellings':case.identity,
                            'physical_measurements':axes,'original_required_raw_positions':case.required_raw_positions,
                            'earlier_original_index_to_physical':self.frame.original_index_to_physical,
                            'left_frozen_role':case.left.archive,'right_frozen_role':case.right.archive,
                            'retained_physical_positions':active,'retained_ordered_physical_triples':stage,'retained_stage_sha256':digest(stage),
                            'joint_original_projection':result,'native_bindings_and_whole_gate':True}
            break
        self.changes.append({'deletion':self.age,'physical_row_removed':dropped,'missing_required_cause':lost_causes,
                             'missing_measured_original':lost_names,'physical_names_no_longer_appearing':gone,
                             'replacement_original_word_certificates':updates})
        if not self.candidate:
            require(self.active_proofs.keys()==self.live,'A structurally present case has no current word certificate')
        return bool(self.candidate)


def replay_order(frame,upper,old,name,block,domain,seed,protected,cases,target):
    with Gate(frame.raw,upper) as gate:
        watch=PrefixWatch(frame,gate,cases,old)
        active,removed,passes,outcome,timing=thinning(gate,Random(int(seed,16)),protected,on_removal=watch.at_removal)
    stage=watch.stage(active)
    live_at_tip=sorted(watch.live)
    candidate=watch.candidate
    if candidate is not None:
        i=candidate['original_target_residual_rank']
        candidate['not_resolved_at_same_prefix_after_stopping_rank']=[j for j in sorted(watch.proof_users[candidate['raw_position_just_removed']]) if j>i]
    return {'name':name,'block':block,'seed_domain':domain,'seed_sha256_hex':seed,'target_residual_rank':target,
            'protected_order_priority_positions':protected,'ordered_initial_targets':watch.initial,
            'initial_word_certificates':watch.initial_proofs,'position_ledger':passes,'accepted_deletions':[asdict(r) for r in removed],
            'ending_physical_positions':active,'ending_physical_sha256':digest(stage),
            'ending_original_count':len(set(n for row in stage for n in row)),'ending_knot_count':len(stage),
            'elapsed_seconds':timing,'structurally_present_targets_per_prefix':watch.coverage,'prefix_updates':watch.changes,
            'ending_structurally_present_targets':live_at_tip,'exact_new_projection_queries':watch.explicit_checks,
            'stop_reason':outcome,'candidate':candidate}


def run(frame,residual,release,output):
    start=perf_counter()
    if residual['counts'].get('unresolved_original_projection'):
        raise RuntimeError('The protected sixteen-row census contains an unresolved panel')
    require(residual['archive_sources']==frame.archive_source and residual['release']==release,'Protected census refers to different data')
    survivors=[]
    earlier_word={}
    for case,answer in zip(frame.residual,residual['per_case'],strict=True):
        require((case.structural_rank,case.pair_rank,list(case.physical_axes),list(case.required_raw_positions)) ==
                (answer['residual_rank'],answer['pair_compare_rank'],answer['physical_axes'],answer['required_raw_positions']),
                'The sixteen-row decision no longer refers to its physical case')
        if answer['protected_sixteen_result']['status']=='full_original_projection':
            survivors.append(case)
            earlier_word[case.structural_rank]=answer['initial_original_loss']
    menu,bound=schedules(frame,tuple(survivors))
    upper=input_upper(frame)
    plan={'kind':'fixed_native_thinning_menu','release':release,'frame_input':frame.archive_source,'raw_292_sha256':frame.raw_hash,
          'sixteen_only_sha256':file_sha(output/'sixteen_only.json.gz'),'budget':bound,
          'ordered_columns':('name','block','seed_domain','seed_sha256_hex','protected_priority_positions','residual_ranks','target_rank'),
          'ordered_paths':[(name,block,domain,seed,protected,[case.structural_rank for case in cases],target)
                           for name,block,domain,seed,protected,cases,target in menu]}
    plan_sha=write_once(output/'orders_plan.json.gz',plan)
    print(json.dumps({'phase':'fixed_search_plan','sha256':plan_sha,'sixteen_only_full':len(survivors),'counts':bound}),flush=True)
    observed=[]
    endpoints=set()
    full=None
    status='registered_schedules_exhausted' if menu else 'no_possible_target_on_its_sixteen_required_rows'
    for item in menu:
        if perf_counter()-start>=WALL_LIMIT_SECONDS:
            status='resource_cap_unopened_suffix'
            break
        order=replay_order(frame,upper,earlier_word,*item)
        name,block=order['name'],order['block']
        receipt_sha=write_once(output/'orders'/f'{name}.json.gz',order)
        complete=order['stop_reason']=='single_deletion_fixed_point'
        if complete:
            endpoints.add(order['ending_physical_sha256'])
        counts={'name':name,'block':block,'receipt_sha256':receipt_sha,'ending':order['stop_reason'],
                'deletions':len(order['accepted_deletions']),'stage_sha256':order['ending_physical_sha256'],
                'originals_at_tip':order['ending_original_count'],'knots_at_tip':order['ending_knot_count'],
                'initial_targets':len(order['ordered_initial_targets']),
                'all_case_prefixes_with_causes_and_measurements_present':sum(order['structurally_present_targets_per_prefix']),
                'targets_at_tip':len(order['ending_structurally_present_targets']),
                'exact_new_projection_queries':order['exact_new_projection_queries'],'elapsed_seconds':order['elapsed_seconds']}
        observed.append(counts)
        if block!='own_target' or len(observed)%50==0 or not complete:
            print(json.dumps({'phase':'order_complete','current':len(observed),'total':len(menu),**counts}),flush=True)
        if order['candidate'] is not None:
            stopped=order['candidate']
            full=stopped|{'order':name,'order_block':block,'order_seed_sha256':order['seed_sha256_hex'],'order_receipt_sha256':receipt_sha}
            is_full=stopped['joint_original_projection']['status']=='full_original_projection'
            status='first_full_joint_original_projection' if is_full else 'unresolved_original_projection_on_earliest_reached_prefix'
            candidate_sha=write_once(output/'paused_candidate.json.gz',full)
            print(json.dumps({'phase':'halted','status':status,'candidate_sha256':candidate_sha,'order':name,'deletion_count':stopped['at_deletion'],
                              'residual_rank':stopped['original_target_residual_rank'],'pair_rank':stopped['physical_pair_compare_rank'],
                              'ordered_spellings':stopped['ordered_physical_spellings'],'stage_sha256':stopped['retained_stage_sha256']}),flush=True)
            if is_full:
                rank=stopped['original_target_residual_rank']
                target=next(c for c in survivors if c.structural_rank==rank)
                preliminary={'candidate_sha256':candidate_sha,'actual_stage_sha256':stopped['retained_stage_sha256'],
                             'source_checks':assess(frame.raw,stopped['retained_physical_positions'],target)}
                source_receipt=write_once(output/'source_recheck.json.gz',preliminary)
                print(json.dumps({'phase':'source_feasibility_check','candidate_sha256':candidate_sha,'sha256':source_receipt}),flush=True)
            break
    overall={'status':status,'menu_sha256':plan_sha,'sixteen_only_sha256':plan['sixteen_only_sha256'],'release':release,
             'physical_292_source':frame.archive_source,'numeric_budget':bound,'planned_orders':len(menu),'reached_orders':len(observed),
             'unopened_orders':len(menu)-len(observed),'distinct_complete_endpoints':len(endpoints),'reached_orders_detail':observed,
             'new_native_growth_draws':0,'elapsed_seconds':perf_counter()-start,'peak_rss_kib':getrusage(RUSAGE_SELF).ru_maxrss,
             'implementation_sha256':{path.name:file_sha(path) for path in sorted(CODE.glob('*.py'))}}
    if full:
        overall.update(stopping_order=full['order'],stopping_deletion=full['at_deletion'],stopping_rank=full['original_target_residual_rank'],
                       stopping_candidate_sha256=binary_candidate(output))
    return overall


def binary_candidate(output):
    return file_sha(output/'paused_candidate.json.gz')


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--release',required=True)
    p.add_argument('--sixteen-only-sha256',required=True)
    p.add_argument('--output-directory',type=Path,default=ART)
    args=p.parse_args()
    release=activation(args.release)
    output=args.output_directory
    require(file_sha(output/'sixteen_only.json.gz')==args.sixteen_only_sha256,'Different protected-sixteen grades')
    (output/'orders').mkdir(exist_ok=True)
    result=run(prior_frame(),load(output/'sixteen_only.json.gz'),release,output)
    summary_sha=write_once(output/'result.json.gz',result)
    print(json.dumps({'phase':'study_endpoint','status':result['status'],'reached_orders':result['reached_orders'],
                      'planned_orders':result['planned_orders'],'sha256':summary_sha,'seconds':result['elapsed_seconds']}),flush=True)


if __name__=='__main__':
    main()
