"""Pay a transported, old-caused physical history on a full grown lower."""
from dataclasses import asdict,dataclass
from contextlib import contextmanager
from unittest.mock import patch
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SYS=ROOT/'research/FIFTH-JOIN-TAIL-20261206-001/paid'
sys.path.insert(0,str(SYS))
from physical import faithful,matched_width,paid_search,read,object_sha,file_sha,exact_only,EarlierWords,frozen
from fifth_payment import PaidFourth,current_retained_payers,fixed_original_parents
from fourth_archive import parent_polarity,wide_reading

menus=faithful.menus;search=faithful.search
ROUGH=ROOT/'research/ROUGH-JOINS-AND-CLOSINGS-20261206-001A'
OLD_SCREEN=ROUGH/'screens/rough-01-47.json.gz'
OLD_PAID=ROUGH/'paid/rough-01-47/01.json.gz'


def paid_base(n,base,branch):
    """An old four-cause physical template must earn its own payment on this base."""
    assert len(set(branch.cuts))==4 and len(branch.axes)==len(set(branch.axes))
    assert set(branch.axes)&set(range(n))
    restored=search.parent_raw(n,base,branch)
    if not restored['passes']:return None,{'stage':restored['stage'],'raw':restored}
    table=restored['table']
    if not (table['before_full'] and len(table['after_missing'])==2 and table['newly_excluded_exactly_signed_pair']):
        return None,{'stage':'four_cause_exact_signed_table','raw':restored}
    native=faithful.NativeReplay(base)
    table['canonical']=wide_reading.check_canonical(branch.axes,table['after_missing'])
    receipt=matched_width.paid_controls(native,n,base,branch.moves,branch.axes,restored['signs'],restored['interventions'])
    doc={'stage':'paid' if receipt['passes'] else receipt['stage'],'raw':restored,'paid':receipt,'proposal':asdict(branch)}
    if not receipt['passes']:return None,doc
    expected=2*(1+4*len(restored['interventions']))
    assert receipt['decoded_comparisons']==expected
    last=branch.moves[-1];penultimate=branch.moves[-2]
    output=branch.output
    assert output in last[0] and not last[2] and penultimate[1]==output and penultimate[2] and min(penultimate[0])>=n
    common,=set(last[0])-{output};end=base+menus.laws(branch.moves)
    assert all(common in t for t in end if output in t)
    pair=tuple(sorted((common,output)))
    assert pair in faithful.held_pairs(end) and faithful.fresh_refusal(end,pair) is None
    doc['surviving_private_pair']=pair
    return PaidFourth(branch,pair),doc


def mapped_source(source_base,branch_data,original_map,base,n):
    data=frozen(branch_data);physical={tuple(t):i for i,t in enumerate(base)}
    old_n=len({x for t in source_base for x in t})
    def name(v):return original_map[v] if v<old_n else n+v-old_n
    def cut(i):return physical[tuple(sorted(name(v) for v in source_base[i]))]
    earlier=data.get('earlier_top')
    return menus.Branch(menus.translate(data['moves'],name),name(data['output']),tuple(map(name,data['axes'])),
        data['losses'],tuple(map(cut,data['cuts'])),data['mark'],data['ancestors'],
        tuple((a,z,tuple(map(name,axes)),losses,tuple(map(cut,low))) for a,z,axes,losses,low in data['leaf_checks']),
        (earlier[0],tuple(map(name,earlier[1])),earlier[2],name(earlier[3])) if earlier is not None else None,data['family'])


@contextmanager
def declared_anchors(anchors):
    """Use two specified and disjoint old pairs, including the nested arms."""
    def one(n,prefix,marks,age,tail,axes,targets,models,*,earlier=(),preferred=()):
        target=anchors[int(bool(earlier))]
        attempts=[]
        if max(v for t in prefix for v in t)<n-1 or target not in faithful.held_pairs(prefix) or max(target)>=n:
            return {'passes':False,'failure':'declared_anchor_absent_on_cut','anchor':target}
        for mark in marks:
            if set(target).intersection((*axes,*mark[0],mark[1])):continue
            result=matched_width.compare_fork(n,prefix,mark,age,tail,target,axes,targets,models,earlier)
            if result['passes']:return result|{'reinstall_payer':mark[0],'earlier_refusals':attempts}
            attempts.append({'mark':mark,'attempt':result})
        return {'passes':False,'failure':'declared_anchor_refused','declared_anchor':target,'attempts':attempts}
    with patch.object(matched_width,'find_fork',one):
        yield


def paid_join(n,base,sides,x,specified=None,observed=None):
    """General form of the existing fifth payment with the same gates at every depth."""
    parents=tuple(s.branch for s in sides)
    assert len(parents)==2 and len(parents[0].cuts)==len(parents[1].cuts)
    cuts=set(parents[0].cuts)|set(parents[1].cuts)
    assert len(cuts)==2*len(parents[0].cuts)
    sections=[tuple(v for v in p.axes if v<n) for p in parents]
    if set(sections[0])&set(sections[1])!={x}:return None,{'stage':'joint_measurement_overlap','sections':sections}
    pins={}
    for branch in parents:
        row={v:int(c) for v,c in zip(branch.axes,branch.losses[0]) if v<n}
        if pins and row[x]!=pins[x]:row={v:1-c for v,c in row.items()}
        pins.update(row)
    polarity=parent_polarity.parent_readings(n,base,parents,pins)
    if not (polarity['agreed'] and polarity['both_words_reached']):return None,{'stage':'paid_parent_output_polarity','polarity':polarity}
    sign=polarity['top_output_sign']
    options=[]
    if specified:
        prop=specified['proposal']
        assert prop['sign']==sign and all(pins[i]==int(c) for i,c in zip(prop['axes'][:-1],prop['losses'][0][:-1]))
        assert prop['tape'][-2][0]==specified['physical_left_pair'] and min(specified['physical_left_pair'])>=n
        options=[prop]
    else:
        for prop in menus.top_menu(n,base,parents,pins,sign):
            actual_payer=prop['tape'][-2][0]
            if min(actual_payer)<n or actual_payer not in current_retained_payers(prop,sides,n):continue
            options.append(prop)
        options.sort(key=lambda p:(p['serial_order'],p['tape'][-2:]))
    native=faithful.NativeReplay(base);tried=[];paid_count=0
    for p in options:
        tape=p['tape']; axes=p['axes']
        ids=sys.modules['readout'].top_interventions(p)
        roles={key:(i,k) for key,(i,k,side) in ids.items()}
        assert len(roles)==len(cuts)+2
        row={'proposal':p}
        denial=search.cheap_roles(base,tape,roles)
        if denial:tried.append(row|{'stage':'physical_payer_or_gate','denial':denial});continue
        pre=base+menus.laws(tape[:-1])
        outputs=parent_polarity.signed_output_table(pre,p['outputs'],pins)
        if parent_polarity.supported_words(outputs)!=tuple(frozenset((w,)) for w in polarity['expected_output_words']):
            tried.append(row|{'stage':'preparation_changed_outputs','before':outputs});continue
        row['signed_outputs_before_closing']=outputs
        with patch.object(sys.modules['readout'],'exact_table',wide_reading.exact_table):
            raw=search.top_raw(n,base,p,(x,pins[x]))
        row['raw']=raw
        if not raw['passes']:tried.append(row|{'stage':raw['stage']});continue
        valid=raw['table']['before_full'] and len(raw['table']['after_missing'])==2 and raw['table']['newly_excluded_exactly_signed_pair']
        valid &= raw['width_above_both_parent_readings'] and raw['measured_grown_same_original']
        valid &= all(s['distinct_fixed_original_four_to_three']['passes'] and
                     s['distinct_fixed_original_four_to_three']['complete_original']!=s['original'] for s in raw['signs'])
        if not valid:tried.append(row|{'stage':'exact_signed_and_fixed_original_gate'});continue
        if paid_count==8:break
        paid_count+=1
        row['same_complete_inputs_on_both_parents']=[fixed_original_parents(n,base,parents,s['word'],
                         sign^idx,int(s['original'],16)) for idx,s in enumerate(raw['signs'])]
        if specified is not None:
            row['literal_serial_orders']=[]
            for order in ((0,1),(1,0)):
                serial,info=menus.together(parents,order,n)
                actual=current_retained_payers({'parents':info},sides,n)[0]
                left,right=(q['output'] for q in info)
                fresh=n+sum(k[2] for k in serial)
                serial+=((actual,fresh,True),(tuple(sorted((left,fresh))),right,False))
                serial_check=native.replay(serial)
                if not serial_check['passes']:
                    return None,{'stage':'serial_native_refusal','order':order,'physical':serial_check}
                if observed is not None:observed.trace(base,serial_check['trace'])
                row['literal_serial_orders'].append({'serial_order':order,'tape':serial,
                                                    'whole_lower_replay':serial_check})
        paid=matched_width.paid_controls(native,n,base,tape,axes,raw['signs'],roles)
        row['paid']=paid
        if not paid['passes']:tried.append(row|{'stage':paid['stage']});continue
        assert paid['decoded_comparisons']==2*(1+4*len(roles))
        row['independent']=wide_reading.independent_words(n,base,p,raw)
        row['surviving_output_and_recurrence']=paid_search.surviving_output(base,p,raw)
        pair=tuple(row['surviving_output_and_recurrence']['held_pair_for_a_further_fresh_birth'])
        cuts_order=tuple(i for i,age in roles.values() if i is not None)
        ancestors=tuple(sorted({v for side in p['parents'] for v in (side['mark'],*side['ancestors'])}))
        joined=menus.Branch(tape,p['third'],axes,p['losses'],cuts_order,len(tape),ancestors,(),None,'designed_paid_join')
        return PaidFourth(joined,pair),{'stage':'paid','winner':row,'prior':tried,'named_private_candidates':len(options),'paid_count':paid_count,'polarity':polarity}
    return None,{'stage':'registered_private_options_refused','tried':tried,'named_private_candidates':len(options),'paid_count':paid_count,'polarity':polarity}


def original():
    screen=read(OLD_SCREEN); document=read(OLD_PAID)
    winner=document['results'][0]['top']['winner']
    return tuple(map(tuple,screen['base'])),winner
