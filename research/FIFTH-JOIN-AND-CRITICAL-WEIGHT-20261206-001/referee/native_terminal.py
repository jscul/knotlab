"""Reconcile partial and complete paid episodes against the exact four scheduled pairs."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch
import json

from deep_paid import check_plan
from paid import canonical, checked_refusals
from requalified import strengthened
from receiver import check as check_receiver
from saved_fifths import D, ROOT, digest, read
import wide_paid as gates


@contextmanager
def prebirth_witnesses(enrolled,fast):
    docs={};entries={};reached=set();masks={}
    for job in enrolled if fast else ():
        src=D/'accelerated/paid'/(job['case']+'-prebirths.json.gz')
        if src.exists():
            q=read(src);assert q['unchanged_case']==job
            docs[job['case']]={'sha256':digest(src),'reported':len(q['literal_old_word_observations'])}
            for row in q['literal_old_word_observations']:
                key=(row['prefix_sha256'],tuple(row['physical_knot']))
                assert row['both_equal_words_existed']
                entries.setdefault(key,[]).append((job['case'],row))
    counts=Counter()
    inherited=gates.trace
    def check(start,moves,receipts,totals):
        out=inherited(start,moves,receipts,totals)
        if not entries:return out
        for i,((p,z,fresh),record) in enumerate(zip(moves,receipts,strict=True)):
            if fresh:continue
            row=tuple(record['knot'])
            key=(receipts[i-1]['stage_sha256'] if i else gates.digest(start),row)
            if key in reached:continue
            if key not in entries:
                counts['actual_paid_keys_without_producer_checkpoint']+=1
                continue
            reached.add(key)
            stage=out[:len(start)+i];checked=[]
            for term in stage:
                if term not in masks:masks[term]=sum(1<<v for v in term)
                checked.append(masks[term])
            for case,claim in entries[key]:
                assert set(claim['payer'])<=set(row) and len(set(claim['payer']))==2
                models=claim['words_and_full_states'];assert set(models)=={'000','111'}
                for word,hexword in models.items():
                    state=int(hexword,16)
                    assert all(state&m not in (0,m) for m in checked) and gates.output(state,row)==word
                    counts['literal_models_checked_on_the_reconstructed_stage']+=1
        return out
    result={}
    with patch.object(gates,'trace',check):
        yield result
    result.update({'files':docs,'distinct_saved_stage_and_old_knot_keys':len(entries),'distinct_keys_reached_in_completed_paid_trials':len(reached),**counts})


def serial_history(w, sides, n):
    proposal=w['proposal'];offset=0;moves=[];mapped={}
    for j in proposal['serial_order']:
        src=sides[j];p=src['proposal']
        shift=lambda v: v+offset if v>=n else v
        part=[(tuple(sorted(map(shift,a))),shift(z),f) for a,z,f in map(canonical,p['tape'])]
        moves.extend(part);out=shift(p['third'])
        cb=src['surviving_output_and_recurrence']['held_pair_for_a_further_fresh_birth']
        named=proposal['parents'][j]
        assert named['mark']==len(moves) and named['output']==out and list(map(shift,p['axes']))==named['axes']
        assert p['losses']==named['losses']
        mapped[j]=sorted(map(shift,cb))
        offset+=sum(f for a,z,f in part)
    tape=tuple(map(canonical,proposal['tape']))
    assert tape[:-2]==tuple(moves)
    new=n+offset;pay,z,f=tape[-2];closing,old,f0=tape[-1]
    assert z==new==proposal['third'] and f and not f0
    named=proposal['outputs'];assert old in named
    other,=set(named)-{old};assert other in pay and closing==tuple(sorted((other,z)))
    assert proposal['uses_certified_companion']==(list(pay) in mapped.values())
    return {'chronological_parent_order':proposal['serial_order'],'receiving_held_payer':list(pay),
            'matched_name_was_either_the_existing_companion_or_a_separately_held_pair':True,
            'uses_certified_companion':proposal['uses_certified_companion'],'prep_and_final_write':proposal['tape'][-2:]}


def main(fast,require_final):
    plan=D/'w100-s00-n640-C-topology_paid.json';run=D/('native_640_paid_fast_run' if fast else 'native_640_paid_run')
    state=read(run/'state.json');enrolled=read(plan)['future_paid_cases']
    assert not require_final or state['final']
    with strengthened() as c, prebirth_witnesses(enrolled,fast) as pre:
        complete=check_plan(plan,fast)
    if not fast:
        return complete|{'independent_old_prewrites':c}
    parts=D/'accelerated/partial';tally={};bankmem={};topmem={};extra={};ordered_inputs=[]
    for job in enrolled:
        basepath=ROOT/job['bank']['file'];tpath=ROOT/job['source']['file']
        assert digest(basepath)==job['bank']['sha256'] and digest(tpath)==job['source']['sha256']
        if basepath not in bankmem:bankmem[basepath]=read(basepath)
        if tpath not in topmem:topmem[tpath]=read(tpath)
        bank=bankmem[basepath];n=bank['n'];base=tuple(map(tuple,bank['base']))
        topo=topmem[tpath];req=topo['fifth_signed'][job['signed_position']-1];sides=[];thirds=[];fourths=[]
        verified_ancestors={}
        for ix in req['fourth_indices']:
            side=topo['fourth_signed_reads'][str(ix)];sides.append(side)
            thirds+=side['ordered_role_ids']
        ordered_inputs.append({'position':job['signed_position'],'shared_original_and_sign':req['shared'],
                               'fourth_role_ids':req['fourth_indices'],'two_pairs_of_eight_role_ids':[x['ordered_role_ids'] for x in sides],
                               'physical_original_cause_indices':req['literal_cuts'],'measured_original_count':len(req['original_pins'])})
        d=parts/job['case']
        for i,path in enumerate(sorted(d.glob('fourth-*.json.gz'))):
            assert path.name==f'fourth-{i+1}.json.gz'
            v=read(path);e=v['scientific_result'];assert v['bound_real_role']==sides[i]
            if 'previous_fully_paid_witness' in e:
                older=ROOT/e['previous_fully_paid_witness'];assert digest(older)==e['sha256'];e=read(older)
            assert e['conditional_route_row']==sides[i]
            if v['actually_paid']:
                assert e['status']=='full_paid_fourth_level'
                assert e['verified']['raw']['table']['before_full'] and len(e['verified']['raw']['table']['after_missing'])==2
                fourths.append(e['verified'])
                # Each paid fourth has a complete independently rerun record, either previously
                # deposited at that exact partial digest, or inside the complete final payment.
                if not complete['trials'][job['case']].get('completed_physical_receipt',True):
                    existing=Path(__file__).resolve().parent/'supplements'/f'640-{job["signed_position"]:04}-part{i+1}.json'
                    if existing.exists():
                        sig=read(existing);assert sig['supplemental_partial_receipt_sha256']==digest(path)
                        assert sig['paid_side_in_order']==i+1 and sig['candidate_signed_position']==job['signed_position']
                    else:
                        import supplement
                        extra[f'{job["case"]}/fourth-{i+1}']=supplement.main(path)
            else: assert len(fourths)==i
            for proof in e['parent_checks']:
                row,=proof['results']
                verified_ancestors[row['case_id']]=row
        checked=[]
        for i,path in enumerate(sorted(d.glob('third-*.json.gz'))):
            assert path.name==f'third-{i+1}.json.gz'
            v=read(path);s=v['scientific_result'];leaf,=s['results']
            assert s['base_sha256']==bank['base_sha256'] and s['n']==n
            ident=bank['roles'][thirds[i]];role=ident['proof']
            assert s['input_bindings']['frozen_signed_screen']=={'bank_sha256':digest(basepath),'source_sha256':digest(tpath)}
            assert leaf['rank']==role['rank'] and leaf['case_id']==role['case_id'] and leaf['raw_source_pins']==role['signed_original_pins']
            if leaf['case_id'] in verified_ancestors:
                assert verified_ancestors[leaf['case_id']]==leaf
            elif v['actually_paid']:
                win=leaf['top']['winner']
                assert set(x['lower_index'] for x in role['cut_originals_hex'])=={k for k,f in win['raw']['interventions'].values() if k is not None}
                with strengthened() as count:
                    result=gates.check(base,n,win,8)
                extra[f'{job["case"]}/third-{i+1}']={'signed_and_paid':result,'all_old_prewrites':count}
            else:
                checked_refusals(base,leaf)
            checked.append({'signed_source_role_id':thirds[i],'file_sha256':digest(path),'actually_paid':v['actually_paid'],
                            'nested_complete_evidence_shared_with_fourth':leaf['case_id'] in verified_ancestors})
        fullpath=D/'accelerated/paid'/(job['case']+'.json.gz')
        row={'partial_earlier_roles':checked,'saved_paid_fourths':len(fourths)}
        if fullpath.exists():
            result=read(fullpath);assert result['actually_paid_parents']==len(fourths)
            win=result.get('fifth',{}).get('first_witness')
            if win:
                row['literal_two_earned_parents_in_this_positive']=serial_history(win,fourths,n)
                row['literal_grown_output_and_next_payer']=check_receiver(base,n,win)
                assert sorted(s['word'] for s in win['same_complete_inputs_on_both_parents'])==sorted(win['proposal']['losses'])
        tally[job['case']]=row
    return complete|{'independent_old_prewrites':c,'actual_selected_fourths':ordered_inputs,'published_prebirth_witnesses_on_those_stages':pre,
                     'all_persisted_partial_sources':tally,'earlier_or_partial_additional_audits':extra}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--accelerated',action='store_true')
    p.add_argument('--interim',action='store_true');a=p.parse_args()
    print(json.dumps(main(a.accelerated,not a.interim),indent=2))
