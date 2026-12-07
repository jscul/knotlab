"""Use either archived four-birth child of the other paid 47-original parent."""

import argparse
from collections import Counter
from dataclasses import asdict, replace
from time import perf_counter
from unittest.mock import patch

import donors as d
import records as archive


def stricter(base,n,branch):
    output=branch.output
    ancestors=[]
    for lo,hi,axes,loss,cuts in branch.leaf_checks:
        ancestors.append({'output':axes[-1],'axes':axes,'losses':loss,'cuts':cuts,'mark':hi})
    pins=dict(zip(branch.axes[:-1],map(int,branch.losses[0][:-1]),strict=True))
    shared=sorted(set(ancestors[0]['axes'][:-1]) & set(ancestors[1]['axes'][:-1]))
    anchor=shared[0] if shared else min(pins)
    plan={'tape':branch.moves,'third':output,'outputs':tuple(r['output'] for r in ancestors),
          'axes':branch.axes,'losses':branch.losses,'sign':int(branch.losses[0][-1]),'parents':ancestors}
    raw=d.prior.faithful.search.top_raw(n,base,plan,(anchor,pins[anchor]))
    if not d.full_table(raw) or not raw['width_above_both_parent_readings']:
        return None
    if not all(r['distinct_fixed_original_four_to_three']['passes'] and
               r['distinct_fixed_original_four_to_three']['complete_original']!=r['original'] for r in raw['signs']):
        return None
    return raw


def alternative(source,case,original_other):
    began=perf_counter()
    previous=archive.read(d.HERE/'cases'/f'{case.n}-{case.age:02d}-{case.third:03d}.json.gz')
    if previous['highest_fully_paid_depth']!=1:
        return {'case':asdict(case),'status':'already_paid_or_no_changed_paid_child',
                'prior_depth':previous['highest_fully_paid_depth']}
    tape,_=d.fixed_tape(source,case)
    prefix=tape[:case.age]; idx=case.age//4-1
    old=source.leaves[0]
    ac,bc=old.leaf_checks[idx][:2]
    changed_output=prefix[-2][1]
    changed_companion=prefix[ac][1]
    new0=1+max(v for k in d.laws(prefix) for v in k)
    counts=Counter()
    cache={}
    observer=d.prior.EarlierWords()
    with d.prior.exact_only(observer), patch.object(d.reads,'exact_table',d.prior.wide_reading.exact_table):
        native=d.prior.faithful.NativeReplay(source.base)
        def verify(branch):
            if branch not in cache:
                cache[branch]=d.pay(source,branch,native)
            return cache[branch]
        for info, small, _ in d.options(source,old,case.age,case.third):
            for j,(sa,sz,axes,loss,cuts) in enumerate(original_other.leaf_checks):
                if set(cuts)&set(small.cuts):
                    counts['overlapping_cause']+=1;continue
                fragment=original_other.moves[sa:sz]
                first=fragment[0][1]
                change=lambda v: v if v<source.n else v-first+new0
                sibling=d.menus.translate(fragment,change)
                sibling_axes=tuple(map(change,axes))
                combined=d.combine(((small.axes,small.losses),(sibling_axes,loss)),new0+3,0)
                if not combined or d.has_old_row(source.base,combined[0]) or len(combined[0])<=max(len(small.axes),len(axes)):
                    counts['incompatible_or_unfree']+=1;continue
                new_output=new0+3
                end=case.age+4
                for parent_first in (True,False):
                    h,friend,k=(changed_output,changed_companion,sibling[-2][1]) if parent_first else (sibling[-2][1],sibling[0][1],changed_output)
                    moves=prefix+sibling+(d.menus.offer((friend,h),new_output,True),d.menus.offer((h,new_output),k,False))
                    top=d.menus.Branch(moves,new_output,combined[0],combined[1],(*small.cuts,*cuts),len(moves),(case.age,end),
                                       ((ac,bc,small.axes,small.losses,small.cuts),(case.age,end,sibling_axes,loss,cuts)),None,'different_archived_child')
                    if not native.replay(moves)['passes']:
                        counts['physical_suffix']+=1;continue
                    paid,why=verify(top)
                    if not paid: counts['top_'+why]+=1;continue
                    strict=stricter(source.base,source.n,top)
                    if not strict:counts['strict_sibling_or_pins']+=1;continue
                    # Each incoming reading must hold alone and on the complete
                    # chronology in which it was actually offered.
                    small_actual=d.global_branch(source,small,prefix,ac,4)
                    small0,_=d.prior.independent_names(source.n,small.moves)
                    rel=lambda v:v if v<source.n else v-min(t for _,t,f in small.moves if f)+source.n
                    small_alone=replace(small,moves=small0,axes=tuple(map(rel,small.axes)),output=rel(small.output))
                    other0,_=d.prior.independent_names(source.n,sibling)
                    otheraxes=tuple(v if v<source.n else v-new0+source.n for v in sibling_axes)
                    other_alone=d.menus.Branch(other0,otheraxes[-1],otheraxes,loss,cuts,4,(),(),None,'archived_child')
                    other_actual=d.menus.Branch(prefix+sibling,sibling_axes[-1],sibling_axes,loss,cuts,end,(),(),None,'archived_child')
                    incoming={}
                    for label,child in (('changed_alone',small_alone),('changed_actual',small_actual),
                                        ('other_alone',other_alone),('other_actual',other_actual)):
                        if not native.replay(child.moves)['passes']:
                            counts[label+'_chronology']+=1;break
                        result,why=verify(child)
                        if not result:counts[label+'_'+why]+=1;break
                        incoming[label]=result
                    if len(incoming)!=4:continue
                    assert d.menus.law(source.tape[case.age-1]) not in d.laws(moves)
                    return {'case':asdict(case),'status':'alternate_paid_depth_two','changed_child_lower':info,
                            'archived_other_child':j,'first_parent_payer':parent_first,
                            'physical_tape':moves,'role':asdict(top),'paid_top':paid,'strict_parent_crossing':strict,
                            'four_incoming_checks':incoming,'earlier_rejections':dict(counts),'seconds':perf_counter()-began}
    return {'case':asdict(case),'status':'no_match_in_two_archived_other_children','refusals':dict(counts),'seconds':perf_counter()-began}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--age',type=int,choices=(4,8),required=True);ap.add_argument('--third',type=int);ap.add_argument('--resume',action='store_true')
    args=ap.parse_args();sources,cases=d.manifest(); other=d.prior.branch(d.prior.original()[1]['both_paid_parents'][1]['physical_parent'])
    for c in cases:
        if c.n!=47 or c.intended or c.age!=args.age or c.third>=47 or (args.third is not None and c.third!=args.third):continue
        outfile=d.HERE/'alternate'/f'{c.n}-{c.age:02d}-{c.third:03d}.json.gz'
        if archive.exists(outfile) and args.resume:continue
        result=alternative(sources[47],c,other);d.dump(outfile,result)
        print(c.age,c.third,result['status'],round(result.get('seconds',0),3),flush=True)


if __name__=='__main__':main()
