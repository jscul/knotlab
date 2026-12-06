"""Recompute physical thinning gates and verify time intervals covered by literal counterwords."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
from time import perf_counter
import json

from pysat.solvers import Glucose4

from frames import digest, prior_frame, require
from project import clauses, pin_literals
from qualify import ART, file_sha, load, write_once
from thinner import input_upper


class IndependentGate:
    def __init__(self,raw,upper):
        self.raw=raw
        self.upper=upper
        # Encode each majority as an equivalence, using the opposite auxiliary sign convention.
        self.majority_offset=81
        self.law_offset=108
        formula=[]
        for n in range(27):
            digit=self.majority_offset+n+1
            for a,b in combinations(range(3*n+1,3*n+4),2):
                formula.extend(((digit,-a,-b),(-digit,a,b)))
        for i,row in enumerate(raw,1):
            formula.extend((-self.law_offset-i,*c) for c in clauses((row,)))
        self.solver=Glucose4(bootstrap_with=formula)
        self.bitmask=tuple(sum(1<<v for v in t) for t in raw)

    def __enter__(self):
        return self

    def __exit__(self,*_):
        self.solver.delete()

    def bound(self,on):
        for knot in self.upper:
            zero_majority=[-self.majority_offset-n-1 for n in knot]
            if self.solver.solve(assumptions=on+zero_majority):
                return False
        return True

    def removal(self,on,i):
        return self.solver.solve(assumptions=on+[-v-1 for v in self.raw[i-1]])

    def literal_model(self,active,removed,hex_):
        state=int(hex_,16)
        require(state>>81==0 and not(state&self.bitmask[removed-1]),'An admitted removal lacks its equal-zero row')
        for i in active:
            flag=self.bitmask[i-1]
            require(state&flag not in (0,flag),'An equal-zero witness violates an unchanged knot')

    def audit(self,row):
        active=set(range(1,len(self.raw)+1))
        protected=set(row['protected_order_priority_positions'])
        rng=Random(int(row['seed_sha256_hex'],16))
        require(sha256(row['seed_domain'].encode('ascii')).hexdigest()==row['seed_sha256_hex'],'Wrong seed binding')
        previous={}
        for a in row['accepted_deletions']:
            key=a['pass_number'], a['order_position']
            require(key not in previous,'More than one accepted removal at a native offer')
            previous[key]=a
        certified=set()
        observed=[]
        permanent=set()
        attempted=0
        for nth,pass_ in enumerate(row['position_ledger'],1):
            universe=sorted(active)
            first=[i for i in universe if i not in protected]
            last=[i for i in universe if i in protected]
            rng.shuffle(first)
            if protected:
                rng.shuffle(last)
            perm=first+last
            require(perm==pass_['ordered_physical_rows'] and nth==pass_['pass'],'Incorrect in-pass shuffled order')
            reached=pass_['rows_reached']
            tallies=Counter()
            for slot in range(1,reached+1):
                i=perm[slot-1]
                attempted+=1
                if i in permanent:
                    tallies['known_binding_refusal']+=1
                    require((nth,slot) not in previous,'An already indispensable row was removed')
                    continue
                other=sorted(active-{i})
                on=[self.law_offset+j for j in other]
                if not self.bound(on):
                    permanent.add(i)
                    tallies['new_binding_refusal']+=1
                    require((nth,slot) not in previous,'Independent majority gate rejects an accepted removal')
                elif not self.removal(on,i):
                    tallies['newly_unwritten_equal_word_refused']+=1
                    require((nth,slot) not in previous,'Independent whole-stage implication rejects an accepted removal')
                else:
                    result=previous.get((nth,slot))
                    require(result is not None and result['physical_position']==i,'A recorded refusal or missing row was deletable')
                    self.literal_model(other,i,result['restored_equal_zero_hex'])
                    active.remove(i)
                    certified.add((nth,slot))
                    observed.append(i)
                    tallies['removed']+=1
            require(dict(tallies)==pass_['counts'],'The in-pass refusal partition changed')
        require(certified==previous.keys() and sorted(active)==row['ending_physical_positions'] and
                digest(tuple(self.raw[i-1] for i in sorted(active)))==row['ending_physical_sha256'],'Incorrect accepted order or final roster')
        if row['stop_reason']=='single_deletion_fixed_point':
            tip=row['position_ledger'][-1]
            require(tip['rows_reached']==len(active) and not tip['counts'].get('removed'),'A claimed fixed point lacked a complete final sweep')
        return observed,attempted


def check_prefix_proofs(frame,row,by_rank,observed):
    phases=len(observed)+1
    clocks=defaultdict(lambda:phases)
    clocks.update({physical:i for i,physical in enumerate(observed,1)})
    stop=row['candidate']
    stopped_rank=stop['original_target_residual_rank'] if stop else None
    last_name=defaultdict(int)
    for i,names in enumerate(frame.raw,1):
        for n in names:
            last_name[n]=max(last_name[n],clocks[i])
    last_case={}
    coverage=[0]*(phases+1)
    expected_initial={}
    by_case_intervals=defaultdict(list)
    checked_proofs=0
    for rank in row['ordered_initial_targets']:
        case,frozen=by_rank[rank]
        last=min(*(clocks[i] for i in case.required_raw_positions),*(last_name[n] for n in case.physical_axes))-1
        coverage[0]+=1
        coverage[last+1]-=1
        last_case[rank]=last
        old=frozen['initial_original_loss']
        expected_initial[rank]=(old['support_positions'],old['forbidden_original_pins'])
    require(len(row['initial_word_certificates'])==len(expected_initial),'Incorrect initial obstruction roster')
    for rank,positions,pins in row['initial_word_certificates']:
        require(expected_initial[rank]==(positions,pins),'Different prior archived word certificate')
        by_case_intervals[rank].append((0,min(clocks[i] for i in positions)-1))
    for age,change in enumerate(row['prefix_updates'],1):
        require(change['deletion']==age and change['physical_row_removed']==observed[age-1],'Wrong original-prefix certificate age')
        for rank,new in change['replacement_original_word_certificates']:
            case,_=by_rank[rank]
            support=tuple(new['support_positions'])
            pins=tuple(map(tuple,new['forbidden_original_pins']))
            require(age<=last_case[rank] and {v for v,_ in pins}<=set(case.physical_axes)
                    and min(clocks[i] for i in support)>age,'A used certificate does not describe this actual original reading')
            check_forbidden(frame.raw,support,pins)
            checked_proofs+=1
            by_case_intervals[rank].append((age,min(clocks[i] for i in support)-1))
    for rank,intervals in by_case_intervals.items():
        last=last_case[rank] if stopped_rank is None or rank<stopped_rank else min(last_case[rank],phases-2)
        next_step=0
        for begin,end in intervals:
            require(begin<=next_step,'An eligible earlier prefix is missing its negative certificate')
            next_step=max(next_step,end+1)
        require(next_step>last,'An eligible prefix still has no negative original-word evidence')
    level=0
    expected=[]
    for change in coverage[:phases]:
        level+=change
        expected.append(level)
    require(expected==row['structurally_present_targets_per_prefix'],'The count of eligible target-prefixes changed')
    return sum(expected),checked_proofs


@lru_cache(maxsize=32768)
def check_forbidden(raw,support,pins):
    p=pin_literals(pins)
    with Glucose4(bootstrap_with=clauses(raw[i-1] for i in support)) as s:
        require(not s.solve(assumptions=p) and not s.solve(assumptions=[-x for x in p]),
                'Independent Glucose4 reopens a claimed forbidden original subword')


def exact_small_independent(frame,by_rank):
    """Check exact small projections in a separate minimum-fill variable order."""
    observed=set()
    for case,record in by_rank.values():
        work=(case.physical_axes,case.required_raw_positions)
        if work in observed:
            continue
        observed.add(work)
        projected=set(case.physical_axes)
        formula={frozenset(candidate) for candidate in clauses(frame.raw[i-1] for i in case.required_raw_positions)}
        ghosts={abs(p) for c in formula for p in c if abs(p)-1 not in projected}
        while ghosts:
            degrees=Counter(abs(p) for c in formula for p in c)
            selected=min(ghosts,key=lambda v:(degrees[v],-v))
            ghosts.remove(selected)
            plus=[c-{selected} for c in formula if selected in c]
            minus=[c-{-selected} for c in formula if -selected in c]
            untouched={c for c in formula if selected not in c and -selected not in c}
            for a in plus:
                for b in minus:
                    if not any(-v in b for v in a):
                        untouched.add(a|b)
            formula=untouched
        verdict=record['protected_sixteen_result']
        if verdict['status']=='full_original_projection':
            require(not formula,'Independent re-projection found an original word missing on the sixteen clauses')
            model=int(verdict['literal_control_state_hex'],16)
            check=lambda name: (model>>name)&1
            require(all(check(v)==b for v,b in verdict['alternating_word_pins']) and all(
                len({check(v) for v in frame.raw[i-1]})==2 for i in case.required_raw_positions),'Bad literal exemplar')
    return len(observed)


def main():
    arg=ArgumentParser(description=__doc__)
    arg.add_argument('--directory',type=Path,default=ART)
    arg.add_argument('--benchmark',type=int,help='Check only the stated count of already completed orders for timing')
    opts=arg.parse_args()
    start=perf_counter()
    directory=opts.directory
    result=load(directory/'result.json.gz')
    plan=load(directory/'orders_plan.json.gz')
    original=load(directory/'sixteen_only.json.gz')
    require(result['menu_sha256']==file_sha(directory/'orders_plan.json.gz') and result['sixteen_only_sha256']==file_sha(directory/'sixteen_only.json.gz'),
            'The aggregate binds different earlier scientific receipts')
    frame=prior_frame()
    upper=input_upper(frame)
    by_rank={case.structural_rank:(case,row) for case,row in zip(frame.residual,original['per_case'],strict=True)}
    proofs=exact_small_independent(frame,by_rank) if not opts.benchmark else None
    tally=Counter()
    by_block=defaultdict(Counter)
    history=result['reached_orders_detail']
    receipt_hashes={}
    for index,meta in enumerate(history[:opts.benchmark],1):
        artifact=directory/'orders'/f"{meta['name']}.json.gz"
        receipt_hash=file_sha(artifact)
        require(receipt_hash==meta['receipt_sha256'],'A removal schedule artifact changed')
        receipt_hashes[meta['name']]=receipt_hash
        row=load(artifact)
        planned=plan['ordered_paths'][index-1]
        found=[row[k] for k in ('name','block','seed_domain','seed_sha256_hex','protected_order_priority_positions','ordered_initial_targets','target_residual_rank')]
        require(found==planned,'An issued path does not match the fixed plan order')
        with IndependentGate(frame.raw,upper) as gates:
            accepted,attempts=gates.audit(row)
        case_prefixes,renewed=check_prefix_proofs(frame,row,by_rank,accepted)
        require(case_prefixes==meta['all_case_prefixes_with_causes_and_measurements_present'],'Incorrect original-word denominator in rollup')
        here={'orders':1,'legal_removals':len(accepted),'native_removal_attempts':attempts,
              'structurally_present_case_prefixes':case_prefixes,'reissued_row_certificates':renewed,
              'structurally_present_targets_at_tip':len(row['ending_structurally_present_targets'])}
        tally.update(here)
        by_block[row['block']].update(here)
        if index%200==0:
            print(json.dumps({'verified_orders':index,'elapsed_seconds':perf_counter()-start}),flush=True)
    controlled={'scientific_result_sha256':file_sha(directory/'result.json.gz'),'planned_orders_sha256':result['menu_sha256'],
                'solver':'Glucose4 with separate majority equivalence','full_sixteen_projections_rechecked':proofs,
                'literal_distinct_renewed_certificates':check_forbidden.cache_info().currsize,
                'total':dict(tally),'by_block':dict(by_block),'elapsed_seconds':perf_counter()-start,
                'all_producer_orders_checked':len(receipt_hashes)==len(history)}
    if not opts.benchmark:
        controlled['read_sha256_each_order']=receipt_hashes
        h=write_once(directory/'audit.json.gz',controlled)
    else:
        h=None
    print(json.dumps({k:v for k,v in controlled.items() if k!='read_sha256_each_order'}|{'audit_sha256':h}),flush=True)


if __name__=='__main__':
    main()
