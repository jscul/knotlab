"""Literal independent replay of both parents, the winning top and all nested matched controls."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
import gzip
import json
from pathlib import Path

from pysat.solvers import Minisat22
from survivors import ARCH
from verify_physical import HERE, ROOT, cnf, literals, read, decoded, verify
from separation import OriginalPaths

CASES=(('0-51','48006-113019','8f931cb2fbff02d01422ce4ceaddd02f7af985c27ad2dfdebc7a8e847ab18215'),
       ('2-thinned','232665-562068','5c022d5fc271e184622f7c09150cf18ce51a030fd76a20b3d49654d508a45d6e'),
       ('0-thinned','672635-2227288','06bd88fc530f665d072c3955277c37be1f5b4f43b85b3c02f2c32ee022425624'))


def digest(xs):
    return sha256(json.dumps(xs,separators=(',',':')).encode()).hexdigest()


def output(code,axes):
    return ''.join(str((code>>v)&1) for v in axes)


def valid(code,stage):
    return all(len({(code>>v)&1 for v in row})>1 for row in stage)


def canonical(offer):
    a,c,b=offer
    return tuple(a),c,b


def project(rows,axes):
    return table(tuple(sorted(rows)),tuple(axes))


@lru_cache(maxsize=None)
def table(stage,axes):
    data=bytearray()
    with Minisat22(bootstrap_with=cnf(stage,None)) as solver:
        for word in product((0,1),repeat=len(axes)):
            data.append(solver.solve(assumptions=literals(zip(axes,word,strict=True))))
    return bytes(data)


def table_matches(rows,axes,summary):
    bits=project(rows,axes)
    missing=[format(i,f'0{len(axes)}b') for i,v in enumerate(bits) if not v]
    assert missing==summary
    return len(bits)-len(missing)


def optional_model(stage, fixed, extra=()):
    with Minisat22(bootstrap_with=cnf(stage,None)+list(extra)) as board:
        return board.solve(assumptions=literals(fixed))


def shifts(value,pivot):
    return value+2 if value>=pivot else value


def replace(move,pivot):
    p,c,f=move
    return tuple(shifts(n,pivot) for n in p), shifts(c,pivot), f


def laws(moves):
    return tuple(tuple(sorted((*p,v))) for p,v,_ in moves)


def lifted(code, level):
    p,q=level['private']; a,b=level['lift_opposite_real_names']; lo=(1<<p)-1
    return (code&lo)|((code&~lo)<<2)|((1^((code>>a)&1))<<p)|((1^((code>>b)&1))<<q)


def trace(start, actual, receipt, counts):
    stage=start
    assert len(actual)==len(receipt)
    for move,row in zip(actual,receipt,strict=True):
        payer,c,fresh=move
        assert canonical((row['payer'],row['third'],row['fresh']))==move
        active=set().union(*map(set,stage))
        assert (c==max(active)+1) if fresh else (c in active)
        d=[i for i,k in enumerate(stage) if set(payer)<=set(k)]
        assert d and d==row['payer_indices']
        k,=laws((move,)); assert len(set(k))==3 and k not in stage and k==tuple(row['knot'])
        stage=stage+(k,); counts['payer_checked_offers_including_repeated_prefixes']+=1
        assert digest(stage)==row['stage_sha256']
    return stage


def matched(n,start,mark,tail,axes,expected,fork,counts,earlier=()):
    p,q=fork['private']; anchor=tuple(fork['anchor'])
    assert p==max(set().union(*map(set,start)))+1 and q==p+1
    assert set(anchor).isdisjoint(set(axes)|set(mark[0])|{mark[1]}) and max(anchor)<n
    assert tuple(fork['lift_opposite_real_names'])==(anchor[0],mark[1])
    assert not mark[2] and tuple(fork['reinstall_payer'])==mark[0]
    encoded=tuple(shifts(b,p) for b in axes)
    assert encoded==tuple(fork['encoded_axes'])
    sponsored=trace(start,((anchor,p,True),((anchor[0],p),q,True)),fork['sponsors'],counts)
    ends={}
    for refusal in fork['earlier_refusals']:
        # A fully decoded true arm can precede a rejected fresh alternative. These are not
        # additional successful matched comparisons. Rebuild the actual published obstruction.
        assert refusal['prep'] is None and set(refusal['arms'])=={'fresh'}
        alt=tuple(refusal['anchor']); true_pair=tuple(refusal['reinstall_payer']); x,=set((*mark[0],mark[1]))-set(true_pair)
        start_alt=start+laws(((alt,p,True),((alt[0],p),q,True)))
        future=tuple(replace(m,p) for m in tail)
        alt_true=start_alt+laws(((true_pair,x,False),)+future)
        assert project(alt_true,encoded)==project(expected['true'],axes)
        counts['earlier_true_decoded_before_failed_matching_fresh']+=1
        bad=refusal['arms']['fresh']; target=tuple(bad['knot']); events=(((p,q),x,False),)+future
        pos=next(i for i,m in enumerate(events) if laws((m,))[0]==target)
        pre=start_alt+laws(events[:pos]); affected=pre+(target,); ctx=bad['native']; assert bad['failure']=='whole_stage_missing_word'
        signed=tuple(zip(ctx['triple'],map(int,ctx['word']),strict=True)); assert not optional_model(affected,signed)
        counts['rejected_earlier_fresh_with_direct_missing_ternary_word']+=1
    for arm,start_move in (('true',mark),('fresh',((p,q),mark[1],False))):
        receipt=fork['arms'][arm]
        required=(start_move,)+tuple(replace(m,p) for m in tail)
        finished=trace(sponsored,required,receipt['trace'],counts)
        real=expected[arm]
        assert sorted(tuple(shifts(n,p) for n in k) for k in real)==sorted(k for k in finished if p not in k and q not in k)
        public=project(real,axes)
        assert project(finished,encoded)==public
        score=receipt['comparison']
        assert sha256(public).hexdigest()==score['table'] and tuple(score['decoded_axes'])==axes and tuple(score['encoded_axes'])==encoded
        for row in receipt['lifted']:
            original=int(row['real'],16); physical=original
            for level in (*earlier,fork): physical=lifted(physical,level)
            assert physical==int(row['paid_state'],16) and valid(physical,finished)
            assert output(physical,encoded)==row['word']
            assert (physical&((1<<n)-1))==(original&((1<<n)-1))==int(row['original'],16)
            counts['explicit_signed_lifts']+=1
        ends[arm]=finished
        counts['full_decoded_arms']+=1
    return ends


def signatures(n,base,tape,axes,omits,saved,actual,outs):
    intact=actual['intact']; before=intact[:-1]
    assert table_matches(before,axes,saved['table']['before_missing'])==saved['table']['before_count']
    assert table_matches(intact,axes,saved['table']['after_missing'])==saved['table']['after_count']
    assert all((w[:i]+str(1-int(w[i]))+w[i+1:]) not in saved['table']['after_missing'] for w in saved['table']['after_missing'] for i in range(len(w)))
    ret=0; squared=[]
    for si,row in enumerate(saved['signs']):
        w=row['word']; fixed=tuple(zip(axes,map(int,w),strict=True)); before_code=int(row['before'],16); sib=int(row['after_sibling'],16)
        assert valid(before_code,before) and valid(sib,intact)
        assert output(before_code,axes)==w and output(sib,axes)==row['sibling_word']
        low=(1<<n)-1
        assert before_code&low==sib&low==int(row['original'],16) and sum(x!=y for x,y in zip(w,row['sibling_word']))==1
        assert not optional_model(intact,fixed)
        if outs:
            separate=base+laws(tape[:max(info['mark'] for info in outs)])
            f=[pair for pair in fixed if pair[0]<n]; sign=int(w[-1]); outnames=[p['output'] for p in outs]
            assert optional_model(separate,f+[(v,sign) for v in outnames]); assert all(not optional_model(separate,f+[(v,1-sign)]) for v in outnames)
            sq=row['distinct_fixed_original_four_to_three']; u=int(sq['complete_original'],16)
            pins=[(i,(u>>i)&1) for i in range(n)]+[(axes[-1],sign)]
            for tag,stage in (('before',before),('after',intact)):
                for word,state in sq[tag].items():
                    assert optional_model(stage,pins+list(zip(outnames,map(int,word),strict=True)))==(state is not None)
                    if state is not None:
                        code=int(state,16); assert valid(code,stage) and code&low==u and output(code,outnames)==word
            assert len([v for v in sq['before'].values() if v])==4 and [k for k,v in sq['after'].items() if v is None]==[str(sign)*2]
            squared.append(hex(u))
        for label,(ld,bd) in omits.items():
            old=base[ld] if ld is not None else laws(tape[bd-1:bd])[0]
            arm=actual[label]; cell=row['cuts'][label]; code=int(cell['crossed'],16)
            assert valid(code,arm) and not valid(code,(old,)) and output(code,axes)==w
            if outs:
                j=cell['nominal_parent']; assert [int((code>>v)&1) for v in outnames]==[int(i==j)^sign for i in range(2)]
                own=outs[j]; deny=[[-e for e in literals(zip(own['axes'],map(int,b),strict=True))] for b in own['losses']]
                assert not optional_model(arm,fixed,deny)
            if bd is not None:
                u=int(cell['same_original'],16); assert code&low==u
                pins=list(fixed)+[(i,(u>>i)&1) for i in range(n)]
                if outs:pins.extend((v,sign) for v in outnames)
                assert optional_model(before,pins)
            ret+=1
    return {'complete_before':saved['table']['before_count'],'complete_after':saved['table']['after_count'],
            'lost':saved['table']['after_missing'],'actual_signed_cuts':ret,'separate_4_to_3_complete_inputs':squared}


def control(n,base,tape,axes,signed,paid,outs=None):
    counts=Counter(); omits=signed['interventions']; real={}
    for key,(dl,du) in {'intact':(None,None),**omits}.items():
        starting=base if dl is None else base[:dl]+base[dl+1:]
        kept=tape if du is None else tape[:du-1]+tape[du:]
        cell=paid['literal'][key]
        formed=trace(starting,kept,cell['trace'],counts)
        assert formed==tuple(map(tuple,cell['stage'])); real[key]=formed
    overview=signatures(n,base,tape,axes,omits,signed,real,outs)
    for label,stage in real.items():
        matched(n,stage[:-1],tape[-1],(),axes,{'true':stage,'fresh':stage[:-1]},paid['final_forks'][label],counts)
    for label,(dl,du) in omits.items():
        fork=paid['earlier_forks'][label]
        if dl is not None:
            start=base[:dl]+base[dl+1:]; payer=tuple(fork['reinstall_payer']); z,=set(base[dl])-set(payer)
            marked=(payer,z,False); tail=tape
        else:
            start=base+laws(tape[:du-1]); marked=tape[du-1]; tail=tape[du:]
        ends=matched(n,start,marked,tail,axes,{'true':real['intact'],'fresh':real[label]},fork,counts)
        for arm,e in ends.items():
            p=fork['private'][0]; last=replace(tape[-1],p); new_axes=tuple(shifts(x,p) for x in axes)
            matched(n,e[:-1],last,(),new_axes,{'true':e,'fresh':e[:-1]},paid['nested_forks'][label+'_'+arm],counts,earlier=(fork,))
    assert counts['full_decoded_arms']+counts['earlier_true_decoded_before_failed_matching_fresh']==paid['decoded_table_comparisons']
    return overview|dict(counts)|{'literal_histories':len(real),'paid_true_fresh_comparisons':counts['full_decoded_arms']//2}


def run(history, pair, expected_hash):
    winner=ARCH/'paid_native'/f'stream-{history}-{pair}.json.gz'
    data,sha=read(winner); assert sha==expected_hash
    source,source_sha=read(ARCH/f'sample_distance_stream-{history}-full-{pair}.json.gz')
    base=tuple(map(tuple,source['base'])); n=source['n']; ev=source['base_source']; origin=Path(ev['path']); growth=json.loads(origin.read_bytes());
    assert sha256(origin.read_bytes()).hexdigest()==ev['sha256'] and data['source_receipt']==ev
    snapshot,=[s for s in growth['snapshots'] if ev['target'] in s['target_sizes']]
    assert source['base_sha256']==data['base_sha256']==digest(base)==snapshot['roster_sha256']
    ids=snapshot['physical_name_for_original_index']; physical=tuple(tuple(ids[v] for v in k) for k in base)
    assert digest(physical)==ev['physical_roster_sha256']; assert set(physical)<=set(map(tuple,growth['all_retained_raw_knots']))
    assert len(base)==ev['birth_count'] and n==len(ids)
    positions={tuple(k):i for i,k in enumerate(growth['all_retained_raw_knots'])}
    order=[positions[k] for k in physical]; assert order==sorted(order)
    if ev['state']=='retained chronological prefix': assert order==list(range(len(base)))
    publication=source['passing_candidates'][0]
    parents_raw=decoded({'source_receipt':ev},publication)
    panels={}
    graded=verify(physical,*parents_raw,panels)
    frame,draw_sha=read(ARCH/f'sample_distance_stream-{history}-at-8000000.json.gz')
    draw=next(d for d in frame['signed_draws'] if d['variant_indices']==publication['physical_variant_indices'])
    assert graded['distances']==draw['profile'] and graded['distances_without_shared']==draw['profile_avoiding_shared_name']
    names=graded['hidden_in_slot_order'];shared=graded['shared_raw']
    from types import SimpleNamespace
    series=OriginalPaths(SimpleNamespace(roster=physical))
    closest={}
    for omit,tag in ((None,'whole'),(shared,'without_shared_name')):
        matrix,path=series.matrix(names[:4],names[4:],omit); d,left,right,(physical_path,original_rows)=path
        closest[tag]={'minimum':d,'matrix':matrix,'nearest_raw_path':physical_path,'retained_original_rows0':[(i,physical[i]) for i in original_rows]}
    assert closest['whole']['minimum']==draw['steps'] and closest['without_shared_name']['minimum']==draw['steps_avoiding_shared_name']
    w=data['results'][0]['top']['winner']; proposal=w['proposal']; parent=[]
    for item in w['both_paid_parents']:
        p=item['physical_parent']; tape=tuple(map(canonical,p['moves'])); axes=tuple(p['axes']); row=control(n,base,tape,axes,item['signed'],item['paid'])
        leaves=[]
        for (age,end,q,losses,cuts), recorded in zip(p['leaf_checks'],item['signed']['first_joins'],strict=True):
            q=tuple(q); formed=base+laws(tape[age:end]); pre=formed[:-1]
            assert table_matches(pre,q,[])==32 and table_matches(formed,q,sorted(losses))==30
            for d in cuts:
                erased=formed[:d]+formed[d+1:]
                for word,state in zip(losses,recorded['returns'][str(d)],strict=True):
                    code=int(state,16); assert valid(code,erased) and not valid(code,(base[d],)) and output(code,q)==word
            leaves.append([list(q),losses])
        old_panel=None
        if p['earlier_top']:
            at,old_axes,old_words,third=p['earlier_top'];old_axes=tuple(old_axes);prev=base+laws(tape[:at-1]); new=base+laws(tape[:at]);
            btab=project(prev,old_axes);atab=project(new,old_axes)
            missing=[format(i,f'0{len(old_axes)}b') for i,v in enumerate(atab) if not v];
            assert all(btab[int(w,2)] and not atab[int(w,2)] for w in old_words) and all((w[:i]+str(1-int(w[i]))+w[i+1:]) not in missing for w in missing for i in range(len(w)))
            for j,word in enumerate(old_words):
                sign=int(p['losses'][0][-1])^j
                for d in p['cuts']:
                    assert optional_model(new[:d]+new[d+1:],list(zip(old_axes,map(int,word),strict=True))+[(third,sign)])
            old_panel={'age':at,'axes':old_axes,'before':sum(btab),'after':sum(atab),'missing':missing,'eight_signed_old_parent_returns':True}
        parent.append(row|{'kind':p['family'],'own_four_write_leaves':leaves,'earlier_A_original_closing':old_panel})
        print('parent audited',row,flush=True)
    main=control(n,base,tuple(map(canonical,proposal['tape'])),tuple(proposal['axes']),w['raw'],w['paid'],proposal['parents'])
    print('top audited',main,flush=True)
    orig=Path('research/GROWN-LOWER-SUPPLY-20261206-001/referee/growth.json'); earlier=json.loads((ROOT/orig).read_bytes())[str(ev['stream'])]
    return {'paid_sha256':sha,'nominated_role_sha256':source_sha,'native_lower_authority':ev,
            'independent_native_growth_replay':str(orig),'native_raw_proposals':growth['total_proposals'],
            'full_raw_retained_before_thinning':len(growth['all_retained_raw_knots']),'thinned_original_rows':len(base),
            'independent_growth_replay_extract':earlier,'fresh_true_hypotheses_and_steps':proposal['tape'],
            'first_role_draw':draw['draw'],'draw_summary_sha':draw_sha,'eight_real_hidden_names_in_role_order':names,'original_steps':closest,
            'primitive_original_word_count':list(panels.values())[0],'original_retention_positions_before_thinning0':order,
            'physical_original_axes_followed_by_new_compact_output':[*(ids[v] for v in proposal['axes'][:-1]),proposal['axes'][-1]],
            'compact_measured_axes':proposal['axes'],'both_parents':parent,'top':main,'different_recomputed_projected_tables_through_this_case':table.cache_info().currsize}


if __name__=='__main__':
    q={history:run(history,pair,sha) for history,pair,sha in CASES}
    (HERE/'paid_winner.json').write_text(json.dumps(q,indent=2)+'\n')
