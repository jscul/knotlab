"""Certify changes of lower cause after one fixed legal old-third substitution."""

import argparse
from collections import Counter
from contextlib import nullcontext
from dataclasses import asdict, replace
import gzip
import json
from pathlib import Path
import sys
from time import perf_counter
from unittest.mock import patch
import records as archive

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'replay'))
from substitution import fixed_tape, laws, manifest, menus, prior
from controls import reads
from verify_upper import paid_search

SLICE = (4, 8, 14, 18)


def merged(*items):
    result = {}
    for name, value in (pair for pairs in items for pair in pairs):
        if result.get(name, value) != value:
            return None
        result[name] = value
    return result


def panel(pins, output, excluded):
    axes = (*sorted(pins), output)
    word = ''.join(str(pins[v]) for v in axes[:-1]) + str(excluded)
    return axes, (word, word.translate(menus.FLIP))


def forced(axes, losses, value):
    w, = (w for w in losses if int(w[-1]) != value)
    return tuple((v, int(b)) for v, b in zip(axes[:-1], w[:-1], strict=True))


def combine(panels, output, value):
    pins = merged(*(forced(axes, loss, value) for axes, loss in panels))
    return panel(pins, output, value) if pins is not None else None


def has_old_row(base, axes):
    frozen = set(axes)
    return any(all(x in frozen for x in k) for k in base)


def options(source, src, local, third):
    idx = local // 4 - 1
    start, end, _, _, _ = src.leaf_checks[idx]
    primary = src.moves[start][0]
    close = src.moves[end-1]
    holder = src.moves[end-2][1]
    partner = src.leaf_checks[1-idx]
    second_rows = [(k, row) for k, row in enumerate(source.base) if third in row]
    for anchor, direct in (primary, primary[::-1]):
        for a, first in enumerate(source.base):
            if anchor not in first:
                continue
            for d, donor in second_rows:
                if a == d or {a,d}.intersection(partner[4]):
                    continue
                bits = merged(((v, 1) for v in first if v != anchor),
                              ((v, 0) for v in donor if v != third), ((direct, 0),))
                if bits is None or anchor in bits or third in bits:
                    continue
                axes, loss = panel(bits, holder, 1)
                if has_old_row(source.base, axes):
                    continue
                # The old unused feeder birth stays in the tape and in all arms.
                moves = src.moves[:end-1] + ((close[0], third, False),) + src.moves[end:]
                changed = start, end, axes, loss, (a, d)
                checked = tuple(changed if i == idx else old for i,old in enumerate(src.leaf_checks))
                leaf = menus.Branch(moves[start:end], holder, axes, loss, (a,d), end-start,
                                    (), (), None, 'two_lower_donors')
                parent = None
                top = combine(((x[2], x[3]) for x in checked), src.output, 0)
                if top is not None and not has_old_row(source.base, top[0]) and len(top[0]) > max(len(x[2]) for x in checked):
                    parent = replace(src, moves=moves, axes=top[0], losses=top[1],
                                     cuts=tuple(i for x in checked for i in x[4]), leaf_checks=checked)
                yield (a, d, anchor, direct), leaf, parent


def global_branch(source, branch, tape, start, length):
    rename = lambda x: x if x < source.n else x - min(v for row in laws(branch.moves) for v in row if v>=source.n) + min(
        v for _,v,f in tape[start:start+length] if f)
    return replace(branch, moves=tape[:start+length], axes=tuple(map(rename,branch.axes)),
                   output=rename(branch.output), mark=start+length,
                   ancestors=tuple(start+i for i in branch.ancestors),
                   leaf_checks=tuple((a+start,b+start,tuple(map(rename,ax)),w,c)
                                     for a,b,ax,w,c in branch.leaf_checks))


def native_summary(paid):
    def fork(f):
        return {'anchor':f['anchor'], 'private':f['private'], 'mark_age':f['mark_age'],
                'reinstall_payer':f.get('reinstall_payer'),
                'arms':{k:{'whole_stage_prefixes_passed':len(a['trace']),
                           'lifted':a['lifted'], 'exact_all_real_states':a['exact_projected_all_real_states']}
                        for k,a in f['arms'].items()}}
    return {'comparisons':paid['decoded_comparisons'],
            'whole_state_extension_proof':paid['whole_state_extension_proof'],
            'literal':{k:{'whole_gates':len(v['trace']),'stage_sha256':prior.object_sha(v['stage'])}
                       for k,v in paid['literal'].items()},
            'final':{k:fork(v) for k,v in paid['final_forks'].items()},
            'earlier':{k:fork(v) for k,v in paid['earlier_forks'].items()},
            'nested':{k:fork(v) for k,v in paid['nested_forks'].items()}}


def full_table(raw):
    t=raw.get('table',{})
    return raw['passes'] and t['before_full'] and t['newly_excluded_exactly_signed_pair'] and (
        t['after_count'] == (1<<t['width'])-2)


def pay(source, branch, native):
    lower = source.base
    cuts = {f'lower_{i}':(i,None) for i in branch.cuts} | {f'birth_{i}':(None,i) for i in branch.ancestors}
    # A retained cut with no payer rejects every reading that claims that cut.
    refusal = prior.earliest_cut_refusal(lower,branch.moves,cuts)
    if refusal:
        return None, 'cut_payer_or_faithfulness'
    raw = prior.faithful.search.parent_raw(source.n,lower,branch)
    if not full_table(raw):
        return None,raw.get('stage') or 'not_full_to_one_signed_pair'
    if len(branch.leaf_checks)==2:
        blocked = []
        first, second=branch.leaf_checks
        outputs=(first[2][-1],second[2][-1])
        common=sorted(set(first[2][:-1]) & set(second[2][:-1]))
        for row in raw['signs']:
            sign=int(row['word'][-1])
            pins=dict(zip(branch.axes,map(int,row['word']),strict=True))
            square=reads.four_to_three(source.n, lower+laws(branch.moves[:-1]),lower+laws(branch.moves),
                                       outputs,branch.output,sign,{common[0]:pins[common[0]]} if common else {})
            if not square['passes'] or square['complete_original']==row['original']:
                blocked.append(row['word'])
            row['distinct_fixed_original_four_to_three']=square
        if blocked:
            return None,'fixed_original_four_to_three'
    p=prior.matched_width.paid_controls(native,source.n,lower,branch.moves,branch.axes,raw['signs'],cuts)
    if not p['passes']:
        return None,'paid_'+p['stage']
    assert p['decoded_comparisons']==2*(1+4*len(cuts))
    return {'role':asdict(branch),'raw':raw,'paid':native_summary(p)},'paid'


def changed_next(source, actual, parts, altered, case, native, observer):
    _,infos=menus.together(parts,(0,1),source.n)
    if set(parts[0].cuts).intersection(parts[1].cuts):
        return None,'intersecting_designated_parent_causes'
    terminal=actual[-2][1]
    combined=combine(((p.axes,p.losses) for p in parts),terminal,0)
    if combined is None or has_old_row(source.base,combined[0]):
        return None,'incompatible_parent_words_or_prior_lower_reading'
    axes,losses=combined
    if len(axes)<=max(len(p.axes) for p in parts):
        return None,'parent_width'
    p=dict(source.root,tape=actual,axes=axes,losses=losses,sign=0,parents=infos,
           third=terminal,outputs=tuple(g['output'] for g in infos))
    pins=dict(zip(axes[:-1],map(int,losses[0][:-1]),strict=True))
    polarity=prior.parent_polarity.parent_readings(source.n,source.base,parts,pins)
    if not (polarity['agreed'] and polarity['both_words_reached'] and polarity['top_output_sign']==0):
        return None,'independent_polarity'
    common=sorted(set(parts[0].axes[:-1]) & set(parts[1].axes[:-1]))
    anchor=4 if 4 in pins else (common[0] if common else min(pins))
    raw=prior.faithful.search.top_raw(source.n,source.base,p,(anchor,pins[anchor]))
    if not full_table(raw) or not raw.get('width_above_both_parent_readings'):
        return None,raw.get('stage') or 'root_shape'
    for row in raw['signs']:
        sq=row['distinct_fixed_original_four_to_three']
        if not sq['passes'] or sq['complete_original']==row['original']:
            return None,'root_fixed_original_square'
    tape=p['tape']; base=source.base; n=source.n
    absent=base+laws(tape[:case.age-1]+tape[case.age:])
    before=base+laws(tape[:-1])
    side=int(case.age>10)
    own=infos[side]
    # Extra deep physical cause must restore the same upper word through its own
    # immediate parent, while the opposite parent stays at its intact sign.
    for j,row in enumerate(raw['signs']):
        sign=p['sign']^j
        pinned=reads.units(axes,row['word'])
        same=reads.same_original(n,((before,pinned+tuple(reads.lit(x,sign) for x in p['outputs'])),
                                    (absent,pinned+(reads.lit(p['outputs'][side],1-sign),reads.lit(p['outputs'][1-side],sign)))))
        if same is None:
            return None,'substitute_same_original_sibling'
        expect=pinned+reads.fixed_original(n,same)
        with reads.Exact(absent) as cut,reads.Exact(before) as old,reads.Exact(absent,reads.reimpose(own['axes'],own['losses'])) as restored:
            returned=cut.model(expect+(reads.lit(p['outputs'][side],1-sign),reads.lit(p['outputs'][1-side],sign)))
            intact=old.model(expect+tuple(reads.lit(x,sign) for x in p['outputs']))
            bypass=restored.model(pinned)
        if not returned or not intact or bypass:
            return None,'substitute_parent_reimposition'
        assert not prior.faithful.realizes((menus.law(tape[case.age-1]),),int(returned,16))
        row['cuts'][f'birth_{case.age}']={'crossed':returned,'same_original':hex(same),
                                         'actual_before_at_same_original':intact,'own_parent_reimposed':None,
                                         'removed':menus.law(tape[case.age-1]),'nominal_parent':side}
    raw['interventions'][f'birth_{case.age}']=(None,case.age)
    cuts=raw['interventions']
    if prior.earliest_cut_refusal(base,tape,cuts):
        return None,'root_literal_cut'
    for order,serial in prior.serial_tapes(n,parts,p,None):
        result=native.replay(serial)
        if not result['passes']:
            return None,'root_serial_payment'
        observer.trace(base,result['trace'])
    pvt=prior.matched_width.paid_controls(native,n,base,tape,axes,raw['signs'],cuts)
    if not pvt['passes']:
        return None,'root_paid_'+pvt['stage']
    assert pvt['decoded_comparisons']==90
    direct=[prior.fixed_original_parents(n,base,parts,r['word'],j,int(r['original'],16))
            for j,r in enumerate(raw['signs'])]
    recurrence=paid_search.surviving_output(base,p,raw)
    return {'proposal':p,'raw':raw,'paid':native_summary(pvt),'parent_polarity':polarity,'both_serial_orders_paid':True,
            'same_input_both_parent_orders':direct,'output_companion':recurrence},'paid'


def dump(path, document):
    path.parent.mkdir(parents=True,exist_ok=True)
    blob=json.dumps(document,separators=(',',':')).encode()
    temp=path.with_suffix('.tmp')
    temp.write_bytes(gzip.compress(blob,compresslevel=4,mtime=0))
    temp.replace(path)


def screen(source,case,save):
    t0=perf_counter()
    actual,_=fixed_tape(source,case)
    side=int(case.age>10)
    local=case.age-10*side
    src=source.leaves[side]
    hs=list(options(source,src,local,case.third))
    observer=prior.EarlierWords()
    highest=0; dispositions=Counter(); best={}
    once={}
    def certify(br,native):
        if br not in once:
            once[br]=pay(source,br,native)
        return once[br]
    def whole(branch,native):
        tr=native.replay(branch.moves)
        if tr['passes']:observer.trace(source.base,tr['trace'])
        return tr['passes']
    anchors=prior.declared_anchors(source.anchors) if source.anchors else nullcontext()
    with prior.exact_only(observer), anchors, patch.object(reads,'exact_table',prior.wide_reading.exact_table):
        native=prior.faithful.NativeReplay(source.base)
        for info,small,parent in hs:
            start=case.age-4
            local_small=global_branch(source,small,actual,start,4)
            # A second standalone first join uses next-fresh local labels even when
            # the selecting history contained another paid branch before it.
            isolated_names,trouble=prior.independent_names(source.n,small.moves)
            assert not trouble
            minfresh=min(v for _,v,f in small.moves if f)
            normal=lambda v:v if v<source.n else v-minfresh+source.n
            small=replace(small,moves=isolated_names,axes=tuple(map(normal,small.axes)),output=normal(small.output))
            if not whole(small,native) or not whole(local_small,native):
                dispositions['child_whole_payment']+=1;continue
            a,why=certify(small,native)
            if not a:dispositions['child_'+why]+=1;continue
            b,why=certify(local_small,native)
            if not b:dispositions['contextual_child_'+why]+=1;continue
            if highest<1:
                highest=1;best={1:{'donor':info,'isolated':a,'actual':b}}
            if parent is None:
                dispositions['incompatible_parent_or_unfree_inputs']+=1;continue
            if not whole(parent,native):
                dispositions['parent_whole_payment']+=1;continue
            a2,why=certify(parent,native)
            if not a2:dispositions['parent_'+why]+=1;continue
            parent_actual=global_branch(source,parent,actual,side*10,10)
            if not whole(parent_actual,native):
                dispositions['contextual_parent_whole_payment']+=1;continue
            b2,why=certify(parent_actual,native)
            if not b2:dispositions['contextual_parent_'+why]+=1;continue
            if highest<2:
                highest=2;best={1:{'donor':info,'isolated':a,'actual':b},2:{'isolated':a2,'actual':b2}}
            if source.n==47:break
            if not native.replay(actual)['passes']:
                dispositions['root_whole_payment']+=1;break
            parts=list(source.leaves);parts[side]=parent
            if side==0:
                physical_other=prior.second_in_actual_context(source.n,actual,parts[1],source.root)
                context,why=certify(physical_other,native)
                if not context:dispositions['contextual_sibling_'+why]+=1;continue
            else:
                context={'checked_unchanged_archived_parent':0}
            top,why=changed_next(source,actual,parts,parent,case,native,observer)
            if not top:dispositions['root_'+why]+=1;continue
            highest=3;best={1:{'donor':info,'isolated':a,'actual':b},
                            2:{'isolated':a2,'actual':b2,'other_actual':context},3:top}
            break
    doc={'case':asdict(case),'entire_offered_tape':actual,'donor_pairs_in_fixed_order':len(hs),
         'highest_fully_paid_depth':highest,'failed':dict(dispositions),'best':best,'seconds':round(perf_counter()-t0,4)}
    if save:dump(HERE/'cases'/f'{case.n}-{case.age:02d}-{case.third:03d}.json.gz',doc)
    return doc


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--n',type=int,choices=(47,139),required=True)
    parser.add_argument('--age',type=int)
    parser.add_argument('--third',type=int)
    parser.add_argument('--take',type=int)
    parser.add_argument('--skip',type=int,default=0)
    parser.add_argument('--no-save',action='store_true')
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    sources,cases=manifest()
    tasks=[c for c in cases if c.n==args.n and not c.intended and c.age in SLICE
           and c.third<c.n and (args.age is None or c.age==args.age) and (args.third is None or c.third==args.third)]
    tasks=tasks[args.skip:][:args.take]
    for c in tasks:
        if args.resume and archive.exists(HERE/'cases'/f'{c.n}-{c.age:02d}-{c.third:03d}.json.gz'):continue
        result=screen(sources[c.n],c,not args.no_save)
        print(c.n,c.age,c.third,result['highest_fully_paid_depth'],result['seconds'],result['failed'] if args.third is not None else '',flush=True)


if __name__=='__main__':main()
