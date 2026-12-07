"""Carry a changed upper through the actual 139-original history and its omissions."""
from argparse import ArgumentParser
from contextlib import nullcontext
from dataclasses import replace
from time import perf_counter
from unittest.mock import patch
from pathlib import Path
import sys

from relay import old, R, plan, lift_branch, stored, signed_table, extra_axis, local_target, forcing_bit, HERE


def augment_cut(raw, n, base, tape, axes, age, required, opposite=()):
    label = 'birth_'+str(age)
    assert label not in raw['interventions']
    before = R.literal_stage(base,tape[:-1])
    erased = R.literal_stage(base,tape,birth=age)
    for i, line in enumerate(raw['signs']):
        pins = R.units(axes,line['word'])
        pre = pins + tuple(R.lit(v,b^i) for v,b in required)
        post = pins + tuple(R.lit(v,b^i) for v,b in opposite)
        original = R.same_original(n,((before,pre),(erased,post)))
        if original is None:
            return False
        with R.Exact(erased) as reader:
            model = reader.model(post+R.fixed_original(n,original))
        assert model
        line['cuts'][label] = {'crossed':model,'same_original':hex(original),'restored_by_substitute_omission':True}
    raw['interventions'][label] = (None,age)
    return True


def serial(n, parents, info, tape):
    stop = max(p['mark'] for p in info)
    for order in ((0,1),(1,0)):
        prefix, other = old.menus.together(parents,order,n)
        labels={v:v for v in range(n)}
        for i in (0,1):
            end=info[i]['mark']
            sz=len(parents[i].moves)
            original=[z for _,z,f in tape[end-sz:end] if f]
            last=other[i]['mark']
            back=[z for _,z,f in prefix[last-sz:last] if f]
            labels.update(zip(original,back,strict=True))
        width=n+sum(f for _,_,f in prefix)
        for _,z,f in tape[stop:]:
            if f:
                labels[z]=width
                width+=1
        yield order,prefix+old.menus.translate(tape[stop:],labels.__getitem__)


def compact_local(leaf,raw):
    if not raw['passes']:
        return raw
    return {'scope':leaf.axes,'losses':leaf.losses,'cut_labels':list(raw['interventions']),
            'table':raw['table'],'signed':raw['signs']}


def grade(source,age,z,w,wide=False):
    started=perf_counter()
    n,base=source.n,source.base
    actual,name,mark,intended,(k,c)=plan(source.tape,n,age,z,w)
    x,h,y=intended
    outer=age==22
    meta={'n':n,'age':age,'z':z,'w':w,'changed_upper':actual,'displaced':intended}
    def end(status,**details):
        return meta|details|{'status':status,'elapsed':round(perf_counter()-started,4)}
    parent_list=list(source.leaves)
    infos=[]
    for i, orig in enumerate(source.root['parents']):
        infos.append(orig|{'mark':mark(orig['mark']), 'ancestors':tuple(mark(j) for j in orig['ancestors']),
                           'output': name(orig['output']), 'axes':tuple(map(name,orig['axes']))})
    if not outer:
        i=(age-1)//10
        local_age=age-10*i
        offset=7*i
        if z>=n and z<n+offset:
            return end('separate_parent_uses_other_parents_grown_third')
        local_z=z-offset if z>=n else z
        local_w=w-offset if w>=n else w
        parent_list[i],_,_=lift_branch(parent_list[i],n,local_age,local_z,local_w,wide=wide)
    parents=tuple(parent_list)
    output=tuple(map(name,source.root['outputs']))
    axes=tuple(map(name,source.root['axes']))
    p=source.root|{'tape':actual,'parents':infos,'outputs':output,'third':name(source.root['third']),'axes':axes}
    losses=tuple(p['losses'])
    if wide:
        if outer:
            role=(source.root['axes'],source.root['losses'])
        else:
            role=local_target(source.leaves[(age-1)//10],age-10*((age-1)//10))
            # Source parent originals agree globally; converted private outputs
            # do not enter this phase comparison.
            affected=(age-1)//10
            fresh_offset=0 if affected==0 else sum(f for _,_,f in actual[:infos[0]['mark']])
            b=parents[affected]
            infos[affected] |= {'axes':tuple(v if v<n else v+fresh_offset for v in b.axes),'losses':b.losses}
        axes,losses=extra_axis(axes,losses,z,forcing_bit(role,(source.root['axes'],source.root['losses'])))
        p.update(axes=axes,losses=losses,parents=infos)
    score_sign=p['sign']
    meta.update({'axes':axes,'losses':losses,'two_earned_outputs':output,'true_parents':infos})
    if outer:
        assert (x,y)==output and c==p['third']
    if not outer:
        literal,computed=old.menus.together(parents,(0,1),n)
        assert literal==actual[:max(q['mark'] for q in infos)]
    before=R.literal_stage(base,actual[:-1]);after=R.literal_stage(base,actual)
    with R.Exact(before) as b,R.Exact(after) as a:
        desired=R.units(axes,losses[0])
        pre=b.model(desired);post=a.model(desired)
        if pre is None or post is not None:
            return end('required_signed_word',pre=pre,post=post)
    chronology=old.chronology(base,actual)
    if chronology:
        return end('chronology',first=chronology)
    with old.declared_anchors(source.anchors), old.exact_only(old.EarlierWords()):
        native=old.faithful.NativeReplay(base)
        inspected=[]
        if not outer:
            early=parents[(age-1)//10]
            baseline=R.parent_raw(n,base,early)
            if not baseline['passes']:
                return end('separate_'+baseline['stage'],first=baseline)
            standalone=native.replay(early.moves)
            if not standalone['passes']:
                return end('separate_native',first=standalone['first_refusal'])
            local_grade=old.matched_width.paid_controls(native,n,base,early.moves,early.axes,baseline['signs'],baseline['interventions'])
            if not local_grade['passes']:
                return end('separate_'+local_grade['stage'],first=local_grade.get('failed_role'))
            inspected.append({'mode':'separate','tape':early.moves,'raw':baseline,'paid':local_grade})
            actual_second=old.second_in_actual_context(n,actual,parents[1],p)
            contextual=R.parent_raw(n,base,actual_second)
            if not contextual['passes']:
                return end('actual_second_'+contextual['stage'],first=contextual)
            context_grade=old.matched_width.paid_controls(native,n,base,actual_second.moves,actual_second.axes,
                                                          contextual['signs'],contextual['interventions'])
            if not context_grade['passes']:
                return end('contextual_'+context_grade['stage'],first=context_grade.get('failed_role'))
            inspected.append({'mode':'second_actual','tape':actual_second.moves,'raw':contextual,'paid':context_grade})
        else:
            inspected.append({'mode':'both_unchanged_10_write_parents','archived_decoded_comparisons':[50,50]})
        ordinary=native.replay(actual)
        if not ordinary['passes']:
            return end('native',first=ordinary['first_refusal'])
        serialized=[]
        for order,seq in serial(n,parents,infos,actual):
            hist=native.replay(seq)
            if not hist['passes']:
                return end('serial_native',order=order,first=hist['first_refusal'])
            serialized.append({'order':order,'tape':seq,'trace':hist})
        original_four=R.four_to_three
        def four(nn,before,after,outputs,third,sign,public):
            # At a fixed complete original the original relay z is fixed. A witnessed
            # positive may choose that original, as in the inherited control.
            pins=dict(public)
            if outer and z<n:
                pins[z]=sign
            if outer and w<n:
                pins[w]=1-sign
            return original_four(nn,before,after,outputs,third,sign,pins)
        original_pins={v:int(b) for v,b in zip(axes,losses[0]) if v<n}
        polarity=old.parent_polarity.parent_readings(n,base,parents,original_pins)
        if not (polarity['agreed'] and polarity['both_words_reached'] and polarity['top_output_sign']==score_sign):
            return end('polarity',polarity=polarity)
        with patch.object(R,'exact_table',old.wide_reading.exact_table), patch.object(R,'four_to_three',four):
            raw=R.top_raw(n,base,p,(4,int(losses[0][axes.index(4)])))
        if not raw['passes']:
            return end(raw['stage'],first=raw.get('failed_cut'),raw=raw)
        if not all(row['distinct_fixed_original_four_to_three']['passes'] and
                   row['distinct_fixed_original_four_to_three']['complete_original']!=row['original'] for row in raw['signs']):
            return end('old_output_fixed_original_four_to_three',raw=raw)
        if not (raw['table']['before_full'] and raw['table']['after_count']==(1<<len(axes))-2 and raw['table']['newly_excluded_exactly_signed_pair']):
            return end('other_words_lost',raw=raw)
        # Each unchanged source and both physically prepared outputs remain witnessed
        # at the same full originals as the final signed readout.
        both=[old.fixed_original_parents(n,base,parents,line['word'],score_sign^i,int(line['original'],16))
              for i,line in enumerate(raw['signs'])]
        assert all(len(q['individual'])==2 and len(q['serial_orders'])==2 for q in both)
        before=R.literal_stage(base,actual[:-1]);after=R.literal_stage(base,actual)
        physical_x,=set(actual[-1][0])-{p['third']}
        final_outputs=(physical_x,actual[-1][1])
        physical_four=[four(n,before,after,final_outputs,p['third'],score_sign^i,{4:int(line['word'][axes.index(4)])})
                       for i,line in enumerate(raw['signs'])]
        if not all(q['passes'] and q['complete_original']!=raw['signs'][i]['original'] for i,q in enumerate(physical_four)):
            return end('physical_output_fixed_original_four_to_three',raw=raw,physical_four=physical_four)
        if outer:
            required=((x,score_sign),(y,score_sign),(k,score_sign))
            changed=((x,score_sign),(y,score_sign),(k,1-score_sign))
        else:
            required=tuple((v,score_sign) for v in output)
            side=(age-1)//10
            changed=tuple((v,score_sign^int(i==side)) for i,v in enumerate(output))
        if not augment_cut(raw,n,base,actual,axes,age,required,changed):
            return end('substitute_same_complete_original',raw=raw)
        strict=old.matched_width.paid_controls(native,n,base,actual,axes,raw['signs'],raw['interventions'])
        if not strict['passes']:
            return end('paid_'+strict['stage'],first=strict.get('failed_role'),raw=raw,paid=strict)
    displaced=signed_table(after,intended)
    assert tuple(sorted(intended)) not in after and all(displaced.values())
    return end('paid',raw=raw,paid=strict,physical_actual=ordinary,serial=serialized,
               parent_same_original=both,checked_local=inspected,physical_four=physical_four,all_eight_displaced=displaced)


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--age',type=int,default=22)
    p.add_argument('--z',type=int,default=52)
    p.add_argument('--w',type=int,default=57)
    a=p.parse_args()
    source=old.sources()[139]
    res=grade(source,a.age,a.z,a.w)
    path=HERE/f'whole_a{a.age}_z{a.z}_w{a.w}.json.gz'
    stored(path,res)
    print(res['status'],res.get('first') if not isinstance(res.get('first'),dict) else str(res['first'])[:240],
          res['elapsed'],path.name,res.get('paid',{}).get('decoded_comparisons'))
