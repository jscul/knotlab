"""Read the ordered physical sixteen-cause prefix, with independently supplied paid-old receipts."""
from collections import Counter,defaultdict
from itertools import combinations
from math import comb
from time import perf_counter
import argparse,sys
from matched_panels import HERE,ROOT,SOURCE_CODE,read,save,small_bits
sys.path.insert(0,str(SOURCE_CODE))
from scan_pairs import base_payers,prepare,signed_tests
from enroll_roles import preceding
from original_projection import OriginalScreen,names

OFFER_LIMIT=2_564_790
ELIGIBLE_LIMIT=53_529
SHARED=HERE.parent/'ROUGH-JOINS-AND-CLOSINGS-20261206-001A'


class Candidates:
    def __init__(self,seq):
        self.rows=seq
        self.full=(1<<len(seq))-1
        self.by_name=defaultdict(int);self.by_cut=defaultdict(int)
        for i,r in enumerate(seq):
            bit=1<<i
            for n in names(r.observed):self.by_name[n]|=bit
            for c in r.cuts:self.by_cut[c]|=bit

    def axes(self,anchor):
        touched=many=cuts=0
        for n in names(anchor.observed):
            these=self.by_name[n];many |= touched & these;touched |= these
        for c in anchor.cuts:cuts |= self.by_cut[c]
        one=touched & ~many
        return one,one&~cuts,touched


def count_all(left,targets,identical=False):
    proposals=eligible=0
    for i,v in enumerate(left):
        _,allowed,_=targets.axes(v)
        lower=i+1 if identical else 0
        proposals+=len(targets.rows)-lower
        eligible+=(allowed >> lower).bit_count()
    return {'offers':proposals,'eligible':eligible}


def old_payments(tid,old,preliminary):
    folder=SHARED/'paid'/f'rough-{tid:02d}-80'
    doc=read(folder/'docket.json');roster={r.identity for r in old};paid=set();pending=set();adjudicated={}
    for entry in doc['fixed_panel_order']:
        ident=tuple(entry['variant_indices']); assert ident in roster
        number=entry['position'];file=folder/f'{number:02d}.json.gz'
        if file.exists():
            receipt=read(file);good=bool(receipt['paid_top']);adjudicated[str(ident)]={'paid':good,'result_path':str(file.relative_to(ROOT)),
                                                                          'outcome':receipt['results'][0]['outcome']}
            if good:paid.add(ident)
        else:pending.add(ident)
    if pending and not preliminary:
        raise ValueError(f'Waiting for {len(pending)} published paid-old anchor decisions')
    return paid,pending,adjudicated


def screen(tid,preliminary=False):
    start=perf_counter();data=read(HERE/'native'/f'bank_{tid:02d}.json.gz');base=tuple(map(tuple,data['base']))
    old=tuple(prepare(r) for r in data['old_roles']);new=tuple(prepare(r) for r in data['new_roles'])
    assert sorted(r.identity for r in old)==[r.identity for r in old] and sorted(r.identity for r in new)==[r.identity for r in new]
    paid,pending,paid_docs=old_payments(tid,old,preliminary)
    included=paid|pending if preliminary else paid
    paid_old=tuple(r for r in old if r.identity in included)
    other_old=tuple(r for r in old if r.identity not in included)
    newset=Candidates(new);oldset=Candidates(old)
    cases=[('paid_or_possible_old_new' if preliminary else 'paid_old_new',paid_old,newset,False),
           ('other_old_new',other_old,newset,False),('new_new',new,newset,True)]
    whole={b:count_all(left,target,same) for b,left,target,same in cases}
    old_old=count_all(old,oldset,True)
    outer_offers=sum(c['offers'] for c in whole.values());outer_eligible=sum(c['eligible'] for c in whole.values())
    payers=base_payers(base);stats=defaultdict(Counter);records=[];survivors=[];projections=[];projections_used={}
    reached=eligible_count=0;have_cap=False
    fixed_total=OFFER_LIMIT+(len(pending)*len(new) if preliminary else 0)
    fixed_eligible=ELIGIBLE_LIMIT if not preliminary or not pending else outer_eligible+1
    with OriginalScreen(base) as projection,preceding.Section(base) as board:
        cohorts=preceding.Cohorts(board)
        for block,left,target,same in cases:
            counts=stats[block]
            if have_cap:break
            for i,l in enumerate(left):
                one,offered,touched=target.axes(l);offset=i+1 if same else 0
                length=min(len(target.rows)-offset, fixed_total-reached)
                if length<=0:continue
                end=offset+length
                window=((1<<end)-1)^((1<<offset)-1);chosen=offered&window
                left_eligible=fixed_eligible-eligible_count
                if chosen.bit_count()>left_eligible:
                    # Match the exact physical offer at which the eligible cap is reached.
                    if left_eligible==0:have_cap=True;break
                    last=next(v for k,v in enumerate(small_bits(chosen),1) if k==left_eligible)
                    end=last+1;length=end-offset;window=((1<<end)-1)^((1<<offset)-1);chosen=offered&window
                elif chosen and chosen.bit_count()==left_eligible:
                    end=chosen.bit_length();length=end-offset;window=((1<<end)-1)^((1<<offset)-1)
                counts['all_offers']+=length;counts['one_shared']+=(one&window).bit_count()
                counts['no_shared']+=((~touched)&window).bit_count();counts['multiple_shared']+=((touched^one)&window).bit_count()
                counts['repeated_cause']+=((one^offered)&window).bit_count()
                for j in small_bits(chosen):
                    r=target.rows[j];shared=l.observed&r.observed
                    assert shared.bit_count()==1 and not l.cut_mask&r.cut_mask
                    counts['eligible']+=1;eligible_count+=1
                    axes=l.observed|r.observed
                    if axes not in projections_used:
                        p=projection.check(axes);projections_used[axes]=len(projections);projections.append(p)
                    ix=projections_used[axes];p=projections[ix]
                    common=bool(shared & l.public & r.public)
                    s=signed_tests(cohorts,payers,l,r,shared,full=p['status']=='full')
                    why=p.get('cause',p['status']);counts[why]+=1
                    counts['one_measured_public_in_both_ancestries']+=common
                    for label,prop in (('aligned_outputs','part_outputs_aligned'),('nominated_original_allowed','signed_original_intact'),('old_A_context_nominated_allowed','earlier_A_intact_context')):
                        counts[label]+=int(s[prop])
                    rec=[reached+j-offset+1,block,l.identity,r.identity,shared.bit_length()-1,ix,
                         common,s['part_outputs_aligned'],s['signed_original_intact'],s['earlier_A_intact_context'],s['signed_lower_returns'],bool(s['unpaid_original_payers'])]
                    records.append(rec)
                    if p['status']!='missing':
                        reasons=[]
                        if p['status']!='full':reasons.append('old_full_projection_undecided')
                        if not s['part_outputs_aligned']:reasons.append('opposite_induced_parent_output_signs')
                        if not s['signed_original_intact']:reasons.append('nominated_original_missing')
                        if not s['earlier_A_intact_context']:reasons.append('earlier_A_required_setting_missing')
                        if s['signed_lower_returns']!=16:reasons.append('individual_crossed_cut_return_missing')
                        if s['unpaid_original_payers']:reasons.append('root_payer_absent_after_literal_cut')
                        if not reasons:counts['all_initial_tests_pass']+=1
                        item={'row':rec,'assigned_cut_ids':[*l.cuts,*r.cuts],'cross':s,'remaining_refusals':reasons}
                        survivors.append(item)
                        if not reasons:print('POSSIBLE',tid,l.identity,r.identity,flush=True)
                reached+=length
                if reached>=fixed_total or eligible_count>=fixed_eligible:have_cap=True;break
    assert reached<=outer_offers and eligible_count<=outer_eligible
    expected=min(outer_offers,fixed_total);assert reached==expected or eligible_count==fixed_eligible
    out={'tape':tid,'base_sha256':data['base_sha256'],'old_roles':len(old),'new_roles':len(new),'old_known_paid':sorted(paid),
         'old_diagnostic_undecided':sorted(pending),'old_diagnostic_results':paid_docs,'provisional_extra_anchors':preliminary,
         'new_nominal_size':data['nominal_size'],'full_list_by_kind':whole,'full_outer_offers':outer_offers,'full_outer_eligible':outer_eligible,
         'native_old_old_separate_geometry':old_old,'registered_offers_reached':reached,'registered_eligible_reached':eligible_count,
         'outside_offer_count':outer_offers-reached,'outside_eligible_count':outer_eligible-eligible_count,
         'counts_by_pair_kind':stats,'projection_results':projections,
         'eligible_row_columns':['offer_rank','kind','left','right','shared','projection_id','shared_public','output_aligned','nomination','earlier_A','signed_returns','missing_root_payer'],
         'eligible_rows':records,'whole_original_survivors_or_unresolved':survivors,'seconds':perf_counter()-start}
    name=('possibles' if preliminary else 'pairs')+f'_{tid:02d}.json.gz';save(HERE/'native'/name,out)
    print('RESULT',tid,outer_offers,outer_eligible,reached,eligible_count,'full_or_open',len(survivors),'initial_all_pass',sum(not r['remaining_refusals'] for r in survivors),'secs',round(out['seconds'],3),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--tape',type=int,required=True);p.add_argument('--preliminary',action='store_true');a=p.parse_args();screen(a.tape,a.preliminary)
